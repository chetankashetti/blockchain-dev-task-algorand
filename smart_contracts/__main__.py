import dataclasses
import importlib
import logging
import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from shutil import rmtree

from algokit_utils.config import config
from dotenv import load_dotenv

# Set trace_all to True to capture all transactions, defaults to capturing traces only on failure
# Learn more: https://github.com/algorandfoundation/algokit-avm-vscode-debugger
config.configure(debug=True, trace_all=False)

# Set up logging and load environment variables.
logging.basicConfig(
    level=logging.DEBUG, format="%(asctime)s %(levelname)-10s: %(message)s"
)
logger = logging.getLogger(__name__)

# Paths: this file lives in smart_contracts/; project root is parent
ROOT_PATH = Path(__file__).parent
PROJECT_ROOT = ROOT_PATH.parent

# Network / env names
ENV_NETWORK_TESTNET = "testnet"
ENV_NETWORK_LOCALNET = "localnet"
APP_SPEC_SUFFIXES = (".arc56", ".json")
DEPLOYMENT_EXTENSION = "py"


def _load_deploy_environment() -> None:
    """Load .env and network-specific .env so deploy has ALGOD_SERVER, DEPLOYER_MNEMONIC, etc."""
    logger.info("Loading .env and network-specific env")
    load_dotenv(PROJECT_ROOT / ".env")

    network = (
        os.environ.get("TARGET_NETWORK")
        or os.environ.get("ALGOKIT_DEPLOY_NETWORK")
    )
    if not network:
        algod = os.environ.get("ALGOD_SERVER", "")
        if "testnet" in algod:
            network = ENV_NETWORK_TESTNET
        elif "localhost" in algod or "127.0.0.1" in algod:
            network = ENV_NETWORK_LOCALNET

    if network:
        env_file = PROJECT_ROOT / f".env.{network}"
        if env_file.exists():
            load_dotenv(env_file)
            logger.info("Loaded %s", env_file.name)

    load_dotenv()  # cwd fallback

    algod = os.environ.get("ALGOD_SERVER", "")
    if algod:
        logger.info("Using ALGOD_SERVER=%s", algod)
    else:
        logger.warning("ALGOD_SERVER not set; deploy may use wrong network or fail")

    mnemonic = os.environ.get("DEPLOYER_MNEMONIC", "")
    if mnemonic:
        os.environ["DEPLOYER_MNEMONIC"] = " ".join(mnemonic.split())


_load_deploy_environment()

# ----------------------- Contract Configuration ----------------------- #


@dataclasses.dataclass
class SmartContract:
    path: Path
    name: str
    deploy: Callable[[], None] | None = None


def import_contract(folder: Path) -> Path:
    """Imports the contract from a folder if it exists."""
    contract_path = folder / "contract.py"
    if not contract_path.exists():
        raise Exception(f"Contract not found in {folder}")
    return contract_path


def import_deploy_if_exists(folder: Path) -> Callable[[], None] | None:
    """Imports the deploy function from a folder if it exists."""
    try:
        module_name = f"{folder.parent.name}.{folder.name}.deploy_config"
        deploy_module = importlib.import_module(module_name)
        return getattr(deploy_module, "deploy")  # type: ignore[no-any-return]
    except ImportError:
        return None


def has_contract_file(directory: Path) -> bool:
    """Returns True if the directory contains a contract.py file."""
    return (directory / "contract.py").exists()


# Use ROOT_PATH (smart_contracts/) as the base for contract folders; exclude '_' prefixes.
contracts: list[SmartContract] = [
    SmartContract(
        path=import_contract(folder),
        name=folder.name,
        deploy=import_deploy_if_exists(folder),
    )
    for folder in ROOT_PATH.iterdir()
    if folder.is_dir() and has_contract_file(folder) and not folder.name.startswith("_")
]

# -------------------------- Build Logic -------------------------- #


def _get_output_path(output_dir: Path, ext: str) -> Path:
    """Path for the generated client file."""
    suffix = "_client" if ext == "py" else "Client"
    return output_dir / f"{{contract_name}}{suffix}.{ext}"


def build(output_dir: Path, contract_path: Path) -> Path:
    """
    Builds the contract (compile + generate client).
    Clears output_dir if it already exists.
    """
    output_dir = output_dir.resolve()
    if output_dir.exists():
        rmtree(output_dir)
    output_dir.mkdir(exist_ok=True, parents=True)
    logger.info("Exporting %s to %s", contract_path, output_dir)

    build_result = subprocess.run(
        [
            "algokit",
            "--no-color",
            "compile",
            "python",
            str(contract_path.resolve()),
            f"--out-dir={output_dir}",
            "--output-source-map",
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    if build_result.stdout:
        print(build_result.stdout)
    if build_result.returncode:
        raise Exception(f"Could not build contract:\n{build_result.stdout}")

    arc56_files = list(output_dir.glob("*.arc56.json"))
    if not arc56_files:
        logger.warning(
            "No '*.arc56.json' found (likely logic sig). Skipping client generation."
        )
        return output_dir

    client_path = _get_output_path(output_dir, DEPLOYMENT_EXTENSION)
    gen_result = subprocess.run(
        [
            "algokit",
            "generate",
            "client",
            str(output_dir),
            "--output",
            str(client_path),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    if gen_result.stdout:
        print(gen_result.stdout)
    if gen_result.returncode:
        msg = gen_result.stdout or ""
        if "No such command" in msg:
            raise Exception(
                "Could not generate typed client; requires AlgoKit 2.0.0 or later."
            )
        raise Exception(f"Could not generate typed client:\n{msg}")

    return output_dir


# --------------------------- Main Logic --------------------------- #


def main(action: str, contract_name: str | None = None) -> None:
    """Main entry point to build and/or deploy smart contracts."""
    artifact_path = ROOT_PATH / "artifacts"
    # Filter contracts based on an optional specific contract name.
    filtered_contracts = [
        contract
        for contract in contracts
        if contract_name is None or contract.name == contract_name
    ]

    match action:
        case "build":
            for contract in filtered_contracts:
                logger.info(f"Building app at {contract.path}")
                build(artifact_path / contract.name, contract.path)
        case "deploy":
            try:
                for contract in filtered_contracts:
                    output_dir = artifact_path / contract.name
                    app_spec_file_name = next(
                        (
                            file.name
                            for file in output_dir.iterdir()
                            if file.is_file() and file.suffixes == [".arc56", ".json"]
                        ),
                        None,
                    ) if output_dir.exists() else None
                    if app_spec_file_name is None:
                        logger.info(
                            "No .arc56.json found for %s; building first.",
                            contract.name,
                        )
                        build(output_dir, contract.path)
                    if contract.deploy:
                        logger.info("Deploying app %s", contract.name)
                        contract.deploy()
                logger.info("Deployment completed successfully.")
            except Exception as e:
                logger.exception("Deployment failed.")
                print("Deployment failed:", e, file=sys.stderr)
                sys.exit(1)
        case "all":
            for contract in filtered_contracts:
                logger.info(f"Building app at {contract.path}")
                build(artifact_path / contract.name, contract.path)
                if contract.deploy:
                    logger.info(f"Deploying {contract.name}")
                    contract.deploy()
        case _:
            logger.error(f"Unknown action: {action}")


if __name__ == "__main__":
    if len(sys.argv) > 2:
        main(sys.argv[1], sys.argv[2])
    elif len(sys.argv) > 1:
        main(sys.argv[1])
    else:
        main("all")

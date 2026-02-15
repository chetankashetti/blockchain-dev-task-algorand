# blockchain_dev_assessment

This project was generated using AlgoKit and completed for the **Algorand Foundation Blockchain Dev Coding Skill Assessment**. It includes the modified smart contract, deploy script that calls the contract with the candidate’s name, and the Lora explorer evidence required by the assignment.

---

## Assessment submission

### What was implemented

- **AlgoKit project** named `blockchain_dev_assessment` (Python, Algorand Python / Puya).
- **Contract change:** The starter contract’s `hello` method was modified to build the concatenated phrase with the candidate’s name and **store it in box data storage** associated with the contract.
- **Deploy:** The contract is deployed to Algorand Localnet, and the application method is called with the candidate’s name via the Python deploy script in `deploy_config.py`.
- **Stack:** Project is entirely in Python; Lora is used as the block explorer (`algokit localnet explore`).

### Contract implementation (`smart_contracts/hello_world/contract.py`)

- `Box` is imported from `algopy`.
- In `hello(self, name: String)`: the message `"Hello, " + name` is computed, written to a single box with key `b"greeting"` using `Box(String, key=GREETING_BOX_KEY)`, and returned. Box size is handled dynamically by algopy.

### Deploy script (`smart_contracts/hello_world/deploy_config.py`)

- The deploy step calls the contract’s `hello` method with the candidate’s name (e.g. `"Chetan"`) as set in `deploy_config.py`.

### Lora explorer evidence (required by assignment)

The README includes Lora explorer evidence as specified in the assignment:

1. **App call transaction** — Lora screenshot of the application call transaction for the `hello` method.
2. **Smart contract box storage** — Lora screenshot of the contract’s box storage showing the box key `greeting` and its value (the stored greeting phrase).

*(Screenshots to be added below once Lora is connected and the app/transaction are visible.)*

<!-- Add your two Lora screenshots here:
- Screenshot 1: App call transaction for the hello call
- Screenshot 2: Smart contract box storage (box key "greeting" and value)
-->

### Optional (if applicable)

- **Testnet:** If the app was also deployed to Testnet, a Lora link to the Testnet transaction can be included here.
- **Next steps / questions:** Any follow-up steps or open questions can be noted here.

---

# Setup

### Pre-requisites

- [Python 3.12](https://www.python.org/downloads/) or later
- [Docker](https://www.docker.com/) (only required for LocalNet)

> For interactive tour over the codebase, download [vsls-contrib.codetour](https://marketplace.visualstudio.com/items?itemName=vsls-contrib.codetour) extension for VS Code, then open the [`.codetour.json`](./.tours/getting-started-with-your-algokit-project.tour) file in code tour extension.

### Initial Setup

#### 1. Clone the Repository
Start by cloning this repository to your local machine.

#### 2. Install Pre-requisites
Ensure the following pre-requisites are installed and properly configured:

- **Docker**: Required for running a local Algorand network. [Install Docker](https://www.docker.com/).
- **AlgoKit CLI**: Essential for project setup and operations. Install the latest version from [AlgoKit CLI Installation Guide](https://github.com/algorandfoundation/algokit-cli#install). Verify installation with `algokit --version`, expecting `2.0.0` or later.

#### 3. Bootstrap Your Local Environment
**Run all commands from this project folder** (the one containing `pyproject.toml` and `smart_contracts/`), i.e. `projects/blockchain_dev_assessment`. Do not run from the repo root or the `projects/` folder.

Then run:

- **Install Poetry**: Required for Python dependency management. [Installation Guide](https://python-poetry.org/docs/#installation). Verify with `poetry -V` to see version `1.2`+.
- **Use Python 3.12**: So dependencies install from wheels (avoids `coincurve` build failures). If you have multiple Python versions, run **`poetry`** (not `env`):
  ```bash
  poetry env use python3.12
  ```
  (Or `poetry env use 3.12` or `poetry env use /opt/homebrew/bin/python3.12`.)
- **Setup Project**: Execute `algokit project bootstrap all` to install dependencies and setup a Python virtual environment in `.venv`.  
  If you see *"pyproject.toml changed significantly since poetry.lock was last generated"*, run **`poetry lock`** then **`poetry install`** (or run `poetry lock` and then `algokit project bootstrap all` again) so dependencies are actually installed.
- **Configure environment**: Execute `algokit generate env-file -a target_network localnet` to create a `.env.localnet` file with default configuration for `localnet`.
- **Start LocalNet**: Use `algokit localnet start` to initiate a local Algorand network.

### Troubleshooting: Build / bootstrap failures

- **`coincurve` build error** (e.g. "Expected exactly one LICENSE file" or "Could NOT find PkgConfig"): Poetry is using a Python version that has no pre-built wheel for `coincurve` (e.g. Python 3.14), so it builds from source and fails. **Fix:** Use Python 3.12 for this project:
  ```bash
  poetry env use python3.12
  rm -rf .venv
  algokit project bootstrap all
  ```
  Or install Python 3.12 (`brew install python@3.12`) then `poetry env use /opt/homebrew/bin/python3.12` and run bootstrap again.
- **`ModuleNotFoundError: No module named 'dotenv'`**: Dependencies did not install (often because of the `coincurve` failure above). Fix the bootstrap/install step first (use Python 3.12 as above), then run `algokit project run build` again.
- **Deployed but don’t see anything in LocalNet / Lora**: (1) Ensure LocalNet is still running (`algokit localnet start` and leave it running). (2) Open Lora **via** `algokit localnet explore` so it’s pointed at your local network (not the public Lora for MainNet/TestNet). (3) In Lora, go to Applications and find your app (e.g. ID 1002 from the deploy log), then open it to see transactions and box storage. (4) If you ran `algokit localnet reset` or restarted Docker, the chain was wiped; deploy again and then explore.
- **Indexer: `relation "metastate" does not exist`** (in Postgres/indexer Docker logs): The indexer is querying the database before its schema has been created (Postgres may also log "ignoring /docker-entrypoint-initdb.d/*"). Try in order: (1) Update AlgoKit and pull latest LocalNet images: `pipx upgrade algokit` then `algokit localnet reset --update` then `algokit localnet start`. (2) After start, wait 1–2 minutes for Postgres to be fully ready, then restart only the indexer so it can create the schema: `docker ps` (note the indexer container name, e.g. `algokit_localnet-indexer-1`) then `docker restart <indexer-container-name>`. (3) If it still fails, ensure Docker has enough memory (e.g. 4GB+) and that AlgoKit/Docker are up to date; this can be a known LocalNet/indexer startup-order issue.

### Development Workflow

#### Terminal
Directly manage and interact with your project using AlgoKit commands:

1. **Build Contracts**: `algokit project run build` compiles all smart contracts. You can also specify a specific contract by passing the name of the contract folder as an extra argument.
For example: `algokit project run build -- hello_world` will only build the `hello_world` contract.
2. **Deploy**: Use `algokit project deploy localnet` to deploy contracts to the local network. You can also specify a specific contract by passing the name of the contract folder as an extra argument.
For example: `algokit project deploy localnet -- hello_world` will only deploy the `hello_world` contract.

#### VS Code 
For a seamless experience with breakpoint debugging and other features:

1. **Open Project**: In VS Code, open the repository root.
2. **Install Extensions**: Follow prompts to install recommended extensions.
3. **Debugging**:
   - Use `F5` to start debugging.
   - **Windows Users**: Select the Python interpreter at `./.venv/Scripts/python.exe` via `Ctrl/Cmd + Shift + P` > `Python: Select Interpreter` before the first run.

#### JetBrains IDEs
While primarily optimized for VS Code, JetBrains IDEs are supported:

1. **Open Project**: In your JetBrains IDE, open the repository root.
2. **Automatic Setup**: The IDE should configure the Python interpreter and virtual environment.
3. **Debugging**: Use `Shift+F10` or `Ctrl+R` to start debugging. Note: Windows users may encounter issues with pre-launch tasks due to a known bug. See [JetBrains forums](https://youtrack.jetbrains.com/issue/IDEA-277486/Shell-script-configuration-cannot-run-as-before-launch-task) for workarounds.

### Deploy to Testnet

To deploy the contract to Algorand public testnet:

1. **Create testnet env file** (from this project folder):
   ```bash
   algokit generate env-file -a target_network testnet
   ```
   This creates `.env.testnet` with `ALGOD_SERVER` and `INDEXER_SERVER` for testnet (e.g. Algonode). You can put `DEPLOYER_MNEMONIC` in `.env.testnet` (the deploy script loads it when deploying to testnet); the file is gitignored. If AlgoKit still prompts for the mnemonic, you can leave the prompt blank—the script loads `.env.testnet` when it detects testnet (via `ALGOD_SERVER` or `TARGET_NETWORK`) and will use `DEPLOYER_MNEMONIC` from that file. If you don’t see "Loaded .env.testnet" in the log, run with `TARGET_NETWORK=testnet` so the script loads it: `TARGET_NETWORK=testnet algokit project deploy testnet`.

2. **Fund the deployer account** on testnet (needed for app creation, the 1 ALGO payment to the app, and fees):
   - **AlgoKit dispenser**: Run `algokit dispenser login`, then `algokit dispenser fund --receiver <DEPLOYER_ADDRESS> --amount 10`. See [AlgoKit dispenser docs](https://github.com/algorandfoundation/algokit-cli/blob/main/docs/features/dispenser.md).
   - **Web**: Use the [Algorand TestNet Dispenser](https://bank.testnet.algorand.network) and send ALGO to your deployer address.

3. **Provide the deployer mnemonic**: Pasting the mnemonic at the AlgoKit prompt works; the script normalizes it (trims newlines). For a reliable testnet deploy, put `DEPLOYER_MNEMONIC` in `.env.testnet` and run with `TARGET_NETWORK=testnet` so the script loads it and uses testnet (see step 4). Otherwise AlgoKit may not pass the prompted value or `ALGOD_SERVER` to the deploy subprocess, so you can end up on the wrong network with no transactions on testnet.

4. **Deploy** (from this project folder). To ensure testnet is used and `.env.testnet` (and `DEPLOYER_MNEMONIC`) is loaded, run:
   ```bash
   TARGET_NETWORK=testnet algokit project deploy testnet
   ```
   Or deploy only the hello_world contract: `TARGET_NETWORK=testnet algokit project deploy testnet -- hello_world`.

   In the log, confirm **"Using ALGOD_SERVER=https://testnet-api..."** and **"Deployer address: ..."**. If you see **"Not using testnet"** or ALGOD_SERVER is empty/localhost, transactions will not appear on testnet—use `TARGET_NETWORK=testnet` as above. On success you will see **"Deployment completed successfully."**; on failure, **"Deployment failed:"** plus the error and exit code 1.

After deployment, you can add a Lora testnet link for the app or transaction under the "Optional (if applicable)" section above. See [AlgoKit project deploy](https://github.com/algorandfoundation/algokit-cli/blob/main/docs/features/project/deploy.md) for more options.

## AlgoKit Workspaces and Project Management
This project supports both standalone and monorepo setups through AlgoKit workspaces. Leverage [`algokit project run`](https://github.com/algorandfoundation/algokit-cli/blob/main/docs/features/project/run.md) commands for efficient monorepo project orchestration and management across multiple projects within a workspace.

## AlgoKit Generators

This template provides a set of [algokit generators](https://github.com/algorandfoundation/algokit-cli/blob/main/docs/features/generate.md) that allow you to further modify the project instantiated from the template to fit your needs, as well as giving you a base to build your own extensions to invoke via the `algokit generate` command.

### Generate Smart Contract 

By default the template creates a single `HelloWorld` contract under hello_world folder in the `smart_contracts` directory. To add a new contract:

1. From the root of the project (`../`) execute `algokit generate smart-contract`. This will create a new starter smart contract and deployment configuration file under `{your_contract_name}` subfolder in the `smart_contracts` directory.
2. Each contract potentially has different creation parameters and deployment steps. Hence, you need to define your deployment logic in `deploy_config.py`file.
3. `config.py` file will automatically build all contracts in the `smart_contracts` directory. If you want to build specific contracts manually, modify the default code provided by the template in `config.py` file.

> Please note, above is just a suggested convention tailored for the base configuration and structure of this template. The default code supplied by the template in `config.py` and `index.ts` (if using ts clients) files are tailored for the suggested convention. You are free to modify the structure and naming conventions as you see fit.

### Generate '.env' files

By default the template instance does not contain any env files. Using [`algokit project deploy`](https://github.com/algorandfoundation/algokit-cli/blob/main/docs/features/project/deploy.md) against `localnet` | `testnet` | `mainnet` will use default values for `algod` and `indexer` unless overwritten via `.env` or `.env.{target_network}`. 

To generate a new `.env` or `.env.{target_network}` file, run `algokit generate env-file`

### Debugging Smart Contracts

This project is optimized to work with AlgoKit AVM Debugger extension. To activate it:
Refer to the commented header in the `__main__.py` file in the `smart_contracts` folder.

If you have opted in to include VSCode launch configurations in your project, you can also use the `Debug TEAL via AlgoKit AVM Debugger` launch configuration to interactively select an available trace file and launch the debug session for your smart contract.

For information on using and setting up the `AlgoKit AVM Debugger` VSCode extension refer [here](https://github.com/algorandfoundation/algokit-avm-vscode-debugger). To install the extension from the VSCode Marketplace, use the following link: [AlgoKit AVM Debugger extension](https://marketplace.visualstudio.com/items?itemName=algorandfoundation.algokit-avm-vscode-debugger).

# Tools

This project makes use of Algorand Python to build Algorand smart contracts. The following tools are in use:

- [Algorand](https://www.algorand.com/) - Layer 1 Blockchain; [Developer portal](https://dev.algorand.co/), [Why Algorand?](https://dev.algorand.co/getting-started/why-algorand/)
- [AlgoKit](https://github.com/algorandfoundation/algokit-cli) - One-stop shop tool for developers building on the Algorand network; [docs](https://github.com/algorandfoundation/algokit-cli/blob/main/docs/algokit.md), [intro tutorial](https://github.com/algorandfoundation/algokit-cli/blob/main/docs/tutorials/intro.md)
- [Algorand Python](https://github.com/algorandfoundation/puya) - A semantically and syntactically compatible, typed Python language that works with standard Python tooling and allows you to express smart contracts (apps) and smart signatures (logic signatures) for deployment on the Algorand Virtual Machine (AVM); [docs](https://github.com/algorandfoundation/puya), [examples](https://github.com/algorandfoundation/puya/tree/main/examples)
- [AlgoKit Utils](https://github.com/algorandfoundation/algokit-utils-py) - A set of core Algorand utilities that make it easier to build solutions on Algorand.
- [Poetry](https://python-poetry.org/): Python packaging and dependency management.
It has also been configured to have a productive dev experience out of the box in [VS Code](https://code.visualstudio.com/), see the [.vscode](./.vscode) folder.

App creation:



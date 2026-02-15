import logging
import os

import algokit_utils

logger = logging.getLogger(__name__)


# define deployment behaviour based on supplied app spec
def deploy() -> None:
    from smart_contracts.artifacts.hello_world.hello_world_client import (
        HelloArgs,
        HelloWorldFactory,
    )

    algorand = algokit_utils.AlgorandClient.from_environment()
    deployer_ = algorand.account.from_environment("DEPLOYER")

    algod = os.environ.get("ALGOD_SERVER", "")
    logger.info("Deployer address: %s | ALGOD_SERVER: %s", deployer_.address, algod or "(default)")
    if not algod or "testnet" not in algod:
        if "localhost" in algod or "127.0.0.1" in algod or not algod:
            logger.warning(
                "Not using testnet (ALGOD_SERVER=%r). To deploy to testnet, create .env.testnet and run with TARGET_NETWORK=testnet.",
                algod or "(not set)",
            )

    factory = algorand.client.get_typed_app_factory(
        HelloWorldFactory, default_sender=deployer_.address
    )

    app_client, result = factory.deploy(
        on_update=algokit_utils.OnUpdate.AppendApp,
        on_schema_break=algokit_utils.OnSchemaBreak.AppendApp,
    )

    if result.create_result is not None and getattr(result.create_result, "tx_id", None):
        logger.info("App create transaction hash: %s", result.create_result.tx_id)

    payment_result = None
    if result.operation_performed in [
        algokit_utils.OperationPerformed.Create,
        algokit_utils.OperationPerformed.Replace,
    ]:
        payment_result = algorand.send.payment(
            algokit_utils.PaymentParams(
                amount=algokit_utils.AlgoAmount(algo=1),
                sender=deployer_.address,
                receiver=app_client.app_address,
            )
        )
        payment_tx_id = getattr(payment_result, "tx_id", None)
        if payment_tx_id:
            logger.info("Payment (1 ALGO to app) transaction hash: %s", payment_tx_id)

    name = "Chetan"
    response = app_client.send.hello(args=HelloArgs(name=name))
    hello_tx_id = getattr(response, "tx_id", None)
    if hello_tx_id:
        logger.info("Hello call transaction hash: %s", hello_tx_id)
    logger.info(
        f"Called hello on {app_client.app_name} ({app_client.app_id}) "
        f"with name={name}, received: {response.abi_return}"
    )

    tx_ids = []
    if result.create_result is not None and getattr(result.create_result, "tx_id", None):
        tx_ids.append(("app create", result.create_result.tx_id))
    if result.operation_performed in [
        algokit_utils.OperationPerformed.Create,
        algokit_utils.OperationPerformed.Replace,
    ]:
        payment_tx_id = getattr(payment_result, "tx_id", None)
        if payment_tx_id:
            tx_ids.append(("payment to app", payment_tx_id))
    if hello_tx_id:
        tx_ids.append(("hello call", hello_tx_id))
    if tx_ids:
        logger.info(
            "Transaction hashes (for explorer): %s",
            ", ".join(f"{label}={tx_id}" for label, tx_id in tx_ids),
        )

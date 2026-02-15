# blockchain_dev_assessment

Submission for the **Algorand Foundation Blockchain Dev Coding Skill Assessment**. This repo contains the AlgoKit Python project with the modified smart contract, deploy script that calls the contract with the candidate’s name, and the required Lora explorer evidence.

---

## What was implemented

- **AlgoKit project** named `blockchain_dev_assessment` (Python, [Algorand Python / Puya](https://github.com/algorandfoundation/puya)), as per the [AlgoKit quick start](https://dev.algorand.co/getting-started/algokit-quick-start/).
- **Contract change:** The starter contract’s `hello` method was modified to take the concatenated phrase with the candidate’s name and put it in **box data storage** associated with the contract.
- **Deploy:** The contract is deployed to Algorand Localnet (and optionally Testnet). The application method is called with the candidate’s name by modifying the Python deploy script in `deploy_config.py`.
- **Block explorer:** Lora, launched via `algokit localnet explore`.

### Contract (`smart_contracts/hello_world/contract.py`)

- `Box` is imported from `algopy`. The message `"Hello, " + name` is computed, stored in a box with key `b"greeting"` using `Box(String, key=GREETING_BOX_KEY)`, and returned.

### Deploy script (`smart_contracts/hello_world/deploy_config.py`)

- The deploy step calls the contract’s `hello` method with the candidate’s name (e.g. `"Chetan"`) as set in `deploy_config.py`.

---

## Lora explorer evidence (required)

Screenshots below show the deployment flow on **Algorand Testnet** via [Lora](https://testnet.lora.algodev.network/).

### Testnet deployment

- **Application ID:** 755512118  
- **Network:** Algorand Testnet  
- **Node provider:** AlgoNode  

#### 1. Application deployment

![Application deployment](images/app_create.png)

#### 2. Application account funding

![Application account funding (1 ALGO)](images/app-funded.png)

#### 3. `hello("Chetan")` method call

![hello method call transaction](images/app-call.png)

#### 4. Box storage state

- **Key:** `greeting`  
- **Value:** `Hello, Chetan`  

![Box storage: greeting key and value](images/box-storage.png)

### Explorer links

- **Application:** [Lora – App 755512118](https://lora.algokit.io/testnet/application/755512118)
- **App create tx:** [46VMKA5E...](https://lora.algokit.io/testnet/transaction/46VMKA5EY4XSXNU2RJ7WMFJWH33EFFNLWA2T2764KKNYESLYXXTA)
- **Funding tx:** [25QQTT33...](https://lora.algokit.io/testnet/transaction/25QQTT33RMS6ULDNQHCYSKR6LWSYO3P6TCORHUTVZTUA73FUG4RQ)
- **Hello call tx:** [OGXEBML5...](https://lora.algokit.io/testnet/transaction/OGXEBML53DWH7SAAMMMPAFAGAKMVLW26WTPQOGH6MS6XEQK7436A)

### Why box storage?

Box storage was used instead of global state to demonstrate scalable key–value storage associated with the application. Boxes allow dynamic storage beyond global state limits and require explicit box references during application calls.

### Security

Private keys are loaded via environment variables (`DEPLOYER_MNEMONIC`) and are not committed to source control.

---

## Optional

- **Next steps / questions:** Any follow-up steps or open questions can be noted here.

---

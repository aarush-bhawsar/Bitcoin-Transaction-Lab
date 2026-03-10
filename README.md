# CS 216 – Bitcoin Transaction Lab (Assignment 2)

## Team Members

| Name | Roll Number |
|------|-------------|
| Patil Rajwardhan Umesh | 240001051 |
| Veer Doria | 240041039 |
| Samay Mulchandani | 240001062 |
| Aarush Bhawsar | 240001002 |

---

## Overview

This assignment demonstrates the creation and validation of Bitcoin transactions using:
- **Part 1** — Legacy P2PKH (Pay-to-Public-Key-Hash) addresses
- **Part 2** — SegWit P2SH-P2WPKH (Pay-to-Script-Hash wrapping Pay-to-Witness-Public-Key-Hash) addresses

Each part creates a two-hop transaction chain: **Address A → Address B → Address C**, and validates the scripts using `btcdeb`.

---

## Prerequisites

- Python 3.x
- Bitcoin Core (`bitcoind` + `bitcoin-cli`) installed and accessible in PATH
- `btcdeb` installed (for script validation)

---

## Setup & How to Run

### Step 1 — Configure `bitcoin.conf`

Locate your `bitcoin.conf` file (usually at `~/.bitcoin/bitcoin.conf` on Linux/Mac or `%APPDATA%\Bitcoin\bitcoin.conf` on Windows) and add or update the following:

```ini
rpcuser=<your_rpc_username>
rpcpassword=<your_rpc_password>
fallbackfee=0.0002
paytxfee=0.0001
mintxfee=0.00001
txconfirmtarget=6
```

Save the file after making changes.

---

### Step 2 — Start Bitcoin in Regtest Mode

Open a terminal and run:

```bash
bitcoind -regtest -server \
  -rpcuser=<your_rpc_username> \
  -rpcpassword=<your_rpc_password> \
  -fallbackfee=0.0002 \
  -paytxfee=0.0001 \
  -mintxfee=0.00001
```

> **Important:** Keep this terminal running. Open a **new terminal** for all subsequent steps.

---

### Step 3 — Install Python Dependencies

Navigate to the `part1` or `part2` folder and install the required libraries:

```bash
pip install python-bitcoinrpc
pip install python-bitcoinlib
```

---

### Step 4 — Update RPC Credentials in Scripts

Open the `.py` file for the part you want to run and update the RPC credentials:

```python
rpc_user = "your_rpc_username"
rpc_password = "your_rpc_password"
wallet_name = "mywallet"
```

> These are the same credentials you set in `bitcoin.conf`.

---

### Step 5 — Run the Scripts

#### Part 1 — Legacy P2PKH Transactions

```bash
cd part-1
python p2pkh.py
```

#### Part 2 — SegWit P2SH-P2WPKH Transactions

```bash
cd part-2
python p2sh_p2wpkh.py
```
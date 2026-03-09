# Bitcoin Regtest Task – Part 2

How to run the `task_1_nd_2.py` script in **Part-2**

## Step 1 — Update `bitcoin.conf`

Modify your `bitcoin.conf` file and update or uncomment the following variables:

```
rpcuser=<your_rpc_username>
rpcpassword=<your_rpc_password>
fallbackfee=0.0002
paytxfee=0.0001
mintxfee=0.00001
```

Save the file after making the changes.

## Step 2 — Start Bitcoin in Regtest Mode

Open a terminal and run the following command:

```bash
bitcoind -regtest -server -rpcuser=<your_rpc_username>
-rpcpassword=<your_rpc_password> "-fallbackfee=0.0002" "-paytxfee=0.0001" "-mintxfee=0.00001"
```

**Important:**

- Keep this terminal **running**.
- Open a **new terminal window** for the next steps.

## Step 3 — Install Python Dependency

Navigate to the **Part-2 folder** and install the required library:

```bash
pip install python-bitcoinrpc
pip install python-bitcoinlib
```



## Step 4 — Update Script Credentials

Open the file:

```
task_1_nd_2.py
```

Update the following lines:

- **Line 6 & 7** → Replace with your **RPC username and password**
- **Line 21** → Change to your desired **wallet name**

Example:

```python
rpc_user = "your_rpc_username"
rpc_password = "your_rpc_password"

wallet_name = "mywallet"
```

## Step 5 — Run the Script

Open a new terminal and navigate to the **Part-2 folder**:

Run the Python script:

```bash
python all_three_tasks.py
```


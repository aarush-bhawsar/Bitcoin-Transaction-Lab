import bitcoin
from bitcoin.rpc import RawProxy, JSONRPCError
import time

bitcoin.SelectParams("regtest")

RPC_USER = "raj"
RPC_PASSWORD = "123"
RPC_PORT = 18443

# Connect to the Node
print("\n" + "=" * 60)
print("STEP 1: Connecting to Bitcoin Daemon (Regtest)")
print("=" * 60)

# In python-bitcoinlib, we use RawProxy and pass the service_url
base_url = f"http://{RPC_USER}:{RPC_PASSWORD}@127.0.0.1:{RPC_PORT}"
node_rpc = RawProxy(service_url=base_url)
print("[+] Successfully connected to the main node.")

# Step 2: Wallet Setup
print("\n" + "=" * 60)
print("STEP 2: Wallet Setup")
print("=" * 60)
wallet_name = "part_2_wallet"

loaded_wallets = node_rpc.listwallets()

if wallet_name in loaded_wallets:
    print(f"[+] Wallet '{wallet_name}' is already active and loaded.")
else:
    try:
        # Try to load it if it exists but isn't active
        node_rpc.loadwallet(wallet_name)
        print(f"[+] Successfully loaded existing wallet: '{wallet_name}'")
    except JSONRPCError as e:
        # If it doesn't exist, create it
        try:
            node_rpc.createwallet(wallet_name)
            print(f"[+] Created new wallet: '{wallet_name}'")
        except JSONRPCError as create_err:
            print(f"[-] CRITICAL ERROR generating wallet: {create_err}")

# Create a wallet-specific RPC proxy
wallet_url = (
    f"http://{RPC_USER}:{RPC_PASSWORD}@127.0.0.1:{RPC_PORT}/wallet/{wallet_name}"
)
wallet_rpc = RawProxy(service_url=wallet_url)

# Address Generation
print("\n" + "=" * 60)
print("STEP 3: Generating P2SH-SegWit Addresses")
print("=" * 60)
addr_A = wallet_rpc.getnewaddress("Address_A", "p2sh-segwit")
addr_B = wallet_rpc.getnewaddress("Address_B", "p2sh-segwit")
addr_C = wallet_rpc.getnewaddress("Address_C", "p2sh-segwit")

print(f"Address A : {addr_A}")
print(f"Address B : {addr_B}")
print(f"Address C : {addr_C}")

# Funding Address A
print("\n" + "=" * 60)
print("STEP 4: Funding Address A")
print("=" * 60)
temp_miner = wallet_rpc.getnewaddress("miner", "bech32")
print("[*] Generating 101 blocks to mature the coinbase reward...")
wallet_rpc.generatetoaddress(101, temp_miner)

print(f"[*] Sending 5.0 BTC to Address A...")
txid_fund_A = wallet_rpc.sendtoaddress(addr_A, 5.0)
print(f"[+] Funding TXID: {txid_fund_A}")

print("[*] Generating 1 more block to confirm the funding transaction...")
wallet_rpc.generatetoaddress(1, temp_miner)
time.sleep(1)
print("[+] Funding confirmed!")

# Create Transaction A -> B
print("\n" + "=" * 60)
print("STEP 5: Creating Raw Transaction (Address A -> Address B)")
print("=" * 60)
unspent = wallet_rpc.listunspent(1, 9999999, [addr_A])

if not unspent:
    print("[-] Error: No unspent outputs found for Address A.")
else:
    utxo_A = unspent[0]
    txid_A = utxo_A["txid"]
    vout_A = utxo_A["vout"]
    amount_A = float(utxo_A["amount"])

    print(f"[*] Found UTXO for Address A:")
    print(f"    - TXID  : {txid_A}")
    print(f"    - Vout  : {vout_A}")
    print(f"    - Amount: {amount_A} BTC")

    fee = 0.0001
    # ROUNDING FIX APPLIED HERE
    send_amount = round(amount_A - fee, 8)
    print(f"\n[*] Sending {send_amount} BTC to Address B (Fee: {fee} BTC)")

    inputs = [{"txid": txid_A, "vout": vout_A}]
    outputs = [{addr_B: send_amount}]
    raw_tx = wallet_rpc.createrawtransaction(inputs, outputs)
    print(f"[+] Raw Transaction Hex Skeleton:\n{raw_tx}")

    # Decode the Transaction
    print("\n" + "=" * 60)
    print("STEP 6: Decoding Challenge Script for Address B")
    print("=" * 60)
    decoded_tx = wallet_rpc.decoderawtransaction(raw_tx)

    for out in decoded_tx["vout"]:
        print(f"[*] Output Index {out['n']}:")
        print(f"    - Amount: {out['value']} BTC")
        print(f"    - ScriptPubKey (Challenge Script): {out['scriptPubKey']['asm']}")
        print(f"    - Script Type: {out['scriptPubKey']['type']}")

    # Sign the Transaction
    print("\n" + "=" * 60)
    print("STEP 7: Signing Transaction")
    print("=" * 60)
    print("[*] Signing the raw transaction using Address A's private key via wallet...")
    signed_tx = wallet_rpc.signrawtransactionwithwallet(raw_tx)

    if signed_tx["complete"]:
        print(f"[+] Signing Successful!")
        print(f"[+] Fully Signed TX Hex:\n{signed_tx['hex']}")

        # Broadcast the Transaction
        print("\n" + "=" * 60)
        print("STEP 8: Broadcasting Transaction")
        print("=" * 60)
        final_txid = wallet_rpc.sendrawtransaction(signed_tx["hex"])
        print(f"[+] Successfully broadcasted transaction A -> B!")
        print(f"[+] Final TXID: {final_txid}")

        print("[*] Generating 1 block to confirm the transaction...")
        wallet_rpc.generatetoaddress(1, temp_miner)
        print("[+] Transaction confirmed! Part 2 (A -> B) is complete.")
        print("=" * 60 + "\n")
    else:
        print("[-] Failed to sign the transaction.")

# Create Transaction B -> C
print("\n" + "=" * 60)
print("STEP 9: Creating Raw Transaction (Address B -> Address C)")
print("=" * 60)

# Get the UTXO for Address B
unspent_B = wallet_rpc.listunspent(1, 9999999, [addr_B])

if not unspent_B:
    print("[-] Error: No unspent outputs found for Address B.")
else:
    utxo_B = unspent_B[0]
    txid_B = utxo_B["txid"]
    vout_B = utxo_B["vout"]
    amount_B = float(utxo_B["amount"])

    print(f"[*] Found UTXO for Address B:")
    print(f"    - TXID  : {txid_B}")
    print(f"    - Vout  : {vout_B}")
    print(f"    - Amount: {amount_B} BTC")

    fee_B = 0.0001
    send_amount_B = round(amount_B - fee_B, 8)
    print(f"\n[*] Sending {send_amount_B} BTC to Address C (Fee: {fee_B} BTC)")

    # Create Raw Transaction
    inputs_B = [{"txid": txid_B, "vout": vout_B}]
    outputs_B = [{addr_C: send_amount_B}]
    raw_tx_B = wallet_rpc.createrawtransaction(inputs_B, outputs_B)

    # Decode the Transaction for your report analysis
    print("\n" + "=" * 60)
    print("STEP 10: Decoding Scripts for Address B -> C")
    print("=" * 60)
    decoded_tx_B = wallet_rpc.decoderawtransaction(raw_tx_B)
    
    # We will need the decoded information for the btcdeb validation step
    print(f"[+] Decoded Transaction Data (Save this for your report!):")
    for out in decoded_tx_B["vout"]:
        print(f"[*] Output Index {out['n']}:")
        print(f"    - ScriptPubKey (Challenge Script): {out['scriptPubKey']['asm']}")
        print(f"    - Script Type: {out['scriptPubKey']['type']}")

    # Sign the Transaction
    print("\n" + "=" * 60)
    print("STEP 11: Signing Transaction B -> C")
    print("=" * 60)
    signed_tx_B = wallet_rpc.signrawtransactionwithwallet(raw_tx_B)

    if signed_tx_B["complete"]:
        print(f"[+] Signing Successful!")
        
        # To analyze the unlocking script (ScriptSig / Witness data), we decode the signed tx
        decoded_signed_tx_B = wallet_rpc.decoderawtransaction(signed_tx_B["hex"])
        print("\n[*] Unlocking Script Data (from signed tx):")
        for vin in decoded_signed_tx_B["vin"]:
            if "scriptSig" in vin:
                print(f"    - ScriptSig (asm): {vin['scriptSig'].get('asm', '')}")
            if "txinwitness" in vin:
                print(f"    - Witness Data: {vin['txinwitness']}")

        # Broadcast the Transaction
        print("\n" + "=" * 60)
        print("STEP 12: Broadcasting Transaction B -> C")
        print("=" * 60)
        final_txid_B = wallet_rpc.sendrawtransaction(signed_tx_B["hex"])
        print(f"[+] Successfully broadcasted transaction B -> C!")
        print(f"[+] Final TXID: {final_txid_B}")

        print("[*] Generating 1 block to confirm the transaction...")
        wallet_rpc.generatetoaddress(1, temp_miner)
        print("[+] Transaction confirmed! Part 2 programming tasks are complete.")
        print("=" * 60 + "\n")
    else:
        print("[-] Failed to sign the B -> C transaction.")
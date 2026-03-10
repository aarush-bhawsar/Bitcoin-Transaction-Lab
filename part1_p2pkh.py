from bitcoinrpc.authproxy import AuthServiceProxy, JSONRPCException
from decimal import Decimal
import json

# Fix for Decimal serialization
class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)

# Connect to bitcoind
rpc = AuthServiceProxy("http://user:password@127.0.0.1:18443")

# Create or load wallet
# Create or load wallet
try:
    rpc.createwallet("mywallet")
    print("Wallet created")
except JSONRPCException as e:
    if "already loaded" in str(e) or "already exists" in str(e):
        print("Wallet already loaded, continuing...")
    else:
        try:
            rpc.loadwallet("mywallet")
            print("Wallet loaded")
        except:
            print("Wallet already loaded, continuing...")

# Generate 3 legacy addresses (P2PKH)
addr_A = rpc.getnewaddress("A", "legacy")
addr_B = rpc.getnewaddress("B", "legacy")
addr_C = rpc.getnewaddress("C", "legacy")

print(f"\nAddress A: {addr_A}")
print(f"Address B: {addr_B}")
print(f"Address C: {addr_C}")

# Mine 101 blocks to fund Address A
rpc.generatetoaddress(101, addr_A)
print("\nMined 101 blocks to fund A")

# Check balance
balance = rpc.getbalance()
print(f"Wallet balance: {balance} BTC")

# ---- TRANSACTION 1: A -> B ----
txid_AB = rpc.sendtoaddress(addr_B, 1.0)
print(f"\nTransaction A->B txid: {txid_AB}")

# Mine a block to confirm
rpc.generatetoaddress(1, addr_A)
print("Mined 1 block to confirm A->B")

# Decode A->B transaction
tx_AB = rpc.gettransaction(txid_AB)
decoded_AB = rpc.decoderawtransaction(tx_AB['hex'])

print("\n--- Decoded Transaction A->B ---")
print(json.dumps(decoded_AB, indent=2, cls=DecimalEncoder))

# Extract challenge script (ScriptPubKey) for Address B
print("\n--- Challenge Script (ScriptPubKey) for B ---")
for vout in decoded_AB['vout']:
    if vout['scriptPubKey'].get('address') == addr_B:
        print(f"ASM: {vout['scriptPubKey']['asm']}")
        print(f"HEX: {vout['scriptPubKey']['hex']}")

# ---- TRANSACTION 2: B -> C ----
utxos = rpc.listunspent(1, 9999999, [addr_B])
print(f"\n--- UTXOs for Address B ---")
print(json.dumps(utxos, indent=2, cls=DecimalEncoder))

utxo = utxos[0]
fee = 0.0001
amount_BC = round(float(utxo['amount']) - fee, 8)

# Create, sign and broadcast B->C
inputs = [{"txid": utxo['txid'], "vout": utxo['vout']}]
outputs = {addr_C: amount_BC}
raw_tx = rpc.createrawtransaction(inputs, outputs)
signed_tx = rpc.signrawtransactionwithwallet(raw_tx)
txid_BC = rpc.sendrawtransaction(signed_tx['hex'])
print(f"\nTransaction B->C txid: {txid_BC}")

# Mine to confirm
rpc.generatetoaddress(1, addr_A)
print("Mined 1 block to confirm B->C")

# Decode B->C transaction
decoded_BC = rpc.decoderawtransaction(signed_tx['hex'])
print("\n--- Decoded Transaction B->C ---")
print(json.dumps(decoded_BC, indent=2, cls=DecimalEncoder))

# Extract response script (ScriptSig)
print("\n--- Response Script (ScriptSig) from B->C ---")
for vin in decoded_BC['vin']:
    print(f"ASM: {vin['scriptSig']['asm']}")
    print(f"HEX: {vin['scriptSig']['hex']}")

# Transaction sizes
print("\n--- Transaction Sizes (save for Part 3) ---")
print(f"A->B size: {decoded_AB['size']} bytes, vsize: {decoded_AB['vsize']}, weight: {decoded_AB['weight']}")
print(f"B->C size: {decoded_BC['size']} bytes, vsize: {decoded_BC['vsize']}, weight: {decoded_BC['weight']}")

print("\n✅ Part 1 Complete! Screenshot everything above for your report.")
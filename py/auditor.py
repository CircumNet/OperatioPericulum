from web3 import Web3
RPC_URL = "https://eth.llamarpc.com"
w3 = Web3(Web3.HTTPProvider(RPC_URL))
APPROVAL_TOPIC = w3.keccak(text="Approval(address,address,uint256)").hex()
APPROVAL_FOR_ALL_TOPIC = w3.keccak(text="ApprovalForAll(address,address,bool)").hex()
MAX_UINT256 = 2**256 - 1

def audit_wallet(wallet_address):
    if not w3.is_address(wallet_address): return {"error": "Invalid address"}
    wallet_address = w3.to_checksum_address(wallet_address)
    latest_block = w3.eth.block_number
    from_block = latest_block - 5000
    findings = []
    try:
        logs = w3.eth.get_logs({"fromBlock": from_block, "toBlock": "latest", "topics": [APPROVAL_TOPIC, w3.to_hex(hexstr=wallet_address)]})
        for log in logs:
            spender = w3.to_checksum_address(log["topics"][2][-20:])
            amount = int(log["data"].hex(), 16)
            risk = "CRITICAL" if amount == MAX_UINT256 else "LOW"
            findings.append({"type": "token_approval", "token": log["address"], "spender": spender, "amount": amount, "risk": risk, "description": f"Approved {amount} to {spender}"})
    except Exception: pass
    try:
        logs_nft = w3.eth.get_logs({"fromBlock": from_block, "toBlock": "latest", "topics": [APPROVAL_FOR_ALL_TOPIC, w3.to_hex(hexstr=wallet_address)]})
        for log in logs_nft:
            operator = w3.to_checksum_address(log["topics"][2][-20:])
            if bool(int(log["data"].hex(), 16)):
                findings.append({"type": "nft_approval_for_all", "token": log["address"], "operator": operator, "risk": "HIGH", "description": f"Full NFT access to {operator}"})
    except Exception: pass
    return findings

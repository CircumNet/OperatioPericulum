from decimal import Decimal
from web3 import Web3
from tronpy import Tron
from tronpy.providers import HTTPProvider
from solana.rpc.api import Client
from .config import settings
EVM={"ethereum":(settings.ethereum_rpc_url,"ETH"),"bsc":(settings.bsc_rpc_url,"BNB"),
     "polygon":(settings.polygon_rpc_url,"POL"),"base":(settings.base_rpc_url,"ETH")}
def get_balance(network:str,address:str)->dict:
    network=network.lower()
    if network in EVM:
        rpc,symbol=EVM[network]
        if not rpc: raise RuntimeError(f"{network} RPC URL is not configured")
        if not Web3.is_address(address): raise ValueError("Invalid EVM address")
        w3=Web3(Web3.HTTPProvider(rpc,request_kwargs={"timeout":12}))
        if not w3.is_connected(): raise RuntimeError(f"Cannot connect to {network} RPC")
        raw=w3.eth.get_balance(Web3.to_checksum_address(address))
        return {"network":network,"address":Web3.to_checksum_address(address),"asset":symbol,
                "raw_balance":str(raw),"formatted_balance":str(Decimal(raw)/Decimal(10**18))}
    if network=="tron":
        if not address.startswith("T") or len(address)!=34: raise ValueError("Expected Base58 TRON address")
        provider=HTTPProvider(settings.tron_full_node,api_key=settings.tron_api_key or None)
        client=Tron(provider=provider); value=client.get_account_balance(address)
        raw=int(Decimal(str(value))*Decimal(1_000_000))
        return {"network":"tron","address":address,"asset":"TRX","raw_balance":str(raw),"formatted_balance":str(value)}
    if network=="solana":
        if not 32<=len(address)<=44: raise ValueError("Invalid Solana public address length")
        result=Client(settings.solana_rpc_url).get_balance(address)
        raw=result.value
        return {"network":"solana","address":address,"asset":"SOL","raw_balance":str(raw),
                "formatted_balance":str(Decimal(raw)/Decimal(10**9))}
    raise ValueError("Unsupported network")

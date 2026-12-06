from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from .config import settings
from .database import get_db
from .models import Campaign, Claim, ClaimStatus, AuditEvent
from .schemas import CampaignCreate, CampaignOut, EligibilityRequest, BalanceOut, NETWORKS
from .chains import get_balance
app=FastAPI(title="MultiChain Campaign & Wallet Platform",version="0.1.0")
origins=[x.strip() for x in settings.cors_origins.split(",") if x.strip()]
app.add_middleware(CORSMiddleware,allow_origins=origins,allow_credentials=False,allow_methods=["GET","POST"],allow_headers=["*"])
@app.get("/health")
def health(): return {"status":"ok","environment":settings.app_env}
@app.get("/api/v1/networks")
def networks():
    return [{"id":"tron","name":"TRON","native_asset":"TRX"},{"id":"solana","name":"Solana","native_asset":"SOL"},
    {"id":"bsc","name":"BNB Smart Chain","native_asset":"BNB","chain_id":56},
    {"id":"ethereum","name":"Ethereum","native_asset":"ETH","chain_id":1},
    {"id":"polygon","name":"Polygon","native_asset":"POL","chain_id":137},
    {"id":"base","name":"Base","native_asset":"ETH","chain_id":8453}]
@app.get("/api/v1/wallets/{network}/{address}/balance",response_model=BalanceOut)
def wallet_balance(network:str,address:str):
    if network not in NETWORKS: raise HTTPException(400,"Unsupported network")
    try: return get_balance(network,address)
    except (ValueError,RuntimeError) as exc: raise HTTPException(400,str(exc)) from exc
    except Exception as exc: raise HTTPException(502,f"RPC request failed: {type(exc).__name__}") from exc
@app.post("/api/v1/campaigns",response_model=CampaignOut,status_code=201)
def create_campaign(payload:CampaignCreate,db:Session=Depends(get_db)):
    if payload.network not in NETWORKS: raise HTTPException(400,"Unsupported network")
    campaign=Campaign(**payload.model_dump(mode="json"))
    db.add(campaign); db.add(AuditEvent(actor="local-operator",action="campaign.create",resource_type="campaign",
        resource_id=payload.slug,details={"network":payload.network,"token":payload.token_symbol}))
    try: db.commit(); db.refresh(campaign)
    except IntegrityError: db.rollback(); raise HTTPException(409,"Campaign slug already exists")
    return campaign
@app.get("/api/v1/campaigns",response_model=list[CampaignOut])
def list_campaigns(db:Session=Depends(get_db)):
    return db.query(Campaign).order_by(Campaign.created_at.desc()).limit(100).all()
@app.post("/api/v1/claims/eligibility")
def check_eligibility(payload:EligibilityRequest,db:Session=Depends(get_db)):
    if payload.network not in NETWORKS: raise HTTPException(400,"Unsupported network")
    campaign=db.get(Campaign,payload.campaign_id)
    if not campaign or not campaign.is_active: raise HTTPException(404,"Active campaign not found")
    if campaign.network!=payload.network: raise HTTPException(400,"Wallet network does not match campaign")
    claim=Claim(campaign_id=campaign.id,wallet_address=payload.wallet_address,network=payload.network,
        status=ClaimStatus.eligible,eligibility_reason="Development policy: active campaign and matching network")
    db.add(claim); db.add(AuditEvent(actor="claimant-wallet",action="claim.eligibility_checked",
        resource_type="campaign",resource_id=str(campaign.id),details={"network":payload.network}))
    db.commit(); db.refresh(claim)
    return {"claim_id":claim.id,"status":claim.status.value,"reason":claim.eligibility_reason,
        "next_step":"Integrate an audited claim contract and require explicit wallet confirmation."}
@app.post("/api/v1/lab/simulate-signature-rejection")
def simulate_signature_rejection(attempts:int=1):
    if not 1<=attempts<=10: raise HTTPException(400,"Use 1 to 10 simulated attempts")
    events=[{"attempt":i,"result":"user_rejected","broadcast":False} for i in range(1,attempts+1)]
    return {"mode":"simulation_only","wallet_contacted":False,"transaction_broadcast":False,
        "events":events,"risk_finding":"Repeated signature prompts are a coercive UX indicator."}

import enum
from datetime import datetime, timezone
from sqlalchemy import String, DateTime, Boolean, ForeignKey, Text, Enum, JSON
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base
def utcnow():
    return datetime.now(timezone.utc)
class ClaimStatus(str, enum.Enum):
    pending="pending"; eligible="eligible"; submitted="submitted"; confirmed="confirmed"; rejected="rejected"
class User(Base):
    __tablename__="users"
    id: Mapped[int]=mapped_column(primary_key=True)
    email: Mapped[str]=mapped_column(String(320),unique=True,index=True)
    role: Mapped[str]=mapped_column(String(32),default="operator")
    is_active: Mapped[bool]=mapped_column(Boolean,default=True)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=utcnow)
class Campaign(Base):
    __tablename__="campaigns"
    id: Mapped[int]=mapped_column(primary_key=True)
    slug: Mapped[str]=mapped_column(String(100),unique=True,index=True)
    title: Mapped[str]=mapped_column(String(200))
    description: Mapped[str]=mapped_column(Text,default="")
    network: Mapped[str]=mapped_column(String(32))
    token_symbol: Mapped[str]=mapped_column(String(24))
    token_contract: Mapped[str|None]=mapped_column(String(128),nullable=True)
    allocation: Mapped[str]=mapped_column(String(80),default="0")
    destination_url: Mapped[str]=mapped_column(String(2048))
    starts_at: Mapped[datetime|None]=mapped_column(DateTime(timezone=True),nullable=True)
    ends_at: Mapped[datetime|None]=mapped_column(DateTime(timezone=True),nullable=True)
    is_active: Mapped[bool]=mapped_column(Boolean,default=False)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=utcnow)
class Wallet(Base):
    __tablename__="wallets"
    id: Mapped[int]=mapped_column(primary_key=True)
    owner_user_id: Mapped[int|None]=mapped_column(ForeignKey("users.id"),nullable=True)
    network: Mapped[str]=mapped_column(String(32),index=True)
    address: Mapped[str]=mapped_column(String(128),index=True)
    label: Mapped[str]=mapped_column(String(100),default="")
    verified: Mapped[bool]=mapped_column(Boolean,default=False)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=utcnow)
class Claim(Base):
    __tablename__="claims"
    id: Mapped[int]=mapped_column(primary_key=True)
    campaign_id: Mapped[int]=mapped_column(ForeignKey("campaigns.id"),index=True)
    wallet_address: Mapped[str]=mapped_column(String(128),index=True)
    network: Mapped[str]=mapped_column(String(32))
    status: Mapped[ClaimStatus]=mapped_column(Enum(ClaimStatus),default=ClaimStatus.pending)
    eligibility_reason: Mapped[str]=mapped_column(Text,default="")
    tx_hash: Mapped[str|None]=mapped_column(String(160),nullable=True)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=utcnow)
class Transaction(Base):
    __tablename__="transactions"
    id: Mapped[int]=mapped_column(primary_key=True)
    network: Mapped[str]=mapped_column(String(32),index=True)
    tx_hash: Mapped[str]=mapped_column(String(160),index=True)
    wallet_address: Mapped[str]=mapped_column(String(128),index=True)
    direction: Mapped[str]=mapped_column(String(16),default="observed")
    status: Mapped[str]=mapped_column(String(32),default="observed")
    amount: Mapped[str|None]=mapped_column(String(100),nullable=True)
    metadata_json: Mapped[dict]=mapped_column(JSON,default=dict)
    observed_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=utcnow)
class WithdrawalRequest(Base):
    __tablename__="withdrawal_requests"
    id: Mapped[int]=mapped_column(primary_key=True)
    network: Mapped[str]=mapped_column(String(32))
    asset: Mapped[str]=mapped_column(String(32))
    destination_address: Mapped[str]=mapped_column(String(128))
    amount: Mapped[str]=mapped_column(String(100))
    status: Mapped[str]=mapped_column(String(32),default="pending_review")
    requested_by: Mapped[str]=mapped_column(String(320))
    approved_by: Mapped[str|None]=mapped_column(String(320),nullable=True)
    tx_hash: Mapped[str|None]=mapped_column(String(160),nullable=True)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=utcnow)
class AuditEvent(Base):
    __tablename__="audit_events"
    id: Mapped[int]=mapped_column(primary_key=True)
    actor: Mapped[str]=mapped_column(String(320),default="system")
    action: Mapped[str]=mapped_column(String(100),index=True)
    resource_type: Mapped[str]=mapped_column(String(100))
    resource_id: Mapped[str]=mapped_column(String(100),default="")
    details: Mapped[dict]=mapped_column(JSON,default=dict)
    created_at: Mapped[datetime]=mapped_column(DateTime(timezone=True),default=utcnow)

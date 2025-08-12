from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional

from sqlalchemy import (
    create_engine, String, Text, Integer, Float, DateTime, Boolean, ForeignKey,
    CheckConstraint, func, select, Index
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker
from sqlalchemy.dialects.postgresql import JSONB

from config import Config


class Base(DeclarativeBase):
    pass


class Tenant(Base):
    __tablename__ = "tenants"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    code: Mapped[str] = mapped_column(String(50), nullable=False, unique=True, index=True)
    domain: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, unique=True)
    logo_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    default_language: Mapped[str] = mapped_column(String(10), nullable=False, default="pt-BR")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), nullable=False)

    users: Mapped[List["User"]] = relationship("User", back_populates="tenant")


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    role: Mapped[str] = mapped_column(String(20), nullable=False, default="user")  # user|admin|superadmin
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    password_hash: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), nullable=False)

    tenant: Mapped["Tenant"] = relationship("Tenant", back_populates="users")

    __table_args__ = (
        Index("uq_users_tenant_email", "tenant_id", "email", unique=True),
        CheckConstraint("role in ('user','admin','superadmin')", name="ck_user_role"),
    )


class Agent(Base):
    __tablename__ = "agents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    channel: Mapped[str] = mapped_column(String(50), nullable=False, default="whatsapp")
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="active")
    config: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), nullable=False)


class Contact(Base):
    __tablename__ = "contacts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), index=True)
    name: Mapped[Optional[str]] = mapped_column(String(200))
    phone: Mapped[Optional[str]] = mapped_column(String(50), index=True)
    email: Mapped[Optional[str]] = mapped_column(String(255))
    tags: Mapped[Optional[dict]] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), nullable=False)


class KnowledgeBase(Base):
    __tablename__ = "knowledge_base"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    source_url: Mapped[Optional[str]] = mapped_column(String(512))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), nullable=False)


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[int] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), index=True)
    agent_id: Mapped[Optional[int]] = mapped_column(ForeignKey("agents.id", ondelete="SET NULL"), nullable=True, index=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), nullable=False, index=True)
    direction: Mapped[str] = mapped_column(String(10), nullable=False)  # in|out
    phone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, index=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    model: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    response_time: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    __table_args__ = (
        CheckConstraint("direction in ('in','out')", name="ck_message_direction"),
    )


class LoginAttempt(Base):
    __tablename__ = "login_attempts"

    key: Mapped[str] = mapped_column(String(255), primary_key=True)
    count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    lock_until: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=func.now(), onupdate=func.now(), nullable=False)


# Engine e sessão
engine = create_engine(Config.DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def init_db() -> None:
    Base.metadata.create_all(engine)
    # Garante tenant "default"
    with SessionLocal() as session:
        tenant = session.scalar(select(Tenant).where(Tenant.code == "default"))
        if not tenant:
            tenant = Tenant(name="Padrão", code="default", default_language="pt-BR")
            session.add(tenant)
            session.commit()


def get_default_tenant_id(session=None) -> int:
    owns_session = session is None
    if owns_session:
        session = SessionLocal()
    try:
        tenant_id = session.scalar(select(Tenant.id).where(Tenant.code == "default"))
        if not tenant_id:
            tenant = Tenant(name="Padrão", code="default", default_language="pt-BR")
            session.add(tenant)
            session.commit()
            session.refresh(tenant)
            return tenant.id
        return tenant_id
    finally:
        if owns_session:
            session.close()


# Tenants
def get_tenant_by_code(tenant_code: str = "default") -> Optional[Dict[str, Any]]:
    with SessionLocal() as session:
        row = session.scalar(select(Tenant).where(Tenant.code == tenant_code))
        if not row:
            return None
        return {
            "id": row.id,
            "name": row.name,
            "code": row.code,
            "domain": row.domain,
            "logo_url": row.logo_url,
            "default_language": row.default_language,
            "created_at": row.created_at.isoformat() if row.created_at else None,
        }


def update_tenant_branding(tenant_code: str, name: Optional[str] = None, logo_url: Optional[str] = None, default_language: Optional[str] = None) -> None:
    with SessionLocal() as session:
        tenant = session.scalar(select(Tenant).where(Tenant.code == tenant_code))
        if not tenant:
            tenant = Tenant(name=name or tenant_code, code=tenant_code)
            session.add(tenant)
            session.flush()
        if name is not None:
            tenant.name = name
        if logo_url is not None:
            tenant.logo_url = logo_url
        if default_language is not None:
            tenant.default_language = default_language
        session.commit()


def get_tenant_by_domain(domain: str) -> Optional[Dict[str, Any]]:
    if not domain:
        return None
    domain = domain.split(':', 1)[0].lower()
    with SessionLocal() as session:
        row = session.scalar(select(Tenant).where(Tenant.domain == domain))
        if not row:
            return None
        return {
            "id": row.id,
            "name": row.name,
            "code": row.code,
            "domain": row.domain,
            "logo_url": row.logo_url,
            "default_language": row.default_language,
            "created_at": row.created_at.isoformat() if row.created_at else None,
        }


# Messages
def save_message(direction: str, content: str, phone: Optional[str] = None,
                 status: Optional[str] = None, model: Optional[str] = None,
                 response_time: Optional[float] = None,
                 timestamp: Optional[datetime] = None,
                 tenant_id: Optional[int] = None,
                 agent_id: Optional[int] = None) -> None:
    with SessionLocal() as session:
        tid = tenant_id or get_default_tenant_id(session)
        msg = Message(
            tenant_id=tid,
            agent_id=agent_id,
            timestamp=timestamp or datetime.now(),
            direction=direction,
            phone=phone,
            content=content,
            status=status,
            model=model,
            response_time=response_time,
        )
        session.add(msg)
        session.commit()


def list_messages(limit: int = 100, offset: int = 0, tenant_id: Optional[int] = None) -> List[Dict[str, Any]]:
    with SessionLocal() as session:
        tid = tenant_id or get_default_tenant_id(session)
        rows = session.execute(
            select(
                Message.id,
                Message.timestamp,
                Message.direction,
                Message.phone,
                Message.content,
                Message.status,
                Message.model,
                Message.response_time,
            )
            .where(Message.tenant_id == tid)
            .order_by(Message.id.desc())
            .limit(limit)
            .offset(offset)
        ).all()
        return [
            {
                "id": r.id,
                "timestamp": r.timestamp.isoformat() if isinstance(r.timestamp, datetime) else r.timestamp,
                "direction": r.direction,
                "phone": r.phone,
                "content": r.content,
                "status": r.status,
                "model": r.model,
                "response_time": r.response_time,
            }
            for r in rows
        ]


# Users (escopo por tenant default)
def create_user(email: str, name: str, role: str, password_hash: Optional[str], tenant_code: str = "default") -> None:
    with SessionLocal() as session:
        tenant_id = session.scalar(select(Tenant.id).where(Tenant.code == tenant_code)) or get_default_tenant_id(session)
        user = User(tenant_id=tenant_id, email=email.lower(), name=name, role=role, active=True, password_hash=password_hash)
        session.add(user)
        session.commit()


def get_user_by_email(email: str, tenant_code: str = "default") -> Optional[Dict[str, Any]]:
    with SessionLocal() as session:
        tenant_id = session.scalar(select(Tenant.id).where(Tenant.code == tenant_code)) or get_default_tenant_id(session)
        row = session.scalar(select(User).where(User.tenant_id == tenant_id, User.email == email.lower()))
        if not row:
            return None
        return {
            "id": row.id,
            "email": row.email,
            "name": row.name,
            "role": row.role,
            "active": row.active,
            "password_hash": row.password_hash,
            "created_at": row.created_at.isoformat() if row.created_at else None,
        }


def set_user_active(email: str, active: bool, tenant_code: str = "default") -> None:
    with SessionLocal() as session:
        tenant_id = session.scalar(select(Tenant.id).where(Tenant.code == tenant_code)) or get_default_tenant_id(session)
        user = session.scalar(select(User).where(User.tenant_id == tenant_id, User.email == email.lower()))
        if user:
            user.active = bool(active)
            session.commit()


def set_user_role(email: str, role: str, tenant_code: str = "default") -> None:
    with SessionLocal() as session:
        tenant_id = session.scalar(select(Tenant.id).where(Tenant.code == tenant_code)) or get_default_tenant_id(session)
        user = session.scalar(select(User).where(User.tenant_id == tenant_id, User.email == email.lower()))
        if user:
            user.role = role
            session.commit()


def list_users(tenant_code: str = "default") -> List[Dict[str, Any]]:
    with SessionLocal() as session:
        tenant_id = session.scalar(select(Tenant.id).where(Tenant.code == tenant_code)) or get_default_tenant_id(session)
        rows = session.execute(
            select(User.id, User.email, User.name, User.role, User.active, User.created_at)
            .where(User.tenant_id == tenant_id)
            .order_by(User.created_at.desc())
        ).all()
        return [
            {
                "id": r.id,
                "email": r.email,
                "name": r.name,
                "role": r.role,
                "active": r.active,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ]


# Login attempts (persistente global)
def _get_attempt(session, key: str) -> Optional[LoginAttempt]:
    return session.get(LoginAttempt, key)


def get_login_lock_seconds(key: str) -> Optional[int]:
    with SessionLocal() as session:
        rec = _get_attempt(session, key)
        if not rec or not rec.lock_until:
            return None
        now = datetime.now(rec.lock_until.tzinfo)
        if rec.lock_until > now:
            return int((rec.lock_until - now).total_seconds())
        return None


def register_login_failure(key: str, max_attempts: int, lock_minutes: int) -> Optional[int]:
    with SessionLocal() as session:
        now = datetime.now()
        rec = _get_attempt(session, key)
        if not rec:
            rec = LoginAttempt(key=key, count=0)
            session.add(rec)
            session.flush()
        # Reset se bloqueio expirou
        if rec.lock_until and rec.lock_until <= now:
            rec.count = 0
            rec.lock_until = None
        rec.count = int(rec.count or 0) + 1
        if rec.count >= max_attempts:
            rec.lock_until = now + timedelta(minutes=lock_minutes)
            rec.count = 0
        rec.updated_at = now
        session.commit()
        if rec.lock_until and rec.lock_until > now:
            return int((rec.lock_until - now).total_seconds())
        return None


def clear_login_attempts(key: str) -> None:
    with SessionLocal() as session:
        rec = _get_attempt(session, key)
        if rec:
            session.delete(rec)
            session.commit()

import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.db import get_db
from app.models import NotificationLog, NotificationStatus, User, VerificationChannel, VerificationCode
from app.schemas import (
    LoginIn, RegisterIn, TokenOut, UserOut,
    VerificationConfirmIn, VerificationRequestIn,
)
from app.services.notifications import send_verification_code

router = APIRouter(prefix="/auth", tags=["Authentication"])


def normalize_phone(value: str) -> str:
    return "".join(ch for ch in value if ch.isdigit() or ch == "+")


def destination_for(user: User, channel: VerificationChannel) -> str:
    value = user.email if channel == VerificationChannel.email else user.phone
    if not value:
        raise HTTPException(status_code=400, detail="Ushbu hisobda tanlangan aloqa manzili mavjud emas.")
    return value


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterIn, db: Session = Depends(get_db)):
    email = str(payload.email).lower() if payload.email else None
    phone = normalize_phone(payload.phone) if payload.phone else None
    if email and db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=409, detail="Bu elektron pochta bilan hisob mavjud.")
    if phone and db.scalar(select(User).where(User.phone == phone)):
        raise HTTPException(status_code=409, detail="Bu telefon raqami bilan hisob mavjud.")
    user = User(full_name=payload.full_name.strip(), email=email, phone=phone, password_hash=hash_password(payload.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenOut)
def login(payload: LoginIn, db: Session = Depends(get_db)):
    identifier = payload.identifier.strip()
    if "@" in identifier:
        user = db.scalar(select(User).where(User.email == identifier.lower()))
    else:
        user = db.scalar(select(User).where(User.phone == normalize_phone(identifier)))
    if not user or not verify_password(payload.password, user.password_hash) or not user.is_active:
        raise HTTPException(status_code=401, detail="Elektron pochta/telefon yoki parol noto‘g‘ri.")
    return TokenOut(access_token=create_access_token(str(user.id)))


@router.post("/verification/request")
def request_verification(
    payload: VerificationRequestIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        channel = VerificationChannel(payload.channel)
    except ValueError:
        raise HTTPException(status_code=400, detail="Kanal email yoki phone bo‘lishi kerak.")

    destination = destination_for(user, channel)
    code = f"{secrets.randbelow(1_000_000):06d}"

    provider = "resend" if channel == VerificationChannel.email else "playmobile"
    masked = destination[:2] + "***" + destination[-4:] if len(destination) > 6 else "***"
    provider_message_id = None
    try:
        provider_message_id = send_verification_code(channel=channel.value, destination=destination, code=code)
    except Exception as exc:
        db.add(NotificationLog(
            user_id=user.id, channel=channel, provider=provider,
            destination_masked=masked, status=NotificationStatus.failed,
            error_message=str(exc)[:500],
        ))
        db.commit()
        if isinstance(exc, RuntimeError):
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        raise HTTPException(status_code=502, detail="Tasdiqlash kodi yuborilmadi. Birozdan so‘ng qayta urinib ko‘ring.") from exc

    db.add(NotificationLog(
        user_id=user.id, channel=channel, provider=provider,
        destination_masked=masked, status=NotificationStatus.sent,
        provider_message_id=provider_message_id,
    ))
    record = VerificationCode(
        user_id=user.id,
        channel=channel,
        destination=destination,
        code_hash=hashlib.sha256(code.encode()).hexdigest(),
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=10),
    )
    db.add(record)
    db.commit()
    return {"message": "Tasdiqlash kodi yuborildi.", "expires_in_seconds": 600}


@router.post("/verification/confirm", response_model=UserOut)
def confirm_verification(
    payload: VerificationConfirmIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        channel = VerificationChannel(payload.channel)
    except ValueError:
        raise HTTPException(status_code=400, detail="Kanal email yoki phone bo‘lishi kerak.")
    destination = destination_for(user, channel)
    record = db.scalar(
        select(VerificationCode)
        .where(
            VerificationCode.user_id == user.id,
            VerificationCode.channel == channel,
            VerificationCode.destination == destination,
            VerificationCode.consumed_at.is_(None),
        )
        .order_by(VerificationCode.created_at.desc())
    )
    now = datetime.now(timezone.utc)
    if not record or record.expires_at < now or record.attempts >= 5:
        raise HTTPException(status_code=400, detail="Tasdiqlash kodi mavjud emas, muddati tugagan yoki urinishlar limiti oshgan.")
    record.attempts += 1
    if not secrets.compare_digest(record.code_hash, hashlib.sha256(payload.code.encode()).hexdigest()):
        db.commit()
        raise HTTPException(status_code=400, detail="Tasdiqlash kodi noto‘g‘ri.")
    record.consumed_at = now
    if channel == VerificationChannel.email:
        user.is_email_verified = True
    else:
        user.is_phone_verified = True
    db.commit()
    db.refresh(user)
    return user


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_super_admin
from app.db import get_db
from app.models import (
    MembershipStatus, NotificationLog, NotificationStatus, Organization,
    OrganizationMembership, User, VerificationChannel,
)

router = APIRouter(prefix="/admin", tags=["Super Admin"])


@router.get("/overview")
def overview(_: User = Depends(get_super_admin), db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    since = now - timedelta(days=30)
    return {
        "users_total": db.scalar(select(func.count(User.id))) or 0,
        "users_active": db.scalar(select(func.count(User.id)).where(User.is_active.is_(True))) or 0,
        "organizations_total": db.scalar(select(func.count(Organization.id))) or 0,
        "memberships_pending": db.scalar(select(func.count(OrganizationMembership.id)).where(OrganizationMembership.status == MembershipStatus.pending)) or 0,
        "sms_sent_30d": db.scalar(select(func.count(NotificationLog.id)).where(NotificationLog.channel == VerificationChannel.phone, NotificationLog.status == NotificationStatus.sent, NotificationLog.created_at >= since)) or 0,
        "email_sent_30d": db.scalar(select(func.count(NotificationLog.id)).where(NotificationLog.channel == VerificationChannel.email, NotificationLog.status == NotificationStatus.sent, NotificationLog.created_at >= since)) or 0,
        "notification_failures_30d": db.scalar(select(func.count(NotificationLog.id)).where(NotificationLog.status == NotificationStatus.failed, NotificationLog.created_at >= since)) or 0,
        "generated_at": now.isoformat(),
    }


@router.get("/notifications")
def notifications(
    channel: str | None = Query(default=None, pattern="^(email|phone)$"),
    delivery_status: str | None = Query(default=None, alias="status", pattern="^(sent|failed)$"),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    _: User = Depends(get_super_admin),
    db: Session = Depends(get_db),
):
    query = select(NotificationLog).order_by(NotificationLog.created_at.desc())
    if channel:
        query = query.where(NotificationLog.channel == VerificationChannel(channel))
    if delivery_status:
        query = query.where(NotificationLog.status == NotificationStatus(delivery_status))
    rows = db.scalars(query.limit(limit).offset(offset)).all()
    return [{
        "id": str(row.id), "user_id": str(row.user_id) if row.user_id else None,
        "channel": row.channel.value, "provider": row.provider,
        "destination": row.destination_masked, "status": row.status.value,
        "error": row.error_message, "provider_message_id": row.provider_message_id,
        "created_at": row.created_at.isoformat(),
    } for row in rows]


@router.get("/users")
def users(
    q: str | None = Query(default=None, max_length=120),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    _: User = Depends(get_super_admin),
    db: Session = Depends(get_db),
):
    query = select(User).order_by(User.created_at.desc())
    if q:
        pattern = f"%{q.strip()}%"
        query = query.where((User.full_name.ilike(pattern)) | (User.email.ilike(pattern)) | (User.phone.ilike(pattern)))
    rows = db.scalars(query.limit(limit).offset(offset)).all()
    return [{
        "id": str(row.id), "full_name": row.full_name,
        "email": row.email, "phone": row.phone,
        "active": row.is_active, "email_verified": row.is_email_verified,
        "phone_verified": row.is_phone_verified, "created_at": row.created_at.isoformat(),
    } for row in rows]

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.db import get_db
from app.models import MembershipStatus, Organization, OrganizationMembership, User, UserRole
from app.schemas import JoinRequestIn, MembershipOut, OrganizationCreateIn, OrganizationOut

router = APIRouter(prefix="/organizations", tags=["Organizations"])

@router.post("", response_model=OrganizationOut, status_code=status.HTTP_201_CREATED)
def create_organization(payload: OrganizationCreateIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    org = Organization(**payload.model_dump())
    db.add(org)
    db.flush()
    db.add(OrganizationMembership(user_id=user.id, organization_id=org.id, role=UserRole.org_admin, status=MembershipStatus.active))
    db.commit()
    db.refresh(org)
    return org

@router.get("/mine", response_model=list[OrganizationOut])
def my_organizations(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return list(db.scalars(select(Organization).join(OrganizationMembership).where(OrganizationMembership.user_id == user.id, OrganizationMembership.status == MembershipStatus.active)).all())

@router.post("/join-requests", response_model=MembershipOut, status_code=status.HTTP_201_CREATED)
def request_to_join(payload: JoinRequestIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    org = db.get(Organization, payload.organization_id)
    if not org:
        raise HTTPException(status_code=404, detail="Ta’lim tashkiloti topilmadi.")
    existing = db.scalar(select(OrganizationMembership).where(OrganizationMembership.user_id == user.id, OrganizationMembership.organization_id == org.id))
    if existing:
        raise HTTPException(status_code=409, detail="Ushbu tashkilotga a’zolik so‘rovi avval yuborilgan.")
    membership = OrganizationMembership(user_id=user.id, organization_id=org.id, role=UserRole.teacher, status=MembershipStatus.pending)
    db.add(membership)
    db.commit()
    db.refresh(membership)
    return membership

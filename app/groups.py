from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import User, Group, GroupMembership
from app.schemas import (
    GroupCreate,
    GroupResponse,
    GroupMemberCreate,
    GroupMemberResponse
)
from app.auth import get_current_user
from app.permissions import require_group_role


router = APIRouter(
    prefix="/groups",
    tags=["Groups"]
)


@router.post(
    "/",
    response_model=GroupResponse,
    status_code=status.HTTP_201_CREATED
)
def create_group(
    group_data: GroupCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    new_group = Group(
        name=group_data.name.strip(),
        description=group_data.description.strip() if group_data.description else None,
        created_by_id=current_user.id
    )

    db.add(new_group)

    try:
        db.flush()

        membership = GroupMembership(
            user_id=current_user.id,
            group_id=new_group.id,
            role="treasurer"
        )

        db.add(membership)
        db.commit()
        db.refresh(new_group)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to create group."
        )

    return new_group

@router.post(
    "/{group_id}/members",
    response_model=GroupMemberResponse,
    status_code=status.HTTP_201_CREATED
)
def add_group_member(
    group_id: int,
    member_data: GroupMemberCreate,
    membership: GroupMembership = Depends(
        require_group_role("treasurer")
    ),
    db: Session = Depends(get_db)
):
    email = str(member_data.email).lower()

    user = db.query(User).filter(
        User.email == email
    ).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User account not found."
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot add an inactive user."
        )

    existing_membership = db.query(GroupMembership).filter(
        GroupMembership.user_id == user.id,
        GroupMembership.group_id == group_id
    ).first()

    if existing_membership:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User is already a member of this group."
        )

    new_membership = GroupMembership(
        user_id=user.id,
        group_id=group_id,
        role="member"
    )

    db.add(new_membership)

    try:
        db.commit()
        db.refresh(new_membership)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User is already a member of this group."
        )

    return {
        "user_id": user.id,
        "full_name": user.full_name,
        "email": user.email,
        "role": new_membership.role,
        "joined_at": new_membership.joined_at
    }

@router.get(
    "/{group_id}/members",
    response_model=list[GroupMemberResponse]
)
def get_group_members(
    group_id: int,
    membership: GroupMembership = Depends(
        require_group_role("member", "treasurer")
    ),
    db: Session = Depends(get_db)
):
    memberships = db.query(GroupMembership).filter(
        GroupMembership.group_id == group_id
    ).all()

    return [
        {
            "user_id": item.user.id,
            "full_name": item.user.full_name,
            "email": item.user.email,
            "role": item.role,
            "joined_at": item.joined_at
        }
        for item in memberships
    ]
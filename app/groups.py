from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, Group, GroupMembership
from app.schemas import GroupCreate, GroupResponse
from app.auth import get_current_user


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
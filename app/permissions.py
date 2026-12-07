from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, GroupMembership
from app.auth import get_current_user

def require_group_role(*allowed_roles: str):

    def role_checker(
        group_id: int,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
    ) -> GroupMembership:

        membership = db.query(GroupMembership).filter(
            GroupMembership.user_id == current_user.id,
            GroupMembership.group_id == group_id
        ).first()

        if membership is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You are not a member of this group."
            )

        if membership.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action."
            )

        return membership

    return role_checker
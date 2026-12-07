from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, GroupMembership, Contribution
from app.schemas import (
    ContributionCreate,
    ContributionCreated,
    ContributionVerify,
    ContributionResponse
)
from app.auth import get_current_user
from app.permissions import require_group_role


router = APIRouter(
    prefix="/groups",
    tags=["Contributions"]
)


@router.post(
    "/{group_id}/contributions",
    response_model=ContributionCreated,
    status_code=status.HTTP_201_CREATED
)
def submit_contribution(
    group_id: int,
    contribution_data: ContributionCreate,
    current_user: User = Depends(get_current_user),
    membership: GroupMembership = Depends(
        require_group_role("member", "treasurer")
    ),
    db: Session = Depends(get_db)
):

    reference = contribution_data.transaction_reference.strip()

    existing_contribution = db.query(Contribution).filter(
        Contribution.payment_source == contribution_data.payment_source,
        Contribution.transaction_reference == reference,
        Contribution.status != "rejected"
    ).first()

    if existing_contribution:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This transaction reference has already been submitted."
        )

    new_contribution = Contribution(
        group_id=group_id,
        user_id=current_user.id,
        amount=contribution_data.amount,
        payment_source=contribution_data.payment_source,
        transaction_reference=reference,
        payment_date=contribution_data.payment_date,
        status="pending"
    )

    db.add(new_contribution)
    db.commit()
    db.refresh(new_contribution)

    return new_contribution


@router.post(
    "/{group_id}/contributions/{contribution_id}/verify",
    response_model=ContributionResponse
)
def verify_contribution(
    group_id: int,
    contribution_id: int,
    verification_data: ContributionVerify,
    current_user: User = Depends(get_current_user),
    membership: GroupMembership = Depends(
        require_group_role("treasurer")
    ),
    db: Session = Depends(get_db)
):

    contribution = db.query(Contribution).filter(
        Contribution.id == contribution_id,
        Contribution.group_id == group_id
    ).first()

    if contribution is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contribution not found."
        )

    if contribution.user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot verify your own contribution."
        )

    if contribution.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This contribution has already been processed."
        )

    submitted_reference = contribution.transaction_reference.strip().casefold()
    verified_reference = verification_data.transaction_reference.strip().casefold()

    submitted_amount = contribution.amount
    verified_amount = verification_data.amount

    contribution.verification_reference = (
        verification_data.transaction_reference.strip()
    )

    contribution.verification_amount = verified_amount
    contribution.verified_by_id = current_user.id
    contribution.verified_at = datetime.now(timezone.utc)

    if (
        submitted_reference == verified_reference
        and submitted_amount == verified_amount
    ):
        contribution.status = "verified"

    else:
        contribution.status = "rejected"

        contribution.rejection_reason = (
            "The independently supplied payment amount or transaction "
            "reference does not match the submitted information."
        )

    db.commit()
    db.refresh(contribution)

    return contribution


@router.get(
    "/{group_id}/contributions",
    response_model=list[ContributionResponse]
)
def get_group_contributions(
    group_id: int,
    current_user: User = Depends(get_current_user),
    membership: GroupMembership = Depends(
        require_group_role("member", "treasurer")
    ),
    db: Session = Depends(get_db)
):

    contributions = db.query(Contribution).filter(
        Contribution.group_id == group_id
    ).order_by(
        Contribution.created_at.desc()
    ).all()

    return contributions
from datetime import timedelta
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.database import get_async_session
from app.models import Plan, Subscription
from app.schemas import SubscriptionCreate, SubscriptionRead

router = APIRouter()


@router.post("/", response_model=SubscriptionRead, status_code=status.HTTP_201_CREATED)
async def create_subscription(
    subscription: SubscriptionCreate, session: AsyncSession = Depends(get_async_session)
):
    """Create new subscription with error handling for missing Plan and DB constraints."""
    statement = select(Plan).where(Plan.id == subscription.plan_id)
    result = await session.execute(statement)  # Added await here
    plan = result.scalar_one_or_none()  # Then call scalar_one_or_none() on the result

    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Plan with ID {subscription.plan_id} not found.",
        )

    try:
        subscription.end_date = subscription.start_date + timedelta(days=plan.duration)
    except TypeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid plan configuration (duration is not a valid number).",
        )

    db_subscription = Subscription.model_validate(subscription)
    session.add(db_subscription)

    try:
        await session.commit()
        await session.refresh(db_subscription)
        return db_subscription
    except IntegrityError as e:
        await session.rollback()
        error_detail = str(e.orig).lower()

        # Check for foreign key violations (SQLite and Postgres)
        if "foreign key constraint" in error_detail or "foreign key" in error_detail:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="The referenced member or plan ID does not exist.",
            )
        # Check for unique constraint violations
        elif (
            "duplicate key" in error_detail
            or "unique constraint" in error_detail
            or "unique" in error_detail
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Subscription conflicts with an existing record.",
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid data provided for subscription creation.",
            )


@router.get("/", response_model=List[SubscriptionRead])
async def read_all_subscriptions(
    offset: int = 0,
    limit: int = 100,
    session: AsyncSession = Depends(get_async_session),
):
    """List all subscriptions."""
    statement = select(Subscription).offset(offset).limit(limit)
    results = await session.execute(statement)
    subscriptions = results.scalars().all()
    return subscriptions

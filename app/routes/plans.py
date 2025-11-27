from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.database import get_async_session
from app.models import Plan
from app.schemas import PlanCreate, PlanRead

router = APIRouter()


@router.post("/", response_model=PlanRead, status_code=status.HTTP_201_CREATED)
async def create_plan(
    plan: PlanCreate, session: AsyncSession = Depends(get_async_session)
):
    """Create new plan, handling potential unique constraint errors."""
    db_plan = Plan.model_validate(plan)
    session.add(db_plan)
    try:
        await session.commit()
        await session.refresh(db_plan)
        return db_plan
    except IntegrityError as e:
        await session.rollback()
        error_detail = str(e.orig).lower()

        if (
            "duplicate key" in error_detail
            or "unique constraint" in error_detail
            or "unique" in error_detail
        ):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A plan with this unique identifier (e.g., name) already exists.",
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid data provided for plan creation.",
            )


@router.get("/", response_model=List[PlanRead])
async def read_all_plans(
    session: AsyncSession = Depends(get_async_session),
):
    """List all plans."""
    statement = select(Plan)

    results = await session.execute(statement)
    plans = results.scalars().all()

    return plans

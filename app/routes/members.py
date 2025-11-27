from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.database import get_async_session
from app.models import Attendance, Member, MemberStatus
from app.schemas import (AttendanceBase, AttendanceRead, MemberCreate,
                         MemberRead, MemberReadWithSubscriptions)

router = APIRouter()


@router.post("/", response_model=MemberRead, status_code=status.HTTP_201_CREATED)
async def create_member(
    member: MemberCreate, session: AsyncSession = Depends(get_async_session)
):
    """Create new member, handling duplicate key errors."""
    db_member = Member.model_validate(member)
    session.add(db_member)
    try:
        await session.commit()
        await session.refresh(db_member)
        return db_member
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
                detail="A member with the provided unique information (e.g., phone) already exists.",
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid data provided for member creation.",
            )


@router.get("/", response_model=List[MemberRead])
async def read_all_members(
    status: Optional[MemberStatus] = Query(None),
    offset: int = 0,
    limit: int = 100,
    session: AsyncSession = Depends(get_async_session),
):
    """Retrieve a list of all members, filtered by status."""
    statement = select(Member)

    if status is not None:
        statement = statement.where(Member.status == status)

    statement = statement.offset(offset).limit(limit)

    results = await session.execute(statement)
    members = results.scalars().all()

    return members


@router.get(
    "/{member_id}/current-subscription", response_model=MemberReadWithSubscriptions
)
async def read_member_subscriptions(
    member_id: int, session: AsyncSession = Depends(get_async_session)
):
    """Retrieve a member's active subscriptions."""
    member = await session.get(Member, member_id)
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Member not found"
        )

    await session.refresh(member, attribute_names=["subscriptions"])
    current_date = datetime.now()
    active_subscriptions = [
        subscription
        for subscription in member.subscriptions
        if subscription.start_date < current_date < subscription.end_date
    ]
    return MemberReadWithSubscriptions.model_validate(
        member, update={"subscriptions": active_subscriptions}
    )


@router.get("/{member_id}/attendance", response_model=List[AttendanceRead])
async def read_member_attendance(
    member_id: int, session: AsyncSession = Depends(get_async_session)
):
    """Retrieve a list of all attendance records for a specific member."""

    member = await session.get(Member, member_id)
    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Member not found"
        )

    statement = (
        select(Attendance)
        .where(Attendance.member_id == member_id)
        .order_by(Attendance.time.desc())
    )

    results = await session.execute(statement)
    attendance_records = results.scalars().all()

    return attendance_records


@router.get("/{member_id}/check-ins", response_model=int)
async def read_member_total_check_ins(
    member_id: int, session: AsyncSession = Depends(get_async_session)
) -> int:
    """
    Retrieve the total number of check-ins for a specific member.
    This count is automatically maintained by a database trigger.
    """
    member = await session.get(Member, member_id)

    if not member:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Member not found"
        )

    return member.total_check_ins

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlmodel.ext.asyncio.session import AsyncSession

from app.database import get_async_session
from app.models import Attendance, AttendanceCheck
from app.schemas import AttendanceBase, AttendanceRead

router = APIRouter()


async def _process_attendance(
    member_id: int, check_type: AttendanceCheck, session: AsyncSession
):
    """Handles the common logic for creating an attendance record, private as it should not be used outside this route"""
    db_attendance = Attendance(
        member_id=member_id, check=check_type, time=datetime.now()
    )

    try:
        session.add(db_attendance)
        await session.commit()
        await session.refresh(db_attendance)
        return db_attendance
    except IntegrityError:
        # to catch member not in table error
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Member with ID {member_id} not found.",
        )


@router.post(
    "/check-in", response_model=AttendanceRead, status_code=status.HTTP_201_CREATED
)
async def create_check_in(
    attendance: AttendanceBase, session: AsyncSession = Depends(get_async_session)
):
    """Creates a new attendance record (Check-In) for a member."""
    return await _process_attendance(
        member_id=attendance.member_id, check_type=AttendanceCheck.IN, session=session
    )


@router.post(
    "/check-out", response_model=AttendanceRead, status_code=status.HTTP_201_CREATED
)
async def create_check_out(
    attendance: AttendanceBase, session: AsyncSession = Depends(get_async_session)
):
    """Creates a new attendance record (Check-Out) for a member."""
    return await _process_attendance(
        member_id=attendance.member_id, check_type=AttendanceCheck.OUT, session=session
    )

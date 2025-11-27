from datetime import datetime
from typing import List

from sqlmodel import SQLModel

from app.models import (Attendance, AttendanceCheck, Member, MemberStatus,
                        Plan, Subscription)

## 📝 Attendance Schemas


class AttendanceBase(SQLModel):
    """Base schema for Attendance."""

    # member_id is required for creation
    member_id: int


class AttendanceCreate(AttendanceBase):
    """Schema for creating a new Attendance record."""

    # time should usually be set by the server, but keep it for completeness
    time: datetime = datetime.now()
    check: AttendanceCheck


## 👤 Member Schemas


class MemberBase(SQLModel):
    """Schema for fields required during creation or update."""

    name: str
    phone: str
    status: MemberStatus = MemberStatus.ACTIVE
    total_check_ins: int = 0


class MemberCreate(MemberBase):
    """Schema for creating a new Member (same as base)."""

    pass


## 📜 Plan Schemas


class PlanBase(SQLModel):
    """Schema for fields required during creation or update."""

    name: str
    price: float
    duration: int


class PlanCreate(PlanBase):
    """Schema for creating a new Plan (same as base)."""

    pass


## 📝 Subscription Schemas


class SubscriptionBase(SQLModel):
    """Schema for fields required to create a Subscription."""

    member_id: int
    plan_id: int
    start_date: datetime
    end_date: datetime | None = None


class SubscriptionCreate(SubscriptionBase):
    """Schema for creating a new Subscription (same as base)."""

    pass


# --- Read Schemas (Used for output) ---


# Forward declarations for relationships
class PlanRead(PlanBase):
    id: int
    created_at: datetime
    # The List["SubscriptionRead"] will be defined later


class AttendanceRead(AttendanceBase):
    """Schema for reading an Attendance record."""

    id: int
    check: AttendanceCheck  # Added this field!
    time: datetime
    # Note: member_id is inherited from AttendanceBase


class MemberRead(MemberBase):
    id: int
    created_at: datetime
    # The List["SubscriptionRead"] and List["AttendanceRead"] will be defined later


# --- Final Read Schemas (Including IDs and timestamps) ---


class SubscriptionRead(SubscriptionBase):
    """Schema for reading a Subscription, including IDs and timestamps."""

    id: int
    start_date: datetime


# --- Schemas with Relationships (Used for detailed output) ---


class PlanReadWithSubscriptions(PlanRead):
    """Schema for reading a Plan, including its list of Subscriptions."""

    subscriptions: List[SubscriptionRead] = []


class MemberReadWithSubscriptions(MemberRead):
    """Schema for reading a Member, including their list of Subscriptions."""

    subscriptions: List[SubscriptionRead] = []


class MemberReadWithAttendance(MemberReadWithSubscriptions):
    """
    Schema for reading a Member, including their list of Subscriptions
    AND their list of Attendance records.
    """

    attendance: List[AttendanceRead] = []


class SubscriptionReadWithRelations(SubscriptionRead):
    """Schema for reading a Subscription, including details of the Member and Plan."""

    member: MemberRead
    plan: PlanRead


class AttendanceReadWithMember(AttendanceRead):
    """Schema for reading Attendance with Member details."""

    member: MemberRead


# Update forward references for relationships to allow nesting
PlanRead.model_rebuild()
MemberRead.model_rebuild()

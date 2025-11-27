from datetime import datetime
from enum import Enum
from typing import List, Optional

from sqlmodel import Field, Relationship, SQLModel, UniqueConstraint


class MemberStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


class AttendanceCheck(str, Enum):
    IN = "in"
    OUT = "out"


class Member(SQLModel, table=True):
    __tablename__ = "member"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, nullable=False, max_length=255)
    phone: str = Field(nullable=False, unique=True, max_length=15)
    status: MemberStatus = Field(default=MemberStatus.ACTIVE)
    total_check_ins: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    subscriptions: List["Subscription"] = Relationship(back_populates="member")
    attendance: List["Attendance"] = Relationship(back_populates="member")

    def __repr__(self):
        return f"Member(id={self.id!r}, name={self.name!r})"


class Plan(SQLModel, table=True):
    __tablename__ = "plan"

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True, unique=True, max_length=255)
    price: float = Field(default=0.0)
    duration: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    subscriptions: List["Subscription"] = Relationship(back_populates="plan")


class Subscription(SQLModel, table=True):
    __tablename__ = "subscription"

    id: Optional[int] = Field(default=None, primary_key=True)
    member_id: int = Field(foreign_key="member.id")
    plan_id: int = Field(foreign_key="plan.id")
    start_date: datetime = Field(nullable=False)
    end_date: datetime = Field(nullable=False)
    member: Member = Relationship(back_populates="subscriptions")
    plan: Plan = Relationship(back_populates="subscriptions")

    __table_args__ = (
        UniqueConstraint("member_id", "plan_id", name="unique_member_plan"),
    )


class Attendance(SQLModel, table=True):
    __tablename__ = "attendance"

    id: Optional[int] = Field(default=None, primary_key=True)
    member_id: int = Field(foreign_key="member.id")
    check: AttendanceCheck = Field(nullable=False)
    time: datetime = Field(default_factory=datetime.now, nullable=False)
    member: Member = Relationship(back_populates="attendance")

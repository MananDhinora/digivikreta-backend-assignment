import asyncio
from typing import Any, Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlmodel import SQLModel, text

from app.database import get_async_session
from app.main import app
from app.models import (Attendance, AttendanceCheck, Member, MemberStatus,
                        Plan, Subscription)

# Use the async driver for SQLite
TEST_DB_URL = "sqlite+aiosqlite:///:memory:"
async_engine = create_async_engine(TEST_DB_URL, echo=False)


# --- Fixtures ---
@pytest.fixture(scope="session")
def event_loop(request) -> Generator:
    """Create an instance of the default event loop for the session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function", autouse=True)
async def setup_db() -> Generator[None, None, None]:
    """Sets up tables and adds the SQLite trigger substitute using async engine."""
    # Use the async engine to create tables
    async with async_engine.begin() as conn:
        # Enable foreign key constraints for SQLite
        await conn.execute(text("PRAGMA foreign_keys=ON"))

        await conn.run_sync(SQLModel.metadata.create_all)

        # Execute the trigger SQL using the async engine
        # Only increment on check-in (when check = 'IN')
        # Note: "check" is a reserved keyword in SQLite, so we use double quotes
        sqlite_trigger_sql = """
        CREATE TRIGGER IF NOT EXISTS trg_increment_check_ins_sqlite
        AFTER INSERT ON attendance
        WHEN NEW."check" = 'IN'
        BEGIN
            UPDATE member
            SET total_check_ins = total_check_ins + 1
            WHERE id = NEW.member_id;
        END;
        """
        await conn.execute(text(sqlite_trigger_sql))

        # Add unique constraint for subscriptions (prevent duplicate active subscriptions)
        # This prevents a member from having multiple subscriptions to the same plan
        unique_subscription_sql = """
        CREATE UNIQUE INDEX IF NOT EXISTS idx_unique_member_plan_subscription
        ON subscription(member_id, plan_id);
        """
        await conn.execute(text(unique_subscription_sql))

        # Add unique constraint for member phone
        unique_member_phone_sql = """
        CREATE UNIQUE INDEX IF NOT EXISTS idx_unique_member_phone
        ON member(phone);
        """
        await conn.execute(text(unique_member_phone_sql))

        # Add unique constraint for plan name
        unique_plan_name_sql = """
        CREATE UNIQUE INDEX IF NOT EXISTS idx_unique_plan_name
        ON plan(name);
        """
        await conn.execute(text(unique_plan_name_sql))

    yield

    # Clean up tables after the test
    async with async_engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.drop_all)


@pytest.fixture(scope="function")
async def async_test_session() -> Generator[AsyncSession, None, None]:
    """Provides a transactional asynchronous session for testing."""
    async with async_engine.connect() as connection:
        # Begin a non-autocommit transaction
        async with connection.begin() as transaction:
            # Bind an AsyncSession to the connection
            async_session = AsyncSession(bind=connection, expire_on_commit=False)
            yield async_session
            # Rollback the transaction after the test is complete
            await transaction.rollback()
            await async_session.close()


@pytest.fixture(scope="function")
async def override_get_async_session(
    async_test_session: AsyncSession,
) -> Generator[None, None, None]:
    """Overrides the FastAPI dependency with the test session."""

    async def get_test_session() -> AsyncSession:
        yield async_test_session

    app.dependency_overrides[get_async_session] = get_test_session
    yield
    app.dependency_overrides.pop(get_async_session)


@pytest.fixture(scope="function")
def client(override_get_async_session: Any) -> TestClient:
    """A synchronous TestClient that uses the overridden database session."""
    with TestClient(app=app, base_url="http://test") as client:
        yield client

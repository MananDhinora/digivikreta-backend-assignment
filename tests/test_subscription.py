from datetime import datetime, timedelta

import pytest
from fastapi import status
from httpx import AsyncClient

BASE_URL = "/api/subscriptions"
MEMBERS_URL = "/api/members"
PLANS_URL = "/api/plans"

# --- FIXTURES ---


@pytest.fixture
async def create_test_member_id(client: AsyncClient):
    """Creates a Member and returns their ID."""
    member_data = {
        "name": "Sub Test Member",
        "phone": "2223334445",
        "email": "sub.test.member@example.com",
    }
    response = client.post(MEMBERS_URL + "/", json=member_data)
    assert response.status_code == status.HTTP_201_CREATED
    return response.json()["id"]


@pytest.fixture
async def create_test_plan_id(client: AsyncClient):
    """Creates a Plan with a known duration (30 days) and returns its ID."""
    plan_data = {"name": "Monthly Sub Test", "price": 50.00, "duration": 30}
    response = client.post(PLANS_URL + "/", json=plan_data)
    assert response.status_code == status.HTTP_201_CREATED
    return response.json()["id"]


@pytest.mark.asyncio
async def test_create_subscription_success(
    client: AsyncClient, create_test_member_id: int, create_test_plan_id: int
):
    """Test POST /subscriptions for successful creation and correct end_date calculation."""
    member_id = create_test_member_id
    plan_id = create_test_plan_id
    start_date = datetime.now().strftime("%Y-%m-%d")

    subscription_data = {
        "member_id": member_id,
        "plan_id": plan_id,
        "start_date": start_date,
    }

    response = client.post(BASE_URL + "/", json=subscription_data)

    assert response.status_code == status.HTTP_201_CREATED
    created_sub = response.json()
    assert created_sub["member_id"] == member_id
    assert created_sub["plan_id"] == plan_id

    expected_end_date = datetime.strptime(start_date, "%Y-%m-%d") + timedelta(days=30)
    actual_end_date = datetime.fromisoformat(created_sub["end_date"].split("T")[0])

    assert actual_end_date.date() == expected_end_date.date()


@pytest.mark.asyncio
async def test_create_subscription_missing_plan_id(
    client: AsyncClient, create_test_member_id: int
):
    """Test POST /subscriptions for 404 Not Found due to non-existent plan_id."""
    non_existent_plan_id = 999999
    subscription_data = {
        "member_id": create_test_member_id,
        "plan_id": non_existent_plan_id,
        "start_date": datetime.now().strftime("%Y-%m-%d"),
    }

    response = client.post(BASE_URL + "/", json=subscription_data)

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert (
        response.json()["detail"] == f"Plan with ID {non_existent_plan_id} not found."
    )


@pytest.mark.asyncio
async def test_create_subscription_missing_member_id(
    client: AsyncClient, create_test_plan_id: int
):
    """Test POST /subscriptions for 404 Not Found due to non-existent member_id (Foreign Key error)."""
    non_existent_member_id = 888888
    subscription_data = {
        "member_id": non_existent_member_id,
        "plan_id": create_test_plan_id,
        "start_date": datetime.now().strftime("%Y-%m-%d"),
    }

    response = client.post(BASE_URL + "/", json=subscription_data)

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert (
        "The referenced member or plan ID does not exist" in response.json()["detail"]
    )


@pytest.mark.asyncio
async def test_create_subscription_unique_conflict(
    client: AsyncClient, create_test_member_id: int, create_test_plan_id: int
):
    """
    Test POST /subscriptions for 409 Conflict.
    This assumes a unique constraint exists, e.g., on (member_id, plan_id) or preventing overlapping subscriptions.
    """
    member_id = create_test_member_id
    plan_id = create_test_plan_id
    start_date = datetime.now().strftime("%Y-%m-%d")

    subscription_data = {
        "member_id": member_id,
        "plan_id": plan_id,
        "start_date": start_date,
    }

    client.post(BASE_URL + "/", json=subscription_data)

    response = client.post(BASE_URL + "/", json=subscription_data)

    assert response.status_code == status.HTTP_409_CONFLICT
    assert "Subscription conflicts with an existing record" in response.json()["detail"]


@pytest.mark.asyncio
async def test_read_all_subscriptions_empty(client: AsyncClient):
    """Test GET /subscriptions when no subscriptions exist."""
    response = client.get(BASE_URL + "/")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []


@pytest.mark.asyncio
async def test_read_all_subscriptions_with_data(
    client: AsyncClient, create_test_member_id: int, create_test_plan_id: int
):
    """Test GET /subscriptions to list all subscriptions."""
    start_date = datetime.now().strftime("%Y-%m-%d")
    client.post(
        BASE_URL + "/",
        json={
            "member_id": create_test_member_id,
            "plan_id": create_test_plan_id,
            "start_date": start_date,
        },
    )

    response = client.get(BASE_URL + "/")

    assert response.status_code == status.HTTP_200_OK
    subscriptions = response.json()
    assert isinstance(subscriptions, list)
    assert len(subscriptions) >= 1
    assert any(sub["member_id"] == create_test_member_id for sub in subscriptions)

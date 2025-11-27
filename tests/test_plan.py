import json

import pytest
from fastapi import status
from httpx import AsyncClient

BASE_URL = "/api/plans"


@pytest.fixture
async def create_test_plan(client: AsyncClient):
    """Fixture to create and return a valid plan for use in other tests."""
    plan_data = {
        "name": "Annual VIP Plan",
        "price": 500.00,
        "duration": 365,
    }
    response = client.post(BASE_URL + "/", json=plan_data)
    assert response.status_code == status.HTTP_201_CREATED
    return response.json()


@pytest.fixture
async def create_plan_for_conflict(client: AsyncClient):
    """Fixture to create a plan whose unique fields will cause a conflict."""
    plan_data = {"name": "Monthly Standard", "price": 50.00, "duration": 30}
    response = client.post(BASE_URL + "/", json=plan_data)
    assert response.status_code == status.HTTP_201_CREATED
    return plan_data


@pytest.mark.asyncio
async def test_create_plan_success(client: AsyncClient):
    """Test POST /api/plans for successful plan creation."""
    new_plan_data = {"name": "Basic Day Pass", "price": 10.00, "duration": 1}

    response = client.post(BASE_URL + "/", json=new_plan_data)

    assert response.status_code == status.HTTP_201_CREATED
    created_plan = response.json()
    assert created_plan["name"] == "Basic Day Pass"
    assert created_plan["id"] is not None
    assert created_plan["price"] == 10.00
    assert created_plan["duration"] == 1


@pytest.mark.asyncio
async def test_create_plan_conflict(
    client: AsyncClient, create_plan_for_conflict: dict
):
    """Test POST /api/plans for 409 Conflict due to duplicate unique field (e.g., name)."""
    duplicate_plan_data = {
        "name": create_plan_for_conflict["name"],
        "price": 60.00,
        "duration": 30,
    }

    response = client.post(BASE_URL + "/", json=duplicate_plan_data)

    assert response.status_code == status.HTTP_409_CONFLICT
    assert "already exists" in response.json()["detail"]


@pytest.mark.asyncio
async def test_create_plan_bad_request(client: AsyncClient):
    """Test POST /api/plans for 400 Bad Request if required data is missing (assuming duration is NOT NULL)."""
    bad_plan_data = {
        "name": "Invalid Plan",
        "price": 99.00,
    }

    response = client.post(BASE_URL + "/", json=bad_plan_data)

    assert response.status_code in (
        status.HTTP_422_UNPROCESSABLE_ENTITY,
        status.HTTP_400_BAD_REQUEST,
    )


@pytest.mark.asyncio
async def test_read_all_plans(client: AsyncClient, create_test_plan: dict):
    """Test GET /api/plans to list all plans."""
    response = client.get(BASE_URL + "/")

    assert response.status_code == status.HTTP_200_OK
    plans = response.json()
    assert isinstance(plans, list)
    assert len(plans) >= 1
    assert any(plan["id"] == create_test_plan["id"] for plan in plans)

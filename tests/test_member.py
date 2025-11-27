import pytest
from fastapi import status
from httpx import AsyncClient

BASE_URL = "/api/members"


@pytest.fixture
async def create_test_member(client: AsyncClient):
    """Fixture to create and return a valid member for use in other tests."""
    member_data = {
        "name": "Fixture Member",
        "phone": "1234567890",
    }
    response = client.post(BASE_URL + "/", json=member_data)
    assert response.status_code == status.HTTP_201_CREATED
    return response.json()


@pytest.fixture
async def create_member_for_conflict(client: AsyncClient):
    """Fixture to create a member whose unique fields will cause a conflict."""
    member_data = {
        "name": "Conflict Member",
        "phone": "9988776655",
    }
    response = client.post(BASE_URL + "/", json=member_data)
    assert response.status_code == status.HTTP_201_CREATED
    return member_data


@pytest.fixture
async def create_attendance_record(client: AsyncClient, create_test_member: dict):
    """Fixture to simulate a check-in and return the member ID."""
    member_id = create_test_member["id"]
    attendance_url = "/api/attendance/check-in"

    attendance_data = {"member_id": member_id}
    response = client.post(attendance_url, json=attendance_data)

    assert response.status_code == status.HTTP_201_CREATED
    return member_id


@pytest.mark.asyncio
async def test_create_member_success(client: AsyncClient):
    """Test POST /api/members for successful member creation."""
    new_member_data = {
        "name": "New Test Member",
        "phone": "1112223334",
    }

    response = client.post(BASE_URL + "/", json=new_member_data)

    assert response.status_code == status.HTTP_201_CREATED
    created_member = response.json()
    assert created_member["name"] == "New Test Member"
    assert created_member["id"] is not None
    assert created_member["total_check_ins"] == 0


@pytest.mark.asyncio
async def test_create_member_conflict(
    client: AsyncClient, create_member_for_conflict: dict
):
    """Test POST /api/members for 409 Conflict due to duplicate unique field."""
    duplicate_member_data = {
        "name": "Another Name",
        "phone": create_member_for_conflict["phone"],  # Duplicate the phone number!
    }

    response = client.post(BASE_URL + "/", json=duplicate_member_data)

    assert response.status_code == status.HTTP_409_CONFLICT
    assert "already exists" in response.json()["detail"]


@pytest.mark.asyncio
async def test_read_all_members(client: AsyncClient, create_test_member: dict):
    """Test GET /api/members to list members."""
    response = client.get(BASE_URL + "/")

    assert response.status_code == status.HTTP_200_OK
    members = response.json()
    assert isinstance(members, list)
    assert any(member["id"] == create_test_member["id"] for member in members)


@pytest.mark.asyncio
async def test_read_all_members_with_filter(client: AsyncClient):
    """Test GET /api/members with the 'status' filter."""
    response = client.get(BASE_URL + "/", params={"status": "active"})

    assert response.status_code == status.HTTP_200_OK
    members = response.json()
    assert isinstance(members, list)


@pytest.mark.asyncio
async def test_read_member_subscriptions_success(
    client: AsyncClient, create_test_member: dict
):
    """Test GET /api/members/{id}/current-subscription for a valid member (no active subscriptions yet)."""
    member_id = create_test_member["id"]
    response = client.get(f"{BASE_URL}/{member_id}/current-subscription")

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == member_id
    assert data["subscriptions"] == []


@pytest.mark.asyncio
async def test_read_member_subscriptions_not_found(client: AsyncClient):
    """Test GET /api/members/{id}/current-subscription for a non-existent member."""
    response = client.get(f"{BASE_URL}/999999/current-subscription")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"] == "Member not found"


@pytest.mark.asyncio
async def test_read_member_attendance_empty(
    client: AsyncClient, create_test_member: dict
):
    """Test GET /api/members/{id}/attendance for a member with no records."""
    member_id = create_test_member["id"]
    response = client.get(f"{BASE_URL}/{member_id}/attendance")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []


@pytest.mark.asyncio
async def test_read_member_attendance_not_found(client: AsyncClient):
    """Test GET /api/members/{id}/attendance for a non-existent member."""
    response = client.get(f"{BASE_URL}/999999/attendance")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"] == "Member not found"


@pytest.mark.asyncio
async def test_read_member_initial_check_ins(
    client: AsyncClient, create_test_member: dict
):
    """Test GET /api/members/{id}/check-ins right after creation (should be 0)."""
    member_id = create_test_member["id"]

    response = client.get(f"{BASE_URL}/{member_id}/check-ins")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == 0


@pytest.mark.asyncio
async def test_read_member_check_ins_after_attendance(
    client: AsyncClient, create_attendance_record: int
):
    """Test GET /api/members/{id}/check-ins after a check-in (trigger verification)."""
    member_id = create_attendance_record

    response = client.get(f"{BASE_URL}/{member_id}/check-ins")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == 1


@pytest.mark.asyncio
async def test_read_member_check_ins_not_found(client: AsyncClient):
    """Test GET /api/members/{id}/check-ins for a non-existent member."""
    response = client.get(f"{BASE_URL}/999999/check-ins")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"] == "Member not found"

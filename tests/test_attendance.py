import pytest
from fastapi import status
from fastapi.testclient import TestClient

BASE_URL = "/api/attendance"
MEMBERS_URL = "/api/members"


# Note: client type hint should be TestClient for consistency, though it doesn't break the logic.
@pytest.fixture
def create_member_for_attendance(client: TestClient):
    """Fixture to create and return a member ID required for attendance tests."""
    member_data = {
        "name": "Attendance Test User",
        "phone": "9998887776",
        "email": "attendance.test@example.com",
    }
    # TestClient calls are synchronous
    response = client.post(MEMBERS_URL + "/", json=member_data)
    assert response.status_code == status.HTTP_201_CREATED
    return response.json()["id"]


@pytest.mark.asyncio
async def test_create_check_in_success_and_verify_trigger(
    client: TestClient, create_member_for_attendance: int
):
    """
    Test POST /check-in success and verify the database trigger correctly
    increments the member's total_check_ins count from 0 to 1.
    """
    member_id = create_member_for_attendance
    check_in_data = {"member_id": member_id}

    # TestClient calls are synchronous, remove unnecessary awaits
    initial_count_response = client.get(f"{MEMBERS_URL}/{member_id}/check-ins")
    assert initial_count_response.status_code == status.HTTP_200_OK
    assert initial_count_response.json() == 0

    response = client.post(BASE_URL + "/check-in", json=check_in_data)

    assert response.status_code == status.HTTP_201_CREATED
    created_record = response.json()
    assert created_record["member_id"] == member_id
    assert created_record["check"] == "in"

    final_count_response = client.get(f"{MEMBERS_URL}/{member_id}/check-ins")
    assert final_count_response.status_code == status.HTTP_200_OK
    assert final_count_response.json() == 1


@pytest.mark.asyncio
async def test_create_check_in_member_not_found(client: TestClient):
    """
    Test POST /check-in for a non-existent member ID.
    Expects 404 NOT FOUND based on the router's IntegrityError handling.
    """
    non_existent_id = 999999
    check_in_data = {"member_id": non_existent_id}

    response = client.post(BASE_URL + "/check-in", json=check_in_data)

    # REVERTED FIX: Expect 404 and check the specific detail message from the API.
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"] == f"Member with ID {non_existent_id} not found."


@pytest.mark.asyncio
async def test_create_check_out_success_and_verify_trigger(
    client: TestClient, create_member_for_attendance: int
):
    """
    Test POST /check-out success and verify the database trigger does NOT
    increment the member's total_check_ins count (assuming trigger is only on IN).
    """
    member_id = create_member_for_attendance
    check_out_data = {"member_id": member_id}

    initial_count_response = client.get(f"{MEMBERS_URL}/{member_id}/check-ins")
    assert initial_count_response.json() == 0

    response = client.post(BASE_URL + "/check-out", json=check_out_data)

    assert response.status_code == status.HTTP_201_CREATED
    created_record = response.json()
    assert created_record["member_id"] == member_id
    assert created_record["check"] == "out"
    final_count_response = client.get(f"{MEMBERS_URL}/{member_id}/check-ins")
    assert final_count_response.status_code == status.HTTP_200_OK
    assert final_count_response.json() == 0


@pytest.mark.asyncio
async def test_create_check_out_member_not_found(client: TestClient):
    """
    Test POST /check-out for a non-existent member ID.
    Expects 404 NOT FOUND based on the router's IntegrityError handling.
    """
    non_existent_id = 888888
    check_out_data = {"member_id": non_existent_id}

    response = client.post(BASE_URL + "/check-out", json=check_out_data)

    # REVERTED FIX: Expect 404 and check the specific detail message from the API.
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"] == f"Member with ID {non_existent_id} not found."

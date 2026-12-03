from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


ACTIVITY_NAME = "Basketball Club"
SIGNUP_URL = "/activities/Basketball%20Club/signup"


@pytest.fixture
def client():
    original_activities = deepcopy(activities)

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        activities.clear()
        activities.update(original_activities)


def test_get_activities_includes_participants(client):
    # Arrange
    activity_name = ACTIVITY_NAME

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json()[activity_name]["participants"] == []


def test_signup_adds_participant(client):
    # Arrange
    email = "student@mergington.edu"

    # Act
    response = client.post(SIGNUP_URL, params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Signed up {email} for {ACTIVITY_NAME}"
    }
    activities_response = client.get("/activities")
    assert activities_response.json()[ACTIVITY_NAME]["participants"] == [email]


def test_signup_for_unknown_activity_returns_not_found(client):
    # Arrange
    email = "student@mergington.edu"

    # Act
    response = client.post(
        "/activities/Unknown%20Club/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_duplicate_signup_returns_bad_request(client):
    # Arrange
    email = "student@mergington.edu"
    client.post(SIGNUP_URL, params={"email": email})

    # Act
    response = client.post(SIGNUP_URL, params={"email": email})

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student is already signed up"
    assert activities[ACTIVITY_NAME]["participants"] == [email]


def test_unregister_removes_participant(client):
    # Arrange
    email = "student@mergington.edu"
    client.post(SIGNUP_URL, params={"email": email})

    # Act
    response = client.delete(SIGNUP_URL, params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {email} from {ACTIVITY_NAME}"
    }
    activities_response = client.get("/activities")
    assert activities_response.json()[ACTIVITY_NAME]["participants"] == []


def test_unregister_removes_duplicate_entries(client):
    # Arrange
    email = "student@mergington.edu"
    activities[ACTIVITY_NAME]["participants"].extend([email, email])

    # Act
    response = client.delete(SIGNUP_URL, params={"email": email})

    # Assert
    assert response.status_code == 200
    assert email not in activities[ACTIVITY_NAME]["participants"]


def test_unregister_unknown_activity_returns_not_found(client):
    # Arrange
    email = "student@mergington.edu"

    # Act
    response = client.delete(
        "/activities/Unknown%20Club/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_unregistered_participant_returns_not_found(client):
    # Arrange
    email = "student@mergington.edu"

    # Act
    response = client.delete(SIGNUP_URL, params={"email": email})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"

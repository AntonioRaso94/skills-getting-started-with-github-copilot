import pytest
import copy
from fastapi.testclient import TestClient
from app import app, activities

# Copia profunda de las actividades originales para resetear en cada test
original_activities = copy.deepcopy(activities)

@pytest.fixture
def client():
    # Resetea las actividades a su estado original antes de cada test
    global activities
    activities.clear()
    activities.update(original_activities)
    with TestClient(app, follow_redirects=False) as c:
        yield c

def test_root_redirect(client):
    # Arrange
    # (fixture provides client)

    # Act
    response = client.get("/")

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"

def test_get_activities(client):
    # Arrange
    # (fixture provides client and resets data)

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == activities

def test_signup_success(client):
    # Arrange
    # (fixture provides client and resets data)

    # Act
    response = client.post("/activities/Chess Club/signup", params={"email": "newstudent@mergington.edu"})

    # Assert
    assert response.status_code == 200
    assert "Signed up newstudent@mergington.edu for Chess Club" == response.json()["message"]
    assert "newstudent@mergington.edu" in activities["Chess Club"]["participants"]

def test_signup_activity_not_found(client):
    # Arrange
    # (fixture provides client)

    # Act
    response = client.post("/activities/Nonexistent Activity/signup", params={"email": "test@mergington.edu"})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"

def test_signup_already_signed_up(client):
    # Arrange
    client.post("/activities/Chess Club/signup", params={"email": "existing@mergington.edu"})  # Pre-signup

    # Act
    response = client.post("/activities/Chess Club/signup", params={"email": "existing@mergington.edu"})

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up"

def test_unregister_success(client):
    # Arrange
    client.post("/activities/Chess Club/signup", params={"email": "unregstudent@mergington.edu"})  # Pre-signup

    # Act
    response = client.delete("/activities/Chess Club/unregister", params={"email": "unregstudent@mergington.edu"})

    # Assert
    assert response.status_code == 200
    assert "Unregistered unregstudent@mergington.edu from Chess Club" == response.json()["message"]
    assert "unregstudent@mergington.edu" not in activities["Chess Club"]["participants"]

def test_unregister_activity_not_found(client):
    # Arrange
    # (fixture provides client)

    # Act
    response = client.delete("/activities/Nonexistent Activity/unregister", params={"email": "test@mergington.edu"})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"

def test_unregister_not_signed_up(client):
    # Arrange
    # (fixture provides client)

    # Act
    response = client.delete("/activities/Chess Club/unregister", params={"email": "notsigned@mergington.edu"})

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student not signed up"
"""Pytest configuration and fixtures for Mergington High School API tests."""

import pytest
from copy import deepcopy
from fastapi.testclient import TestClient
from src.app import app, activities


@pytest.fixture
def client():
    """Provide a TestClient for the FastAPI application."""
    return TestClient(app)


@pytest.fixture(autouse=True)
def reset_activities_state():
    """Reset activities to initial state before each test.
    
    This fixture automatically runs before every test to ensure
    a clean state. It's crucial because the activities dict is
    module-level and persists across requests.
    """
    # Save the initial state
    original_activities = {
        "Chess Club": {
            "description": "Learn strategies and compete in chess tournaments",
            "schedule": "Fridays, 3:30 PM - 5:00 PM",
            "max_participants": 12,
            "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
        },
        "Programming Class": {
            "description": "Learn programming fundamentals and build software projects",
            "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
            "max_participants": 20,
            "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
        },
        "Gym Class": {
            "description": "Physical education and sports activities",
            "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
            "max_participants": 30,
            "participants": ["john@mergington.edu", "olivia@mergington.edu"]
        },
        "Basketball Team": {
            "description": "Team practices and competitive games for basketball enthusiasts",
            "schedule": "Tuesdays and Thursdays, 4:00 PM - 5:30 PM",
            "max_participants": 15,
            "participants": ["kelly@mergington.edu", "david@mergington.edu"]
        },
        "Soccer Club": {
            "description": "Outdoor soccer training and weekend matches",
            "schedule": "Mondays and Wednesdays, 3:30 PM - 5:00 PM",
            "max_participants": 18,
            "participants": ["maya@mergington.edu", "liam@mergington.edu"]
        },
        "Art Workshop": {
            "description": "Create paintings, drawings, and mixed media art projects",
            "schedule": "Wednesdays, 4:00 PM - 5:30 PM",
            "max_participants": 14,
            "participants": ["nina@mergington.edu", "jack@mergington.edu"]
        },
        "Drama Club": {
            "description": "Rehearse plays, develop acting skills, and perform on stage",
            "schedule": "Thursdays, 4:00 PM - 6:00 PM",
            "max_participants": 20,
            "participants": ["lily@mergington.edu", "caleb@mergington.edu"]
        },
        "Science Olympiad": {
            "description": "Prepare for science competitions across multiple disciplines",
            "schedule": "Fridays, 4:00 PM - 5:30 PM",
            "max_participants": 16,
            "participants": ["sarah@mergington.edu", "ethan@mergington.edu"]
        },
        "Debate Team": {
            "description": "Build public speaking and argumentation skills in debate",
            "schedule": "Tuesdays, 5:00 PM - 6:30 PM",
            "max_participants": 16,
            "participants": ["anna@mergington.edu", "ryan@mergington.edu"]
        }
    }
    
    # Reset the activities dict
    activities.clear()
    activities.update(deepcopy(original_activities))
    
    yield
    
    # Clean up after test
    activities.clear()
    activities.update(deepcopy(original_activities))


@pytest.fixture
def valid_email():
    """Provide a valid email for testing."""
    return "test.student@mergington.edu"


@pytest.fixture
def activity_name():
    """Provide a valid activity name for testing."""
    return "Chess Club"


@pytest.fixture
def another_activity():
    """Provide another activity name for testing."""
    return "Programming Class"

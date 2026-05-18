"""Comprehensive tests for Mergington High School Activities API."""

import pytest


class TestRootRedirect:
    """Test the root endpoint redirect."""
    
    def test_root_redirects_to_index(self, client):
        """Test that GET / redirects to /static/index.html."""
        response = client.get("/", follow_redirects=False)
        assert response.status_code == 307
        assert "/static/index.html" in response.headers["location"]


class TestGetActivities:
    """Test the GET /activities endpoint."""
    
    def test_get_all_activities(self, client):
        """Test successfully retrieving all activities."""
        response = client.get("/activities")
        assert response.status_code == 200
        activities = response.json()
        
        # Should have 9 activities
        assert len(activities) == 9
    
    def test_activities_have_required_fields(self, client):
        """Test that each activity has all required fields."""
        response = client.get("/activities")
        activities = response.json()
        
        required_fields = {"description", "schedule", "max_participants", "participants"}
        
        for activity_name, activity_data in activities.items():
            assert isinstance(activity_name, str)
            assert required_fields.issubset(activity_data.keys())
    
    def test_activities_participants_is_list(self, client):
        """Test that participants field is a list of strings."""
        response = client.get("/activities")
        activities = response.json()
        
        for activity_name, activity_data in activities.items():
            participants = activity_data["participants"]
            assert isinstance(participants, list)
            for participant in participants:
                assert isinstance(participant, str)
    
    def test_activities_have_correct_initial_participants(self, client):
        """Test that each activity has exactly 2 initial participants."""
        response = client.get("/activities")
        activities = response.json()
        
        for activity_name, activity_data in activities.items():
            assert len(activity_data["participants"]) == 2
    
    def test_max_participants_is_positive(self, client):
        """Test that max_participants is a positive integer."""
        response = client.get("/activities")
        activities = response.json()
        
        for activity_name, activity_data in activities.items():
            max_participants = activity_data["max_participants"]
            assert isinstance(max_participants, int)
            assert max_participants > 0


class TestSignupForActivity:
    """Test the POST /activities/{activity_name}/signup endpoint."""
    
    def test_signup_successful(self, client, valid_email, activity_name):
        """Test successfully signing up for an activity."""
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": valid_email}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert valid_email in data["message"]
        assert activity_name in data["message"]
    
    def test_participant_added_to_activity(self, client, valid_email, activity_name):
        """Test that participant is added to the activity's participant list."""
        # Signup
        client.post(
            f"/activities/{activity_name}/signup",
            params={"email": valid_email}
        )
        
        # Verify by fetching activities
        response = client.get("/activities")
        activities = response.json()
        participants = activities[activity_name]["participants"]
        
        assert valid_email in participants
        assert len(participants) == 3  # 2 initial + 1 new
    
    def test_signup_activity_not_found(self, client, valid_email):
        """Test signup fails when activity doesn't exist."""
        response = client.post(
            "/activities/Nonexistent Activity/signup",
            params={"email": valid_email}
        )
        
        assert response.status_code == 404
        data = response.json()
        assert "Activity not found" in data["detail"]
    
    def test_signup_duplicate_email_rejected(self, client, activity_name):
        """Test that signing up with an already-registered email is rejected."""
        # Use an existing participant
        existing_email = "michael@mergington.edu"
        
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": existing_email}
        )
        
        assert response.status_code == 400
        data = response.json()
        assert "already signed up" in data["detail"]
    
    def test_signup_email_normalization_case_insensitive(self, client, activity_name):
        """Test that email signup is case-insensitive."""
        # First signup with lowercase
        email_lower = "newstudent@mergington.edu"
        response1 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email_lower}
        )
        assert response1.status_code == 200
        
        # Try to signup with uppercase of same email
        email_upper = "NEWSTUDENT@MERGINGTON.EDU"
        response2 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email_upper}
        )
        assert response2.status_code == 400
        assert "already signed up" in response2.json()["detail"]
    
    def test_signup_email_whitespace_trimmed(self, client, activity_name):
        """Test that email whitespace is trimmed."""
        email_with_spaces = "  spaced.student@mergington.edu  "
        
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email_with_spaces}
        )
        
        assert response.status_code == 200
        
        # Verify the trimmed email is stored
        activities_response = client.get("/activities")
        activities = activities_response.json()
        participants = activities[activity_name]["participants"]
        
        # Should be stored without spaces
        assert "spaced.student@mergington.edu" in participants
        assert email_with_spaces not in participants
    
    def test_signup_activity_full(self, client):
        """Test signup fails when activity is at max capacity."""
        # Use Chess Club which has max_participants: 12
        # It starts with 2 participants
        # We need to fill it up to 12
        for i in range(10):
            email = f"student{i}@mergington.edu"
            client.post(
                "/activities/Chess Club/signup",
                params={"email": email}
            )
        
        # Activity should now be full (12/12)
        # Try to signup one more
        response = client.post(
            "/activities/Chess Club/signup",
            params={"email": "overflow@mergington.edu"}
        )
        
        assert response.status_code == 400
        assert "full" in response.json()["detail"]


class TestRemoveFromActivity:
    """Test the DELETE /activities/{activity_name}/signup endpoint."""
    
    def test_remove_participant_successful(self, client, activity_name):
        """Test successfully removing a participant from an activity."""
        existing_email = "michael@mergington.edu"
        
        response = client.delete(
            f"/activities/{activity_name}/signup",
            params={"email": existing_email}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "Removed" in data["message"]
        assert existing_email in data["message"]
    
    def test_participant_removed_from_list(self, client, activity_name):
        """Test that participant is actually removed from the activity's list."""
        existing_email = "michael@mergington.edu"
        initial_response = client.get("/activities")
        initial_activities = initial_response.json()
        initial_count = len(initial_activities[activity_name]["participants"])
        
        # Remove participant
        client.delete(
            f"/activities/{activity_name}/signup",
            params={"email": existing_email}
        )
        
        # Verify removal
        after_response = client.get("/activities")
        after_activities = after_response.json()
        
        assert existing_email not in after_activities[activity_name]["participants"]
        assert len(after_activities[activity_name]["participants"]) == initial_count - 1
    
    def test_remove_activity_not_found(self, client):
        """Test removal fails when activity doesn't exist."""
        response = client.delete(
            "/activities/Nonexistent Activity/signup",
            params={"email": "test@mergington.edu"}
        )
        
        assert response.status_code == 404
        assert "Activity not found" in response.json()["detail"]
    
    def test_remove_participant_not_found(self, client, activity_name):
        """Test removal fails when participant not in activity."""
        response = client.delete(
            f"/activities/{activity_name}/signup",
            params={"email": "notregistered@mergington.edu"}
        )
        
        assert response.status_code == 404
        assert "Participant not found" in response.json()["detail"]
    
    def test_remove_case_insensitive_matching(self, client, activity_name):
        """Test that removal uses case-insensitive email matching."""
        existing_email = "michael@mergington.edu"
        
        # Try to remove with different case
        response = client.delete(
            f"/activities/{activity_name}/signup",
            params={"email": "MICHAEL@MERGINGTON.EDU"}
        )
        
        assert response.status_code == 200
        
        # Verify it was actually removed
        activities_response = client.get("/activities")
        participants = activities_response.json()[activity_name]["participants"]
        assert existing_email not in participants


class TestIntegration:
    """Integration tests for complete workflows."""
    
    def test_signup_then_remove_workflow(self, client, valid_email, activity_name):
        """Test complete workflow: signup and then remove."""
        # Signup
        response1 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": valid_email}
        )
        assert response1.status_code == 200
        
        # Verify added
        get_response = client.get("/activities")
        assert valid_email in get_response.json()[activity_name]["participants"]
        
        # Remove
        response2 = client.delete(
            f"/activities/{activity_name}/signup",
            params={"email": valid_email}
        )
        assert response2.status_code == 200
        
        # Verify removed
        final_response = client.get("/activities")
        assert valid_email not in final_response.json()[activity_name]["participants"]
    
    def test_multiple_activities_independence(self, client, valid_email, activity_name, another_activity):
        """Test that signups to different activities are independent."""
        # Signup to first activity
        client.post(
            f"/activities/{activity_name}/signup",
            params={"email": valid_email}
        )
        
        # Signup to second activity
        client.post(
            f"/activities/{another_activity}/signup",
            params={"email": valid_email}
        )
        
        # Verify both signups exist
        response = client.get("/activities")
        activities = response.json()
        
        assert valid_email in activities[activity_name]["participants"]
        assert valid_email in activities[another_activity]["participants"]
        
        # Remove from first activity
        client.delete(
            f"/activities/{activity_name}/signup",
            params={"email": valid_email}
        )
        
        # Verify only removed from first activity
        final_response = client.get("/activities")
        final_activities = final_response.json()
        
        assert valid_email not in final_activities[activity_name]["participants"]
        assert valid_email in final_activities[another_activity]["participants"]
    
    def test_capacity_enforcement_across_signups(self, client):
        """Test that capacity limit is enforced across multiple signup attempts."""
        activity = "Debate Team"  # max_participants: 16
        
        # It starts with 2 participants, so we can add 14 more
        emails = [f"student{i}@mergington.edu" for i in range(14)]
        
        for email in emails:
            response = client.post(
                f"/activities/{activity}/signup",
                params={"email": email}
            )
            assert response.status_code == 200
        
        # Should be full now (16/16)
        # Verify the next signup fails
        response = client.post(
            f"/activities/{activity}/signup",
            params={"email": "overflow@mergington.edu"}
        )
        assert response.status_code == 400
        assert "full" in response.json()["detail"]

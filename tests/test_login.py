from fastapi.testclient import TestClient
from main import app
from fastapi import HTTPException,status


client = TestClient(app)

def test_login():
    response = client.post(
        "/login",
        data={
            "username": "admin@example.com",
            "password": "Admin123"
        }
    )

    print(response.status_code)
    print(response.json())

    assert response.status_code == 200

def test_register():
    response  = client.post(
        "/register",
        json={
             "username": "somthing",
             "email" : "something@example.com",
             "password" : "password123"
        }
    )
    print(response.status_code)
    print(response.json())
    assert response.status_code == 200
    
def test_invalid_login():
    response = client.post(
        "/login",
        data={
            "username": "invalid@example.com",
            "password": "wrongpassword"
        }
    )
    print(response.status_code)
    print(response.json())
    assert response.status_code == 401  

def test_duplicate_registration():
    response = client.post(
        "/register",
        json={
            "username": "duplicateuser",
            "email": "duplicateuser@example.com",
            "password": "password123"
        }
    )
    print(response.status_code)
    print(response.json())
    assert response.status_code == 400

def test_profile_access():
    # First, log in to get the access token
    login_response = client.post(
        "/login",
        data={
            "username": "admin@example.com",
            "password": "Admin123"
        }
    )
    print(login_response.status_code)
    print(login_response.json())
    assert login_response.status_code == 200

    # Use the access token to access the profile
    access_token = login_response.json().get("access_token")
    profile_response = client.get(
        "/profile",
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )
    print(profile_response.status_code)
    print(profile_response.json())
    assert profile_response.status_code == 200  

def test_profile_access_without_token():
    profile_response = client.get("/profile")
    print(profile_response.status_code)
    print(profile_response.json())
    assert profile_response.status_code == 401  

def test_profile_access_with_invalid_token():
    profile_response = client.get(
        "/profile",
        headers={
            "Authorization": "Bearer invalidtoken"
        }    
    )
    print(profile_response.status_code)
    print(profile_response.json())         

def test_profile_access_with_invalid_token():
    profile_response = client.get(  
        "/profile",
        headers={
            "Authorization": "Bearer invalidtoken"
        }       
    )
    print(profile_response.status_code)
    print(profile_response.json())
    assert profile_response.status_code == 401  

def test_refresh_token():       
    # First, log in to get the refresh token
    login_response = client.post(
        "/login",
        data={
            "username": "admin@example.com",
            "password": "Admin123"
        }
    )
    print(login_response.status_code)
    print(login_response.json())
    assert login_response.status_code == 200

    # Use the refresh token to get a new access token
    refresh_token = login_response.json().get("refresh_token")
    refresh_response = client.post(
        "/refresh",
        json={
            "refresh_token": refresh_token
        }
    )
    print(refresh_response.status_code)
    print(refresh_response.json())
    assert refresh_response.status_code == 200  
def test_refresh_token_with_invalid_token():        
    refresh_response = client.post(
        "/refresh",
        json={
            "refresh_token": "invalidtoken"
        }       
    )
    print(refresh_response.status_code)
    print(refresh_response.json())
    assert refresh_response.status_code == 401  

def test_refresh_token_with_expired_token():
    # This test assumes you have a way to generate an expired token for testing purposes.
    expired_token = "your_expired_refresh_token_here"

    refresh_response = client.post(
        "/refresh",
        json={
            "refresh_token": expired_token
        }       
    )
    print(refresh_response.status_code)
    print(refresh_response.json())
    assert refresh_response.status_code == 401  

def test_register_with_existing_email():
    response = client.post(
        "/register",
        json={
            "username": "newuser",
            "email": "admin@example.com"
        }
    )
    print(response.status_code)
    print(response.json())
    assert response.status_code == 400

def test_register_with_invalid_email():
    response = client.post(
        "/register",
        json={
            "username": "newuser",
            "email": "invalid-email",
            "password": "password123"
        }
    )
    print(response.status_code)
    print(response.json())
    assert response.status_code == 422  

def test_register_with_short_password():
    response = client.post(
        "/register",
        json={
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "short"
        }
    )
    print(response.status_code)
    print(response.json())
    assert response.status_code == 422  

def test_register_with_missing_fields():
    response = client.post(
        "/register",
        json={
            "username": "newuser"
        }
    )
    print(response.status_code)
    print(response.json())
    assert response.status_code == 422

def test_login_with_missing_fields():
    response = client.post(
        "/login",
        data={
            "username": "admin@example.com"
        }
    )
    print(response.status_code)
    print(response.json())
    assert response.status_code == 422

def test_login_with_invalid_email_format():
    response = client.post(
        "/login",
        data={
            "username": "invalid-email-format",
            "password": "Admin123"
        }
    )
    print(response.status_code)
    print(response.json())
    assert response.status_code == 422

def test_register_with_invalid_username():
    response = client.post(
        "/register",
        json={
            "username": "",
            "email": "newuser@example.com",
            "password": "password123"
        }
    )
    print(response.status_code)
    print(response.json())
    assert response.status_code == 422

def test_register_with_invalid_password():
    response = client.post(
        "/register",
        json={
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "invalid"
        }
    )
    print(response.status_code)
    print(response.json())
    assert response.status_code == 422

def test_register_with_invalid_username_and_password():
    response = client.post(
        "/register",
        json={
            "username": "",
            "email": "newuser@example.com",
            "password": "invalid"
        }
    )
    print(response.status_code)
    print(response.json())
    assert response.status_code == 422

def test_register_with_invalid_email_and_password():
    response = client.post(
        "/register",
        json={
            "username": "newuser",
            "email": "invalid-email-format",
            "password": "invalid"
        }
    )
    print(response.status_code)
    print(response.json())
    assert response.status_code == 422  


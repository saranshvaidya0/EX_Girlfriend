import os
import requests
from dotenv import load_dotenv

def get_api_key():
    load_dotenv()
    return os.getenv("FIREBASE_WEB_API_KEY")

def sign_up_with_email_and_password(email, password):
    api_key = get_api_key()
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={api_key}"
    payload = {
        "email": email,
        "password": password,
        "returnSecureToken": True
    }
    try:
        response = requests.post(url, json=payload)
        data = response.json()
        if "error" in data:
            return False, data["error"]["message"]
        return True, data
    except Exception as e:
        return False, str(e)

def sign_in_with_email_and_password(email, password):
    api_key = get_api_key()
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={api_key}"
    payload = {
        "email": email,
        "password": password,
        "returnSecureToken": True
    }
    try:
        response = requests.post(url, json=payload)
        data = response.json()
        if "error" in data:
            return False, data["error"]["message"]
        return True, data
    except Exception as e:
        return False, str(e)

from middleware.auth import get_current_user
from db.models.user import User
from db.db import get_db
from fastapi import APIRouter, Depends, Response, Cookie, HTTPException
from env import Secrets
from models.auth import ConfirmSignup, Login, SignUp
import boto3
from helper.auth import get_secret_hash
from sqlalchemy.orm import Session

router = APIRouter()
cognito_client = boto3.client('cognito-idp', region_name='us-east-1')
secrets = Secrets()


@router.post("/signup")
async def signup(data: SignUp, db: Session = Depends(get_db)):
    secret_hash = get_secret_hash(
        data.email, secrets.COGNITO_CLIENT_ID, secrets.COGNITO_CLIENT_SECRET)
    try:
        # 1. Register with Cognito
        res = cognito_client.sign_up(
            ClientId=secrets.COGNITO_CLIENT_ID,
            Username=data.email,
            Password=data.password,
            SecretHash=secret_hash,
            UserAttributes=[{"Name": "email", "Value": data.email}]
        )
        sub = res.get("UserSub")

        # 2. Sync to local Database
        try:
            new_user = User(name=data.name, email=data.email, cognito_sub=sub)
            db.add(new_user)
            db.commit()
            return {"message": "Signup Successful! Please verify your email"}
        except Exception as db_err:
            db.rollback()
            raise HTTPException(500, f"Database error: {str(db_err)}")

    except cognito_client.exceptions.UsernameExistsException:
        raise HTTPException(400, "A user with this email already exists.")
    except Exception as e:
        raise HTTPException(400, f"Signup failed: {str(e)}")


@router.post("/login")
async def login(data: Login, response: Response):
    secret_hash = get_secret_hash(
        data.email, secrets.COGNITO_CLIENT_ID, secrets.COGNITO_CLIENT_SECRET)
    try:
        res = cognito_client.initiate_auth(
            ClientId=secrets.COGNITO_CLIENT_ID,
            AuthParameters={
                "USERNAME": data.email,
                "PASSWORD": data.password,
                "SECRET_HASH": secret_hash
            },
            AuthFlow="USER_PASSWORD_AUTH"
        )
        result = res.get("AuthenticationResult")

        access_token = result.get("AccessToken")
        refresh_token = result.get("RefreshToken")

        # Set cookies and include email for the refresh route
        response.set_cookie(key="access_token", value=access_token,
                            httponly=True, secure=True, samesite="Lax")
        response.set_cookie(key="refresh_token", value=refresh_token,
                            httponly=True, secure=True, samesite="Lax")
        response.set_cookie(key="user_email", value=data.email,
                            httponly=True, secure=True, samesite="Lax")

        return {"message": "Login Successful!"}
    except cognito_client.exceptions.NotAuthorizedException:
        raise HTTPException(401, "Incorrect email or password")
    except Exception as e:
        raise HTTPException(400, f"Login failed: {str(e)}")


@router.post("/confirm-signup")
async def confirm_signup(data: ConfirmSignup):
    secret_hash = get_secret_hash(
        data.email, secrets.COGNITO_CLIENT_ID, secrets.COGNITO_CLIENT_SECRET)
    try:
        cognito_client.confirm_sign_up(
            ClientId=secrets.COGNITO_CLIENT_ID,
            ConfirmationCode=data.otp,
            Username=data.email,
            SecretHash=secret_hash
        )
        return {"message": "Account confirmed! You can now login."}
    except Exception as e:
        raise HTTPException(400, f"Confirmation failed: {str(e)}")


@router.post("/refresh")
async def refresh_token(refresh_token: str = Cookie(None),
                        user_email: str = Cookie(None),
                        response: Response = None):
    if not refresh_token or not user_email:
        raise HTTPException(401, "Missing tokens")

    # Cognito SECRET_HASH requires the USERNAME (email), not the SUB
    secret_hash = get_secret_hash(
        user_email, secrets.COGNITO_CLIENT_ID, secrets.COGNITO_CLIENT_SECRET)

    try:
        res = cognito_client.initiate_auth(
            ClientId=secrets.COGNITO_CLIENT_ID,
            AuthParameters={
                "REFRESH_TOKEN": refresh_token,
                "SECRET_HASH": secret_hash
            },
            AuthFlow="REFRESH_TOKEN_AUTH"
        )
        result = res.get("AuthenticationResult")
        new_access_token = result.get("AccessToken")

        response.set_cookie(key="access_token", value=new_access_token,
                            httponly=True, secure=True, samesite="Lax")
        return {"message": "Token refreshed"}
    except Exception as e:
        raise HTTPException(401, f"Session expired: {str(e)}")


@router.get("/me")
def protected_route(user=Depends(get_current_user)):
    return {"message": "You are authenticated!", "user": user}

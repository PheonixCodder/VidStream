from fastapi import HTTPException, Cookie
import boto3

cognito_client = boto3.client('cognito-idp', region_name='us-east-1')


def _get_user_from_cognito(access_token):
    try:
        res = cognito_client.get_user(AccessToken=access_token)
        return {
            attr['Name']: attr['Value'] for attr in res.get("UserAttributes",
                                                            [])
        }
    except Exception as e:
        raise HTTPException(401, f"Invalid token: {str(e)}")


def get_current_user(access_token: str = Cookie(None)):
    if not access_token:
        raise HTTPException(401, "Access token missing")
    user_info = _get_user_from_cognito(access_token)
    return user_info

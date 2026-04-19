from pydantic_settings import BaseSettings
from dotenv import load_env

load_env()


class Secrets(BaseSettings):
    AWS_REGION: str = "us-east-1"
    AWS_ACCESS_KEY: str = ""
    AWS_SECRET_KEY: str = ""
    S3_BUCKET: str = ""
    S3_KEY: str = ""
    S3_PROCESSED_VIDEOS_BUCKET: str = ""
    BACKEND_URL: str = ""
    AWS_RAW_VIDEOS_BUCKET: str = ""
    AWS_VIDEO_THUMBNAIL_BUCKET: str = ""

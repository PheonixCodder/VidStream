from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Secrets(BaseSettings):
    COGNITO_CLIENT_ID: str = ""
    COGNITO_CLIENT_SECRET: str = ""
    REGION_NAME: str = "us-east-1"
    POSTGRES_DB_URL: str = "postgresql://postgres:password@db:5432/vidstream_db"
    AWS_RAW_VIDEOS_BUCKET: str = ""
    AWS_VIDEO_THUMBNAIL_BUCKET: str = ""
    AWS_SQS_VIDEO_PROCESSING: str = ""
    BACKEND_URL: str = ""
    AWS_ACCESS_KEY: str = ""
    AWS_SECRET_KEY: str = ""
    S3_PROCESSED_VIDEOS_BUCKET: str = ""

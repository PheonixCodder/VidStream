from pydantic_settings import BaseSettings
from dotenv import load_env

load_env()


class Secrets(BaseSettings):
    AWS_REGION: str = "us-east-1"
    AWS_SQS_VIDEO_PROCESSING: str = ""
    AWS_ECS_CLUSTER: str = ""
    AWS_ECS_TASK_DEFINITION: str = ""
    AWS_ECS_SUBNETS: str = ""
    AWS_ECS_SECURITY_GROUPS: str = ""
    BACKEND_URL: str = ""

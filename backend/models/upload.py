from pydantic import BaseModel


class UploadMetadata(BaseModel):
    video_id: str
    video_s3_key: str
    title: str
    description: str
    visibility: str

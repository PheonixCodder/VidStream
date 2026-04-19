from db.models.video import Video
from models.upload import UploadMetadata
from db.db import get_db
from middleware.auth import get_current_user
from fastapi import APIRouter, Depends, HTTPException
import boto3
import uuid
from env import Secrets
from sqlalchemy.orm import Session

router = APIRouter()

secrets = Secrets()

s3_client = boto3.client("s3", region_name=secrets.REGION_NAME)


@router.get("/url")
def get_presigned_url(user=Depends(get_current_user)):
    try:
        video_id = f"videos/{user['sub']}/{uuid.uuid4()}"
        res = s3_client.generate_presigned_url(
            "put_object",
            Params={
                "Bucket": secrets.AWS_RAW_VIDEOS_BUCKET,
                "Key": video_id,
                "ContentType": "video/mp4",
            },
        )
        return {"url": res, "video_id": video_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/url/thumbnail")
def get_presigned_url_thumbnail(user=Depends(get_current_user)):
    try:
        thumb_id = f"videos/{user['sub']}/{uuid.uuid4()}"
        res = s3_client.generate_presigned_url(
            "put_object",
            Params={
                "Bucket": secrets.AWS_VIDEO_THUMBNAIL_BUCKET,
                "Key": thumb_id,
                "ContentType": "image/*",
            },
        )
        return {"url": res, "thumbnail_id": thumb_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/metadata")
def save_video_metadata(metadata: UploadMetadata,
                        user=Depends(get_current_user),
                        db: Session = Depends(get_db)):
    try:
        video = Video(
            id=metadata.video_id,
            title=metadata.title,
            description=metadata.description,
            user_id=user["sub"],
            video_s3_key=metadata.video_s3_key,
            visibility=metadata.visibility,
        )
        db.add(video)
        db.commit()
        db.refresh(video)
        return video
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

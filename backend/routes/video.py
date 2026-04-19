from db.models.video import ProcessingStatus, Video, VisibilityStatus
from fastapi import APIRouter, HTTPException, Depends
from db.db import get_db
from middleware.auth import get_current_user
from sqlalchemy.orm import Session
from sqlalchemy import or_
from db.redis import client
import json

router = APIRouter()


@router.get("/")
def get_videos(db: Session = Depends(get_db), user=Depends(get_current_user)):
    try:
        videos = db.query(Video).filter(
            Video.user_id == user["sub"],
            or_(Video.visibility == VisibilityStatus.PUBLIC,
                Video.visibility == VisibilityStatus.UNLISTED),
            Video.is_processing == ProcessingStatus.COMPLETED,
        ).all()
        return videos
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/")
def get_video(video_id: str,
              db: Session = Depends(get_db),
              user=Depends(get_current_user)
              ):
    try:
        cache_key = f"video:{video_id}"
        cached_video = client.get(cache_key)
        if cached_video:
            return json.loads(cached_video)
        video = db.query(Video).filter(
            or_(Video.user_id == user["sub"],
                Video.visibility == VisibilityStatus.PUBLIC),
            Video.id == video_id,
            Video.is_processing == ProcessingStatus.COMPLETED,
        ).first()
        if not video:
            raise HTTPException(status_code=404, detail="Video not found")
        client.setex(cache_key, 3600, json.dumps(video.to_dict()))
        return video.to_dict()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/")
def update_video_status(id: str,
                        db: Session = Depends(get_db)):
    try:
        video = db.query(Video).filter(Video.id == id).first()
        if not video:
            raise HTTPException(status_code=404, detail="Video not found")
        video.is_processing = ProcessingStatus.COMPLETED
        db.commit()
        db.refresh(video)
        return video
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

from db.base import Base
from db.db import engine
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import upload
from routes import auth
from routes import video

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

app.include_router(auth.router, prefix="/auth")
app.include_router(upload.router, prefix="/upload/video")
app.include_router(video.router, prefix="/videos")


@app.get("/")
async def root():
    return {"message": "Hello World"}


Base.metadata.create_all(engine)

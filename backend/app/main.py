from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import Base, engine
from app.routers import auth, users, photos, friends
from app.storage import ensure_upload_dir

Base.metadata.create_all(bind=engine)
ensure_upload_dir()

app = FastAPI(title="Locket Clone API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(friends.router)
app.include_router(photos.router)


@app.get("/health")
def health():
    return {"status": "ok"}

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from database import engine, Base
from routers import candidates, batches, photos

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="县招办考生报名管理系统",
    description="考生档案 CRUD、报名批次管理、证件照上传校验",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(candidates.router)
app.include_router(batches.router)
app.include_router(photos.router)

uploads_path = Path("uploads")
uploads_path.mkdir(exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


@app.get("/api/health", tags=["系统"])
def health_check():
    return {"status": "ok"}

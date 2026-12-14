from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import settings
from .routes_admin import auth, router as admin_router
from .routes_public import router as public_router

app = FastAPI(title="Teacher portfolio API")

if settings.cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[o.strip() for o in settings.cors_origins.split(",")],
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(public_router)
app.include_router(auth)
app.include_router(admin_router)

settings.upload_dir.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")


# In production one process serves the built frontend too (npm run build).
@app.get("/{path:path}", include_in_schema=False)
def frontend(path: str):
    dist = settings.frontend_dist.resolve()
    if path.startswith("api/") or not (dist / "index.html").is_file():
        raise HTTPException(404, "Not found")
    file = (dist / path).resolve()
    return FileResponse(file if file.is_relative_to(dist) and file.is_file() else dist / "index.html")

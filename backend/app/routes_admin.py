import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models, schemas
from .config import settings
from .db import get_db
from .routes_public import ordered
from .security import RateLimit, check_password, create_token, require_admin

auth = APIRouter(prefix="/api/auth")
login_limit = RateLimit(limit=8, seconds=300)
router = APIRouter(prefix="/api/admin", dependencies=[Depends(require_admin)])
MAX_UPLOAD = 5 * 1024 * 1024


@auth.post("/login", response_model=schemas.Token, dependencies=[Depends(login_limit)])
def login(data: schemas.Login):
    if not check_password(data.password):
        raise HTTPException(401, "That password is not correct.")
    return {"token": create_token()}


@router.put("/profile", response_model=schemas.ProfileIn)
def update_profile(data: schemas.ProfileIn, db: Session = Depends(get_db)):
    profile = db.get(models.Profile, 1) or models.Profile(id=1)
    for key, value in data.model_dump().items():
        setattr(profile, key, value)
    db.add(profile)
    db.commit()
    return profile


def fetch(db: Session, model, item_id: int):
    item = db.get(model, item_id)
    if not item:
        raise HTTPException(404, "That item no longer exists. Reload the page.")
    return item


def add_crud(path: str, model, schema_in, schema_out) -> None:
    def list_items(db: Session = Depends(get_db)):
        return ordered(db, model)

    def create(data: schema_in, db: Session = Depends(get_db)):
        item = model(**data.model_dump())
        db.add(item)
        db.commit()
        return item

    def update(item_id: int, data: schema_in, db: Session = Depends(get_db)):
        item = fetch(db, model, item_id)
        for key, value in data.model_dump().items():
            setattr(item, key, value)
        db.commit()
        return item

    def delete(item_id: int, db: Session = Depends(get_db)):
        db.delete(fetch(db, model, item_id))
        db.commit()

    router.add_api_route(f"/{path}", list_items, methods=["GET"], response_model=list[schema_out])
    router.add_api_route(f"/{path}", create, methods=["POST"], response_model=schema_out, status_code=201)
    router.add_api_route(f"/{path}/{{item_id}}", update, methods=["PUT"], response_model=schema_out)
    router.add_api_route(f"/{path}/{{item_id}}", delete, methods=["DELETE"], status_code=204)


add_crud("milestones", models.Milestone, schemas.MilestoneIn, schemas.MilestoneOut)
add_crud("skills", models.Skill, schemas.SkillIn, schemas.SkillOut)
add_crud("projects", models.Project, schemas.ProjectIn, schemas.ProjectOut)


@router.get("/messages", response_model=list[schemas.MessageOut])
def list_messages(db: Session = Depends(get_db)):
    query = select(models.Message).order_by(models.Message.created_at.desc(), models.Message.id.desc())
    return db.scalars(query).all()


@router.patch("/messages/{item_id}/read", response_model=schemas.MessageOut)
def mark_read(item_id: int, db: Session = Depends(get_db)):
    message = fetch(db, models.Message, item_id)
    message.is_read = True
    db.commit()
    return message


@router.delete("/messages/{item_id}", status_code=204)
def delete_message(item_id: int, db: Session = Depends(get_db)):
    db.delete(fetch(db, models.Message, item_id))
    db.commit()


@router.post("/uploads", status_code=201)
def upload_image(file: UploadFile):
    data = file.file.read(MAX_UPLOAD + 1)
    if len(data) > MAX_UPLOAD:
        raise HTTPException(413, "Choose an image smaller than 5 MB.")
    # Decide the type from the bytes, never from the client's filename or header.
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        ext = "png"
    elif data.startswith(b"\xff\xd8\xff"):
        ext = "jpg"
    elif data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        ext = "webp"
    else:
        raise HTTPException(415, "Choose a PNG, JPEG or WebP image.")
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    name = f"{uuid.uuid4().hex}.{ext}"
    (settings.upload_dir / name).write_bytes(data)
    return {"url": f"/uploads/{name}"}

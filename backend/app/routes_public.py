from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models, schemas
from .db import get_db
from .security import RateLimit

router = APIRouter(prefix="/api")
message_limit = RateLimit(limit=5, seconds=600)


def ordered(db: Session, model):
    return db.scalars(select(model).order_by(model.position, model.id)).all()


@router.get("/portfolio", response_model=schemas.Portfolio)
def portfolio(db: Session = Depends(get_db)):
    profile = db.get(models.Profile, 1)
    if not profile:
        raise HTTPException(503, "No content yet. Run: python -m app.seed")
    return {
        "profile": profile,
        "milestones": ordered(db, models.Milestone),
        "skills": ordered(db, models.Skill),
        "projects": ordered(db, models.Project),
    }


@router.post("/messages", status_code=201, dependencies=[Depends(message_limit)])
def send_message(data: schemas.MessageIn, db: Session = Depends(get_db)):
    if not data.website:  # bots that fill the hidden field get a success and nothing is stored
        db.add(models.Message(**data.model_dump(exclude={"website"})))
        db.commit()
    return {"ok": True}

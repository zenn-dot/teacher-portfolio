from datetime import datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field, StringConstraints


def _web_link(value: str) -> str:
    # Blocks javascript: and data: URLs from ever reaching an href/src.
    if value and not value.startswith(("https://", "http://", "/uploads/")):
        raise ValueError("Use a link starting with https:// or http://")
    return value


def text(max_length: int, min_length: int = 0):
    return Annotated[str, StringConstraints(strip_whitespace=True, min_length=min_length, max_length=max_length)]


Link = Annotated[str, StringConstraints(strip_whitespace=True, max_length=500), AfterValidator(_web_link)]


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class ProfileIn(ORM):
    name: text(120, 1)
    role: text(160, 1)
    headline_back: text(14, 1)
    headline_front: text(14, 1)
    intro: text(600, 1)
    about_intro: text(2000, 1)
    about_background: text(4000, 1)
    philosophy: text(600, 1)
    email: EmailStr
    phone: text(60) = ""
    location: text(120) = ""


class MilestoneIn(ORM):
    period: text(40, 1)
    title: text(160, 1)
    description: text(1000) = ""
    position: int = 0


class SkillIn(ORM):
    name: text(120, 1)
    category: text(80, 1)
    description: text(1000) = ""
    position: int = 0


class ProjectIn(ORM):
    title: text(160, 1)
    kind: text(80) = ""
    year: text(20) = ""
    summary: text(2000, 1)
    achievement: text(200) = ""
    link: Link = ""
    image_url: Link = ""
    position: int = 0


class MilestoneOut(MilestoneIn):
    id: int


class SkillOut(SkillIn):
    id: int


class ProjectOut(ProjectIn):
    id: int


class Portfolio(BaseModel):
    profile: ProfileIn
    milestones: list[MilestoneOut]
    skills: list[SkillOut]
    projects: list[ProjectOut]


class MessageIn(BaseModel):
    name: text(120, 1)
    email: EmailStr
    body: text(4000, 10)
    website: str = Field(default="", max_length=200)  # honeypot, hidden from people


class MessageOut(ORM):
    id: int
    name: str
    email: str
    body: str
    is_read: bool
    created_at: datetime


class Login(BaseModel):
    password: str = Field(max_length=200)


class Token(BaseModel):
    token: str

"""Fill an empty database with clearly marked sample content: python -m app.seed"""
from sqlalchemy import select

from . import models
from .db import SessionLocal


def seed() -> None:
    with SessionLocal() as db:
        if db.get(models.Profile, 1):
            print("Content already exists, nothing changed.")
            return
        db.add(models.Profile(
            id=1,
            name="Your Name",
            role="Teacher and mentor",
            headline_back="LEARN",
            headline_front="BOLDLY",
            intro="I help students ask better questions, try things before they feel ready, and finish what they start.",
            about_intro="Sample text: say who you teach, what you teach, and what a student can expect in your classroom.",
            about_background="Sample text: describe your education, how you came to teaching, and the experience that shaped the way you work. Edit this in the admin panel.",
            philosophy="Every student has a power they have not tried yet. My job is to give them a safe place to test it.",
            email="teacher@example.com",
            location="Your city",
        ))
        if not db.scalar(select(models.Milestone.id).limit(1)):
            db.add_all(models.Milestone(position=i, period=p, title=t, description=d) for i, (p, t, d) in enumerate([
                ("Year", "Sample: your degree", "Where you studied and what you specialised in."),
                ("Year", "Sample: first teaching post", "The school, the age group and what you learned there."),
                ("Today", "Sample: current role", "What you teach now and what you are building."),
            ]))
            db.add_all(models.Skill(position=i, name=n, category=c, description=d) for i, (n, c, d) in enumerate([
                ("Lesson design", "Teaching", "Planning lessons around what students should be able to do by the end."),
                ("Project-based learning", "Teaching", "Longer pieces of work with a real audience and a clear finish."),
                ("Feedback and assessment", "Teaching", "Specific, timely feedback that tells a student the next step."),
                ("Classroom technology", "Tools", "Digital tools used where they help, and left out where they do not."),
                ("Mentoring", "People", "One-to-one support for goals beyond the syllabus."),
            ]))
            db.add_all(models.Project(position=i, title=t, kind=k, year="Year", summary=s, achievement=a) for i, (t, k, s, a) in enumerate([
                ("Sample: student showcase", "Event", "Describe a project your students presented: the goal, what they made and who came to see it.", "Add the result you are proudest of"),
                ("Sample: new course", "Curriculum", "Describe a course or unit you designed and what changed for the students who took it.", "Add a measurable outcome"),
                ("Sample: club or team", "Community", "Describe a club, team or competition you lead and how students join.", "Add an award or milestone"),
            ]))
        db.commit()
        print("Sample content added.")


if __name__ == "__main__":
    seed()

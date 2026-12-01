from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Species(Base):
    __tablename__ = "species"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    sort: Mapped[int] = mapped_column(Integer, default=0)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class Breed(Base):
    __tablename__ = "breeds"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    species_id: Mapped[str] = mapped_column(
        ForeignKey("species.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String, nullable=False)
    subtitle: Mapped[str] = mapped_column(String, default="")
    direction: Mapped[str] = mapped_column(String, nullable=False, index=True)
    egg_production_min: Mapped[int | None] = mapped_column(Integer, nullable=True)
    egg_production_max: Mapped[int | None] = mapped_column(Integer, nullable=True)
    egg_mass_min_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    egg_mass_max_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    female_weight_min_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    female_weight_max_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    male_weight_min_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    male_weight_max_kg: Mapped[float | None] = mapped_column(Float, nullable=True)
    hatchability_pct: Mapped[int | None] = mapped_column(Integer, nullable=True)
    survival_pct: Mapped[int | None] = mapped_column(Integer, nullable=True)
    origin: Mapped[str] = mapped_column(Text, default="")
    purpose: Mapped[str] = mapped_column(Text, default="")
    exterior: Mapped[str] = mapped_column(Text, default="")
    keeping: Mapped[str] = mapped_column(Text, default="")
    feeding: Mapped[str] = mapped_column(Text, default="")
    source: Mapped[str] = mapped_column(String, default="")
    image_url: Mapped[str | None] = mapped_column(String, nullable=True)
    feed_per_day_g: Mapped[float | None] = mapped_column(Float, nullable=True)
    water_per_day_ml: Mapped[float | None] = mapped_column(Float, nullable=True)
    tags: Mapped[list] = mapped_column(JSONB, default=list)
    version: Mapped[int] = mapped_column(Integer, default=1)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class BreedMedia(Base):
    __tablename__ = "breed_media"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    breed_id: Mapped[str] = mapped_column(
        ForeignKey("breeds.id", ondelete="CASCADE")
    )
    kind: Mapped[str] = mapped_column(String, default="other")
    url: Mapped[str] = mapped_column(String, nullable=False)
    sort: Mapped[int] = mapped_column(Integer, default=0)


class FeedNorm(Base):
    __tablename__ = "feed_norms"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    breed_id: Mapped[str | None] = mapped_column(
        ForeignKey("breeds.id", ondelete="CASCADE"), nullable=True
    )
    phase: Mapped[str] = mapped_column(String, nullable=False)
    feed_per_day_g: Mapped[float] = mapped_column(Float, nullable=False)
    water_per_day_ml: Mapped[float] = mapped_column(Float, nullable=False)
    source: Mapped[str] = mapped_column(String, default="")


class Teacher(Base):
    __tablename__ = "teachers"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String, nullable=False)
    full_name: Mapped[str] = mapped_column(String, default="")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class Test(Base):
    __tablename__ = "tests"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    teacher_id: Mapped[str] = mapped_column(
        ForeignKey("teachers.id", ondelete="CASCADE")
    )
    title: Mapped[str] = mapped_column(String, nullable=False)
    topic: Mapped[str] = mapped_column(String, default="")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    test_id: Mapped[str] = mapped_column(
        ForeignKey("tests.id", ondelete="CASCADE")
    )
    text: Mapped[str] = mapped_column(Text, nullable=False)
    image_url: Mapped[str | None] = mapped_column(String, nullable=True)
    options: Mapped[list] = mapped_column(JSONB, nullable=False)
    correct_index: Mapped[int] = mapped_column(Integer, default=0)
    sort: Mapped[int] = mapped_column(Integer, default=0)


class AccessCode(Base):
    __tablename__ = "access_codes"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    test_id: Mapped[str] = mapped_column(
        ForeignKey("tests.id", ondelete="CASCADE")
    )
    code: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class Attempt(Base):
    __tablename__ = "attempts"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    test_id: Mapped[str] = mapped_column(
        ForeignKey("tests.id", ondelete="CASCADE")
    )
    student_code: Mapped[str] = mapped_column(String, nullable=False)
    score: Mapped[int] = mapped_column(Integer, default=0)
    total: Mapped[int] = mapped_column(Integer, default=0)
    answers: Mapped[dict] = mapped_column(JSONB, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class CatalogRevision(Base):
    __tablename__ = "catalog_revisions"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    payload: Mapped[dict] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

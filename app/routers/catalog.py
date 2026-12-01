from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(tags=["catalog"])


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.get("/catalog/manifest", response_model=schemas.ManifestOut)
def manifest(db: Session = Depends(get_db)) -> schemas.ManifestOut:
    version = db.scalar(select(func.max(models.CatalogRevision.version))) or 1
    species = [s.id for s in db.scalars(select(models.Species))]
    breeds = [b.id for b in db.scalars(select(models.Breed))]
    return schemas.ManifestOut(version=version, species=species, breeds=breeds)


@router.get("/species", response_model=list[schemas.SpeciesOut])
def species(db: Session = Depends(get_db)) -> list[schemas.SpeciesOut]:
    rows = db.scalars(select(models.Species).order_by(models.Species.sort))
    return [
        schemas.SpeciesOut(id=s.id, name=s.name, sort=s.sort) for s in rows
    ]


@router.get("/breeds", response_model=list[schemas.BreedOut])
def breeds(db: Session = Depends(get_db)) -> list[schemas.BreedOut]:
    return [_to_out(b) for b in db.scalars(select(models.Breed))]


@router.get("/breeds/{breed_id}", response_model=schemas.BreedOut)
def breed(breed_id: str, db: Session = Depends(get_db)) -> schemas.BreedOut:
    b = db.get(models.Breed, breed_id)
    if b is None:
        raise HTTPException(status_code=404, detail="Порода не найдена")
    return _to_out(b)


def _range(lo, hi):
    if lo is None or hi is None:
        return None
    return [float(lo), float(hi)]


def _to_out(b: models.Breed) -> schemas.BreedOut:
    return schemas.BreedOut(
        id=b.id,
        name=b.name,
        subtitle=b.subtitle or "",
        species=b.species_id,
        direction=b.direction,
        eggProduction=_range(b.egg_production_min, b.egg_production_max),
        eggMassG=_range(b.egg_mass_min_g, b.egg_mass_max_g),
        femaleWeightKg=_range(b.female_weight_min_kg, b.female_weight_max_kg),
        maleWeightKg=_range(b.male_weight_min_kg, b.male_weight_max_kg),
        hatchabilityPct=b.hatchability_pct,
        survivalPct=b.survival_pct,
        feedPerDayG=b.feed_per_day_g,
        waterPerDayMl=b.water_per_day_ml,
        origin=b.origin,
        purpose=b.purpose or "",
        exterior=b.exterior,
        keeping=b.keeping,
        feeding=b.feeding,
        source=b.source or "",
        image=b.image_url,
        tags=b.tags,
    )

import secrets

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from .. import config, models, schemas
from ..database import get_db

router = APIRouter(tags=["admin"])


def _require_admin(admin_key: str | None) -> None:
    if admin_key != config.ADMIN_KEY:
        raise HTTPException(status_code=403, detail="Неверный ADMIN_KEY")


def _to_model(payload: schemas.BreedIn) -> models.Breed:
    return models.Breed(
        id=payload.id,
        species_id=payload.species_id,
        name=payload.name,
        subtitle=payload.subtitle,
        direction=payload.direction,
        egg_production_min=payload.egg_production_min,
        egg_production_max=payload.egg_production_max,
        egg_mass_min_g=payload.egg_mass_min_g,
        egg_mass_max_g=payload.egg_mass_max_g,
        female_weight_min_kg=payload.female_weight_min_kg,
        female_weight_max_kg=payload.female_weight_max_kg,
        male_weight_min_kg=payload.male_weight_min_kg,
        male_weight_max_kg=payload.male_weight_max_kg,
        hatchability_pct=payload.hatchability_pct,
        survival_pct=payload.survival_pct,
        origin=payload.origin,
        purpose=payload.purpose,
        exterior=payload.exterior,
        keeping=payload.keeping,
        feeding=payload.feeding,
        source=payload.source,
        image_url=payload.image_url,
        feed_per_day_g=payload.feed_per_day_g,
        water_per_day_ml=payload.water_per_day_ml,
        tags=payload.tags,
    )


@router.post("/admin/species")
def create_species(
    payload: schemas.SpeciesIn,
    admin_key: str | None = Header(None),
    db: Session = Depends(get_db),
):
    _require_admin(admin_key)
    db.add(models.Species(id=payload.id, name=payload.name, sort=payload.sort))
    db.commit()
    return {"status": "ok"}


@router.delete("/admin/species/{species_id}")
def delete_species(
    species_id: str,
    admin_key: str | None = Header(None),
    db: Session = Depends(get_db),
):
    _require_admin(admin_key)
    obj = db.get(models.Species, species_id)
    if obj is None:
        raise HTTPException(status_code=404, detail="Вид не найден")
    db.delete(obj)
    db.commit()
    return {"status": "ok"}


@router.post("/admin/breeds")
def create_breed(
    payload: schemas.BreedIn,
    admin_key: str | None = Header(None),
    db: Session = Depends(get_db),
):
    _require_admin(admin_key)
    db.add(_to_model(payload))
    db.commit()
    return {"status": "ok", "id": payload.id}


@router.put("/admin/breeds/{breed_id}")
def update_breed(
    breed_id: str,
    payload: schemas.BreedIn,
    admin_key: str | None = Header(None),
    db: Session = Depends(get_db),
):
    _require_admin(admin_key)
    obj = db.get(models.Breed, breed_id)
    if obj is None:
        raise HTTPException(status_code=404, detail="Порода не найдена")
    for key, value in _to_model(payload).__dict__.items():
        if not key.startswith("_"):
            setattr(obj, key, value)
    obj.version += 1
    db.commit()
    return {"status": "ok"}


@router.delete("/admin/breeds/{breed_id}")
def delete_breed(
    breed_id: str,
    admin_key: str | None = Header(None),
    db: Session = Depends(get_db),
):
    _require_admin(admin_key)
    obj = db.get(models.Breed, breed_id)
    if obj is None:
        raise HTTPException(status_code=404, detail="Порода не найдена")
    db.delete(obj)
    db.commit()
    return {"status": "ok"}


@router.post("/admin/feed-norms")
def create_feed_norm(
    payload: schemas.FeedNormIn,
    admin_key: str | None = Header(None),
    db: Session = Depends(get_db),
):
    _require_admin(admin_key)
    db.add(
        models.FeedNorm(
            id=payload.id,
            breed_id=payload.breed_id,
            phase=payload.phase,
            feed_per_day_g=payload.feed_per_day_g,
            water_per_day_ml=payload.water_per_day_ml,
            source=payload.source,
        )
    )
    db.commit()
    return {"status": "ok"}


@router.post("/admin/catalog/publish")
def publish_catalog(
    admin_key: str | None = Header(None),
    db: Session = Depends(get_db),
):
    _require_admin(admin_key)
    current = db.query(models.CatalogRevision).order_by(
        models.CatalogRevision.version.desc()
    ).first()
    version = (current.version + 1) if current else 1
    db.add(
        models.CatalogRevision(
            id=secrets.token_hex(8), version=version, payload={"published": True}
        )
    )
    db.commit()
    return {"version": version}

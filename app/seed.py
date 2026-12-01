"""Сид каталога из справочника «Сельскохозяйственная птица» (86 пород).

Общий код для CLI (`seed_catalog.py`) и автосида при старте (`AUTO_SEED=true`).
Данные — `data/breed_reference.json` (экспорт справочника).
"""
import json
import os

from . import models

SPECIES = [
    ("chicken", "Куры", 1),
    ("duck", "Утки", 2),
    ("goose", "Гуси", 3),
    ("turkey", "Индейки", 4),
    ("quail", "Перепела", 5),
    ("guineafowl", "Цесарки", 6),
]

_BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(_BACKEND_DIR, "data", "breed_reference.json")


def load_reference(path: str | None = None) -> list[dict]:
    with open(path or DATA_PATH, encoding="utf-8") as f:
        return json.load(f)


def _pair(value):
    """[min, max] -> (min, max); None, если показателя нет."""
    if not value:
        return None, None
    return float(value[0]), float(value[-1])


def _apply(obj: models.Breed, b: dict) -> None:
    obj.species_id = b["species"]
    obj.name = b["name"]
    obj.subtitle = b.get("subtitle", "")
    obj.direction = b["direction"]

    egg_min, egg_max = _pair(b.get("eggProduction"))
    obj.egg_production_min = int(egg_min) if egg_min is not None else None
    obj.egg_production_max = int(egg_max) if egg_max is not None else None

    fem_min, fem_max = _pair(b.get("femaleWeightKg"))
    obj.female_weight_min_kg = fem_min
    obj.female_weight_max_kg = fem_max

    male_min, male_max = _pair(b.get("maleWeightKg"))
    obj.male_weight_min_kg = male_min
    obj.male_weight_max_kg = male_max

    # Этих показателей в справочнике нет — оставляем NULL (не выдумываем).
    obj.egg_mass_min_g = None
    obj.egg_mass_max_g = None
    obj.hatchability_pct = None
    obj.survival_pct = None
    obj.feed_per_day_g = None
    obj.water_per_day_ml = None

    obj.origin = b.get("origin", "")
    obj.purpose = b.get("purpose", "")
    obj.exterior = b.get("exterior", "")
    obj.keeping = b.get("keeping", "")
    obj.feeding = b.get("feeding", "")
    obj.source = b.get("source", "")
    obj.image_url = b.get("image")
    obj.tags = b.get("tags", [])


def seed(db, data: list[dict] | None = None) -> int:
    """Идемпотентно заполняет виды и породы. Возвращает число пород."""
    data = data if data is not None else load_reference()

    for sid, name, sort in SPECIES:
        obj = db.get(models.Species, sid)
        if obj is None:
            db.add(models.Species(id=sid, name=name, sort=sort))
        else:
            obj.name = name
            obj.sort = sort
    db.commit()

    for b in data:
        obj = db.get(models.Breed, b["id"])
        if obj is None:
            obj = models.Breed(id=b["id"])
            db.add(obj)
        _apply(obj, b)
    db.commit()

    # Начальная версия каталога для /catalog/manifest.
    if db.query(models.CatalogRevision).count() == 0:
        db.add(
            models.CatalogRevision(
                id="initial", version=1, payload={"seeded": len(data)}
            )
        )
        db.commit()

    return len(data)


def seed_if_empty(db) -> int:
    """Сидит каталог только если таблица пород пуста."""
    if db.query(models.Breed).count() > 0:
        return 0
    return seed(db)

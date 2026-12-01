"""CLI-сид каталога из справочника (86 пород).

Запуск:
    cd backend
    DATABASE_URL=postgresql+psycopg2://... python -m seed_catalog

Идемпотентен: виды и породы обновляются по `id`. В контейнере/на сервере
удобнее включить `AUTO_SEED=true` — каталог засеется при первом старте.
"""
from app import models
from app.database import Base, SessionLocal, engine
from app.seed import seed


def main() -> None:
    Base.metadata.create_all(engine)
    db = SessionLocal()
    try:
        total = seed(db)
        print(f"seeded breeds: {db.query(models.Breed).count()} (из {total})")
    finally:
        db.close()


if __name__ == "__main__":
    main()

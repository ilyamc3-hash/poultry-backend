"""CLI: создание/обновление учётки преподавателя (bcrypt-хэш пароля).

Запуск:
    cd backend
    DATABASE_URL=postgresql+psycopg2://... \
      TEACHER_EMAIL=teacher@example.ru \
      TEACHER_PASSWORD='длинный-пароль' \
      TEACHER_NAME='Иванов И.И.' \
      python -m create_teacher

Идемпотентен: если e-mail уже есть — обновляет пароль и ФИО, иначе создаёт.
Пароль в лог не выводится.
"""
import os
import secrets

from app import models, security
from app.database import Base, SessionLocal, engine


def main() -> None:
    email = os.environ.get("TEACHER_EMAIL", "").strip().lower()
    password = os.environ.get("TEACHER_PASSWORD", "")
    full_name = os.environ.get("TEACHER_NAME", "").strip()

    if not email or not password:
        raise SystemExit("Задайте TEACHER_EMAIL и TEACHER_PASSWORD")
    if len(password) < 8:
        raise SystemExit("Пароль должен быть не короче 8 символов")

    Base.metadata.create_all(engine)
    db = SessionLocal()
    try:
        teacher = db.query(models.Teacher).filter_by(email=email).first()
        if teacher is None:
            teacher = models.Teacher(
                id=secrets.token_hex(8), email=email, full_name=full_name
            )
            db.add(teacher)
        teacher.password_hash = security.hash_password(password)
        teacher.full_name = full_name or teacher.full_name
        db.commit()
        print(f"teacher upserted: {teacher.email} (id={teacher.id})")
    finally:
        db.close()


if __name__ == "__main__":
    main()

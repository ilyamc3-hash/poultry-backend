import random
import secrets
import string

from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas, security
from ..database import get_db

router = APIRouter(tags=["tests"])

_bearer = HTTPBearer(auto_error=False)


def get_current_teacher(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    token: str | None = Header(None),
    db: Session = Depends(get_db),
) -> models.Teacher:
    """Достаёт преподавателя из `Authorization: Bearer <jwt>` (или legacy-заголовка
    `token`) и проверяет подпись/срок JWT."""
    raw = credentials.credentials if credentials else token
    if not raw:
        raise HTTPException(
            status_code=401,
            detail="Требуется авторизация",
            headers={"WWW-Authenticate": "Bearer"},
        )
    teacher_id = security.decode_token(raw)
    if not teacher_id:
        raise HTTPException(
            status_code=401,
            detail="Недействительный или просроченный токен",
            headers={"WWW-Authenticate": "Bearer"},
        )
    teacher = db.get(models.Teacher, teacher_id)
    if teacher is None:
        raise HTTPException(status_code=401, detail="Преподаватель не найден")
    return teacher


def _gen_code() -> str:
    alphabet = string.ascii_uppercase + string.digits
    return "".join(random.choices(alphabet, k=4))


def _test_out(db: Session, t: models.Test) -> schemas.TestOut:
    count = len(
        db.scalars(
            select(models.Question).where(models.Question.test_id == t.id)
        ).all()
    )
    return schemas.TestOut(id=t.id, title=t.title, topic=t.topic, question_count=count)


def _attempt_out(a: models.Attempt) -> schemas.AttemptOut:
    percent = a.score / a.total * 100 if a.total else 0
    return schemas.AttemptOut(
        student_code=a.student_code,
        score=a.score,
        total=a.total,
        percent=round(percent, 1),
        passed=percent >= 70,
    )


@router.post("/auth/login", response_model=schemas.LoginOut)
def login(payload: schemas.LoginIn, db: Session = Depends(get_db)):
    teacher = db.scalars(
        select(models.Teacher).where(models.Teacher.email == payload.email)
    ).first()
    if teacher is None or not security.verify_password(
        payload.password, teacher.password_hash
    ):
        raise HTTPException(status_code=401, detail="Неверный e-mail или пароль")
    return schemas.LoginOut(
        token=security.create_access_token(teacher.id), full_name=teacher.full_name
    )


@router.get("/tests", response_model=list[schemas.TestOut])
def list_tests(
    teacher: models.Teacher = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    rows = db.scalars(
        select(models.Test).where(models.Test.teacher_id == teacher.id)
    )
    return [_test_out(db, t) for t in rows]


@router.post("/tests", response_model=schemas.TestOut)
def create_test(
    payload: schemas.TestIn,
    teacher: models.Teacher = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    test = models.Test(
        id=secrets.token_hex(8),
        teacher_id=teacher.id,
        title=payload.title,
        topic=payload.topic,
    )
    db.add(test)
    for i, q in enumerate(payload.questions):
        db.add(
            models.Question(
                id=secrets.token_hex(8),
                test_id=test.id,
                text=q.text,
                image_url=q.image_url,
                options=q.options,
                correct_index=q.correct_index,
                sort=i,
            )
        )
    db.add(
        models.AccessCode(
            id=secrets.token_hex(8), test_id=test.id, code=_gen_code()
        )
    )
    db.commit()
    return _test_out(db, test)


@router.get("/tests/{test_id}/code")
def test_code(
    test_id: str,
    teacher: models.Teacher = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    ac = db.scalars(
        select(models.AccessCode).where(models.AccessCode.test_id == test_id)
    ).first()
    if ac is None:
        raise HTTPException(status_code=404, detail="Код не найден")
    return {"code": ac.code}


@router.get("/tests/{test_id}/results", response_model=list[schemas.AttemptOut])
def results(
    test_id: str,
    teacher: models.Teacher = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    attempts = db.scalars(
        select(models.Attempt).where(models.Attempt.test_id == test_id)
    )
    return [_attempt_out(a) for a in attempts]


@router.post("/attempts")
def submit_attempt(payload: schemas.AttemptIn, db: Session = Depends(get_db)):
    # Студент идентифицируется псевдоним-кодом, авторизация не требуется.
    db.add(
        models.Attempt(
            id=secrets.token_hex(8),
            test_id=payload.test_id,
            student_code=payload.student_code,
            score=payload.score,
            total=payload.total,
            answers=payload.answers,
        )
    )
    db.commit()
    return {"status": "ok"}

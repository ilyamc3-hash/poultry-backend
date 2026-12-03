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
    ac = db.scalars(
        select(models.AccessCode).where(models.AccessCode.test_id == t.id)
    ).first()
    return schemas.TestOut(
        id=t.id,
        title=t.title,
        topic=t.topic,
        question_count=count,
        code=ac.code if ac else "",
    )


def _attempt_out(a: models.Attempt) -> schemas.AttemptOut:
    percent = a.score / a.total * 100 if a.total else 0
    return schemas.AttemptOut(
        student_code=a.student_code,
        score=a.score,
        total=a.total,
        percent=round(percent, 1),
        passed=percent >= 70,
    )


def _question_out(q: models.Question) -> schemas.QuestionOut:
    return schemas.QuestionOut(
        id=q.id,
        text=q.text,
        image_url=q.image_url,
        options=q.options,
        correct_index=q.correct_index,
    )


def _test_detail(db: Session, t: models.Test) -> schemas.TestDetailOut:
    questions = db.scalars(
        select(models.Question)
        .where(models.Question.test_id == t.id)
        .order_by(models.Question.sort)
    ).all()
    ac = db.scalars(
        select(models.AccessCode).where(models.AccessCode.test_id == t.id)
    ).first()
    return schemas.TestDetailOut(
        id=t.id,
        title=t.title,
        topic=t.topic,
        code=ac.code if ac else "",
        questions=[_question_out(q) for q in questions],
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


@router.post("/tests", response_model=schemas.TestDetailOut)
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
    # Сразу фиксируем строку tests, чтобы потомки (questions/access_codes)
    # ссылались на существующий id (иначе FK-нарушение при flush).
    db.flush()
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
    return _test_detail(db, test)


@router.get("/tests/{test_id}", response_model=schemas.TestDetailOut)
def get_test(
    test_id: str,
    teacher: models.Teacher = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    t = db.get(models.Test, test_id)
    if t is None or t.teacher_id != teacher.id:
        raise HTTPException(status_code=404, detail="Тест не найден")
    return _test_detail(db, t)


@router.delete("/tests/{test_id}")
def delete_test(
    test_id: str,
    teacher: models.Teacher = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    t = db.get(models.Test, test_id)
    if t is None or t.teacher_id != teacher.id:
        raise HTTPException(status_code=404, detail="Тест не найден")
    db.delete(t)
    db.commit()
    return {"status": "ok"}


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
    t = db.get(models.Test, test_id)
    if t is None or t.teacher_id != teacher.id:
        raise HTTPException(status_code=404, detail="Тест не найден")
    attempts = db.scalars(
        select(models.Attempt).where(models.Attempt.test_id == test_id)
    )
    return [_attempt_out(a) for a in attempts]


@router.post("/tests/resolve", response_model=schemas.ResolveOut)
def resolve_test(payload: schemas.ResolveIn, db: Session = Depends(get_db)):
    """Студент вводит код доступа и получает тест (без правильных ответов)."""
    code = payload.code.strip().upper()
    ac = db.scalars(
        select(models.AccessCode).where(models.AccessCode.code == code)
    ).first()
    if ac is None:
        raise HTTPException(status_code=404, detail="Тест с таким кодом не найден")
    t = db.get(models.Test, ac.test_id)
    if t is None:
        raise HTTPException(status_code=404, detail="Тест с таким кодом не найден")
    questions = db.scalars(
        select(models.Question)
        .where(models.Question.test_id == t.id)
        .order_by(models.Question.sort)
    ).all()
    return schemas.ResolveOut(
        id=t.id,
        title=t.title,
        topic=t.topic,
        questions=[
            schemas.QuestionPublicOut(
                id=q.id, text=q.text, image_url=q.image_url, options=q.options
            )
            for q in questions
        ],
    )


@router.post("/attempts", response_model=schemas.AttemptDetailOut)
def submit_attempt(payload: schemas.AttemptIn, db: Session = Depends(get_db)):
    """Приём ответов студента; баллы считаются на сервере (без передачи ключа)."""
    test = db.get(models.Test, payload.test_id)
    if test is None:
        raise HTTPException(status_code=404, detail="Тест не найден")
    questions = db.scalars(
        select(models.Question).where(models.Question.test_id == test.id)
    ).all()

    correct: dict[str, bool] = {}
    correct_answers: dict[str, int] = {}
    score = 0
    for q in questions:
        idx = payload.answers.get(q.id)
        ok = isinstance(idx, int) and idx == q.correct_index
        correct[q.id] = ok
        correct_answers[q.id] = q.correct_index
        if ok:
            score += 1
    total = len(questions)

    db.add(
        models.Attempt(
            id=secrets.token_hex(8),
            test_id=test.id,
            student_code=payload.student_code,
            score=score,
            total=total,
            answers=payload.answers,
        )
    )
    db.commit()

    percent = score / total * 100 if total else 0
    return schemas.AttemptDetailOut(
        student_code=payload.student_code,
        score=score,
        total=total,
        percent=round(percent, 1),
        passed=percent >= 70,
        correct=correct,
        correct_answers=correct_answers,
    )

from typing import List, Optional

from pydantic import BaseModel


class BreedRange(BaseModel):
    min: float
    max: float


class BreedOut(BaseModel):
    id: str
    name: str
    subtitle: str = ""
    species: str
    direction: str
    eggProduction: Optional[List[float]] = None
    eggMassG: Optional[List[float]] = None
    femaleWeightKg: Optional[List[float]] = None
    maleWeightKg: Optional[List[float]] = None
    hatchabilityPct: Optional[int] = None
    survivalPct: Optional[int] = None
    feedPerDayG: Optional[float] = None
    waterPerDayMl: Optional[float] = None
    origin: str = ""
    purpose: str = ""
    exterior: str = ""
    keeping: str = ""
    feeding: str = ""
    source: str = ""
    image: Optional[str] = None
    tags: List[str] = []


class BreedIn(BaseModel):
    id: str
    species_id: str
    name: str
    subtitle: str = ""
    direction: str
    egg_production_min: Optional[int] = None
    egg_production_max: Optional[int] = None
    egg_mass_min_g: Optional[float] = None
    egg_mass_max_g: Optional[float] = None
    female_weight_min_kg: Optional[float] = None
    female_weight_max_kg: Optional[float] = None
    male_weight_min_kg: Optional[float] = None
    male_weight_max_kg: Optional[float] = None
    hatchability_pct: Optional[int] = None
    survival_pct: Optional[int] = None
    origin: str = ""
    purpose: str = ""
    exterior: str = ""
    keeping: str = ""
    feeding: str = ""
    source: str = ""
    image_url: Optional[str] = None
    feed_per_day_g: Optional[float] = None
    water_per_day_ml: Optional[float] = None
    tags: List[str] = []


class SpeciesOut(BaseModel):
    id: str
    name: str
    sort: int


class SpeciesIn(BaseModel):
    id: str
    name: str
    sort: int = 0


class FeedNormIn(BaseModel):
    id: str
    breed_id: Optional[str] = None
    phase: str
    feed_per_day_g: float
    water_per_day_ml: float
    source: str = ""


class ManifestOut(BaseModel):
    version: int
    species: List[str]
    breeds: List[str]


class LoginIn(BaseModel):
    email: str
    password: str


class LoginOut(BaseModel):
    token: str
    full_name: str


class QuestionIn(BaseModel):
    text: str
    options: List[str]
    correct_index: int
    image_url: Optional[str] = None


class TestIn(BaseModel):
    title: str
    topic: str = ""
    questions: List[QuestionIn]


class TestOut(BaseModel):
    id: str
    title: str
    topic: str
    question_count: int
    code: str = ""


class QuestionOut(BaseModel):
    id: str
    text: str
    image_url: Optional[str] = None
    options: List[str]
    correct_index: int


class TestDetailOut(BaseModel):
    """Полный тест для преподавателя: вопросы с правильными ответами + код."""
    id: str
    title: str
    topic: str
    code: str
    questions: List[QuestionOut]


class QuestionPublicOut(BaseModel):
    """Вопрос для студента — без правильного ответа."""
    id: str
    text: str
    image_url: Optional[str] = None
    options: List[str]


class ResolveIn(BaseModel):
    code: str


class ResolveOut(BaseModel):
    id: str
    title: str
    topic: str
    questions: List[QuestionPublicOut]


class AttemptIn(BaseModel):
    test_id: str
    student_code: str
    answers: dict = {}


class AttemptOut(BaseModel):
    student_code: str
    score: int
    total: int
    percent: float
    passed: bool


class AttemptDetailOut(BaseModel):
    """Результат студента после серверного подсчёта + разбор по вопросам."""
    student_code: str
    score: int
    total: int
    percent: float
    passed: bool
    correct: dict = {}
    correct_answers: dict = {}

# Бэкенд справочника птицеводства

Серверная часть мобильного приложения: обновляемая база видов и пород,
тесты преподавателей, результаты студентов, панель администрирования.

## Стек

- FastAPI + Pydantic v2
- SQLAlchemy 2.0 + PostgreSQL
- объектное хранилище S3-совместимое (изображения пород)

## Запуск (локально)

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
docker compose up -d db          # PostgreSQL
DATABASE_URL=postgresql+psycopg2://poultry:poultry@localhost:5432/poultry \
  uvicorn app.main:app --reload
```

Либо полностью в контейнерах:

```bash
docker compose up --build
```

Swagger-документация: `http://localhost:8000/docs`.

После первого запуска заполните каталог 86 породами из справочника:

```bash
python -m seed_catalog
```

Скрипт идемпотентен (виды и породы обновляются по `id`), данные лежат в
`data/breed_reference.json` (экспорт справочника, см. `_extract/build_catalog.py`).
На сервере удобнее включить `AUTO_SEED=true` — каталог засеется при первом старте.

Учётка преподавателя создаётся отдельным CLI (пароль хэшируется bcrypt):

```bash
TEACHER_EMAIL=teacher@example.ru TEACHER_PASSWORD='...' TEACHER_NAME='Иванов И.И.' \
  python -m create_teacher
```

Веб-панель администрирования для контент-менеджера — `admin-panel/index.html`
(открыть файлом в браузере, указать URL API и `ADMIN_KEY`).

## Деплой

Пошаговая инструкция для Timeweb Cloud (Cloud Apps + DBaaS или VDS + docker
compose): [`../poultry_app/docs/05_deploy_timeweb.md`](../poultry_app/docs/05_deploy_timeweb.md).

Файлы для деплоя: `Dockerfile`, `docker-compose.prod.yml`, `.env.example`.

## Переменные окружения

| Переменная | По умолчанию | Назначение |
|---|---|---|
| `DATABASE_URL` | `postgresql+psycopg2://poultry:poultry@localhost:5432/poultry` | строка подключения |
| `ADMIN_KEY` | `dev-admin-key` | ключ доступа к админ-эндпоинтам |
| `JWT_SECRET` | `dev-jwt-secret-change-me` | секрет подписи JWT (обязательно сменить) |
| `JWT_ACCESS_TTL_SECONDS` | `604800` (7 сут) | срок жизни access-токена |
| `AUTO_SEED` | `false` | при первом запуске создать таблицы и засеять 86 пород |
| `S3_ENDPOINT` | — | endpoint S3-совместимого хранилища (напр. `https://s3.timeweb.cloud`) |
| `S3_BUCKET` | — | имя бакета |
| `S3_ACCESS_KEY` / `S3_SECRET_KEY` | — | ключи доступа к бакету |
| `S3_REGION` | `ru-1` | регион бакета |
| `S3_PUBLIC_BASE` | — | публичный/CDN-префикс URL изображений |

## Замечания по безопасности (перед продом)

- Авторизация преподавателя — bcrypt (пароли) + JWT (подписанные access-токены).
  Обязательно смените `JWT_SECRET` в проде; токен передаётся как
  `Authorization: Bearer <jwt>`.
- `ADMIN_KEY` обязателен к смене; в проде — отдельная роль/провайдер.
- Хостинг и БД должны находиться в РФ-регионе (локализация ПДн, ч. 5 ст. 18 152-ФЗ).

## Соответствие клиенту

- `GET /catalog/manifest` — версия каталога для офлайн-синхронизации.
- `GET /breeds` — дельта каталога (поля совпадают с `assets/data/breeds.json`):
  `subtitle`, `purpose`, `source`, `image` и nullable-показатели
  (`eggProduction`, `femaleWeightKg`, `maleWeightKg`; отсутствующие в источнике
  значения возвращаются как `null`, а не `0`).
- `POST /attempts` — приём результатов студента (псевдоним-код, не ФИО).

## Каталог

Источник — справочник «Сельскохозяйственная птица. Иллюстрированный справочник»
(86 пород: куры, утки, гуси, индейки, перепела). Медиа (иллюстрации) на сервере
пока хранятся как относительные пути в `image_url`; при деплое их нужно
переложить в S3 и отдавать через CDN (поле `breed_media`).

## Медиа (S3)

Загрузка 86 иллюстраций в S3-совместимое хранилище (Timeweb S3):

```bash
S3_ENDPOINT=https://s3.timeweb.cloud S3_BUCKET=<bucket> \
S3_ACCESS_KEY=<key> S3_SECRET_KEY=<secret> python -m upload_images
```

Скрипт идемпотентен, берёт PNG из `poultry_app/assets/images/breeds/`, кладёт по
ключам `breeds/<id>.png` и пишет `s3_mapping.json` (id → публичный URL) для
последующего обновления `image_url` в каталоге.

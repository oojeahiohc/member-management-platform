# 1. Vue Build
FROM node:24-bookworm-slim AS frontend-build

WORKDIR /build
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci

COPY frontend/ ./
ENV VITE_API_BASE_URL=/api
RUN npm run test
RUN npm run build

# 2. FastAPI 실행 환경
FROM python:3.14-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app/backend
COPY backend/requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY backend/app ./app
COPY backend/migrations ./migrations
COPY backend/alembic.ini backend/auth.py backend/accounts.py backend/cloud.py ./

COPY --from=frontend-build /build/dist /app/frontend/dist

# 3. 일반 사용자 권한으로 실행
RUN useradd --system --create-home memberapp
USER memberapp

EXPOSE 10000

# 4. Migration 적용 후 Uvicorn 실행
CMD ["sh", "-c", ": \"${DATABASE_URL:?DATABASE_URL is required}\" \"${JWT_SECRET:?JWT_SECRET is required}\" \"${APP_ORIGIN:?APP_ORIGIN is required}\" && python -m alembic upgrade head && exec python -m uvicorn cloud:app --host 0.0.0.0 --port \"${PORT:-10000}\""]
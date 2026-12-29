from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.datastructures import Headers
from starlette.exceptions import HTTPException

from app.main import app as api_app

DIST_PATH = Path(__file__).resolve().parents[1] / "frontend" / "dist"


# 1. Vue Router의 HTML 경로 처리
class SPAStaticFiles(StaticFiles):
    async def get_response(self, path, scope):
        try:
            response = await super().get_response(path, scope)
        except HTTPException as exc:
            if (
                exc.status_code != 404
                or scope["method"] not in ("GET", "HEAD")
                or "text/html" not in Headers(scope=scope).get("accept", "")
            ):
                raise

            response = await super().get_response("index.html", scope)

        # HTML은 재검증하여 최신 Build 사용
        if response.headers.get("content-type", "").startswith("text/html"):
            response.headers["cache-control"] = "no-cache"

        return response


# 2. 클라우드 Application 및 Health Check
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


@app.get("/healthz", include_in_schema=False)
def healthz():
    return {"status": "ok"}


# 3. API를 먼저 등록
app.mount("/api", api_app)

# 4. Vue 정적 파일 및 SPA 경로 등록
app.mount("/", SPAStaticFiles(directory=DIST_PATH, html=True), name="frontend")
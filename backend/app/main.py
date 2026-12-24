from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from auth import init_auth_db, router as auth_router
from app.database import init_db
from app.routers.member_router import router as member_router
from app.services.member_service import InvalidName, MemberNotFound

# 1. Database 초기화
init_db()      # 회원 Table 생성
init_auth_db() # JWT 폐기 Table 생성

# 2. FastAPI Application 생성
app = FastAPI()

# 3. Response 저장 제한 Middleware
@app.middleware("http")
async def prevent_cache(request: Request, call_next):
    response = await call_next(request)

    # 인증 및 회원 API 응답의 Cache 저장 방지
    response.headers["Cache-Control"] = "no-store"

    return response

# 4. Router 등록
app.include_router(auth_router)   # 인증 API
app.include_router(member_router) # 회원 CRUD API

# 5. 회원이 존재하지 않는 경우 404 Response 반환
@app.exception_handler(MemberNotFound)
async def missing(request, exc):
    return JSONResponse(
        status_code=404,
        content={"detail": "회원을 찾을 수 없습니다."}
    )

# 6. 회원 이름이 유효하지 않은 경우 400 Response 반환
@app.exception_handler(InvalidName)
async def invalid(request, exc):
    return JSONResponse(
        status_code=400,
        content={"detail": "회원 이름을 입력하세요."}
    )
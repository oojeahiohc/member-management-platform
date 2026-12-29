from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from auth import router as auth_router
from app.routers.member_router import router as member_router
from app.routers.fields import router as field_router
from app.services.member_service import InvalidAge, InvalidName, MemberConflict, MemberNotFound


# 1. FastAPI Application 생성
app = FastAPI()


# 2. Response 저장 제한 Middleware
@app.middleware("http")
async def prevent_cache(request: Request, call_next):
    response = await call_next(request)

    response.headers["Cache-Control"] = "no-store"

    return response


# 3. Router 등록
app.include_router(auth_router)
app.include_router(member_router)
app.include_router(field_router)


# 4. 회원이 존재하지 않는 경우
@app.exception_handler(MemberNotFound)
async def missing(request, exc):
    return JSONResponse(
        status_code=404,
        content={"detail": "회원을 찾을 수 없습니다."}
    )


# 5. 유효하지 않은 회원 이름
@app.exception_handler(InvalidName)
async def invalid(request, exc):
    return JSONResponse(
        status_code=400,
        content={"detail": "회원 이름을 입력하세요."}
    )


@app.exception_handler(InvalidAge)
async def invalid_age(request, exc):
    return JSONResponse(
        status_code=422,
        content={"detail": "나이는 0세부터 150세까지 입력하세요."}
    )


# 6. 조회 이후 회원 정보가 변경된 경우
@app.exception_handler(MemberConflict)
async def conflict(request, exc):
    return JSONResponse(
        status_code=409,
        content={"detail": "다른 곳에서 회원 정보가 변경되어 저장하지 못했습니다."}
    )

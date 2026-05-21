from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from app.schemas import User, UserResponse, ErrorResponse

router = APIRouter()

# хранение в памяти для теста
users_db = {}

@router.exception_handler(ValidationError)
async def validation_exception_handler(request: Request, exc: ValidationError):
    return JSONResponse(
        status_code=422,
        content=ErrorResponse(
            status_code=422,
            message="Validation error: " + str(exc.errors()),
            error_type="ValidationError"
        ).model_dump()
    )

@router.post("/users", response_model=UserResponse, status_code=201)
async def create_user(user: User):
    user_id = len(users_db) + 1
    users_db[user_id] = user.model_dump()
    return UserResponse(**user.model_dump())

@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int):
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    return UserResponse(**users_db[user_id])

@router.delete("/users/{user_id}", status_code=204)
async def delete_user(user_id: int):
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    del users_db[user_id]
    return None
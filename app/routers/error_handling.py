from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from app.exceptions import CustomExceptionA, CustomExceptionB
from app.schemas import ErrorResponse

router = APIRouter()

@router.exception_handler(CustomExceptionA)
async def custom_exception_a_handler(request: Request, exc: CustomExceptionA):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status_code=exc.status_code,
            message=exc.message,
            error_type="CustomExceptionA"
        ).model_dump()
    )

@router.exception_handler(CustomExceptionB)
async def custom_exception_b_handler(request: Request, exc: CustomExceptionB):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status_code=exc.status_code,
            message=exc.message,
            error_type="CustomExceptionB"
        ).model_dump()
    )

@router.get("/trigger-exception-a")
async def trigger_exception_a():
    raise CustomExceptionA("This is a custom exception A triggered")

@router.get("/trigger-exception-b")
async def trigger_exception_b():
    raise CustomExceptionB("Resource not found with custom exception B")
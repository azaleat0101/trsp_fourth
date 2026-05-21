from fastapi import FastAPI
from app.database import engine, Base
from app.routers import products, error_handling, users
from app.exceptions import CustomExceptionA, CustomExceptionB
from app.schemas import ErrorResponse
from fastapi.responses import JSONResponse
from fastapi import Request

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Control Work 4 API")

# Global exception handlers
@app.exception_handler(CustomExceptionA)
async def global_custom_exception_a_handler(request: Request, exc: CustomExceptionA):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status_code=exc.status_code,
            message=exc.message,
            error_type="CustomExceptionA"
        ).model_dump()
    )

@app.exception_handler(CustomExceptionB)
async def global_custom_exception_b_handler(request: Request, exc: CustomExceptionB):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            status_code=exc.status_code,
            message=exc.message,
            error_type="CustomExceptionB"
        ).model_dump()
    )

app.include_router(products.router)
app.include_router(error_handling.router)
app.include_router(users.router)

@app.get("/")
async def root():
    return {"message": "Control Work 4 API"}
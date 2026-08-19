from fastapi import FastAPI, Request, HTTPException
from src.utils.db import Base, engine
from src.tasks.router import task_router
from src.user.router import user_router
from fastapi.responses import JSONResponse
from src.utils.logger import logger
import time
import os
from fastapi.middleware.cors import CORSMiddleware

from fastapi.staticfiles import StaticFiles

from src.utils.settings import settings

Base.metadata.create_all(engine)                #this line shall create the tables according to the db models  automatically. or if any table exists already, its just skips that table creation
#on the basis of metadata, we can access the tables
#this line is usually avoided on production/when using alembic migrations because when we are testing & creating tables then it would create automatically.

app = FastAPI(title="My FastAPI Todo Application")

cors_origins = [
    origin.strip()
    for origin in settings.CORS_ORIGINS.split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("uploads", exist_ok=True)

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")         #fastapi doesn't automatically expose our uploads folder over HTTP, we need to mount it as static directory.

app.include_router(task_router)         #add the task_router in main file to integrate that route here
app.include_router(user_router)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    try:
        start_time = time.time()

        response = await call_next(request)     #it stops the execution here, go execute the entire application, come back when finished
                                                #here middleware paused & jumps to FASTApi app.
        #so now the response contains {status_code, body} when controller function executed

        duration = round(time.time() - start_time, 4)

        #request got from is_authenticated function sets from user return when executed
        user_id = getattr(request.state, "user_id", None)
        username = getattr(request.state, "username", None)
        log_message = getattr(request.state, "log_message", None)

        message = (
            "%s %s | status=%s | user_id=%s | username=%s | duration=%ss, detail=%s"
            % (
                request.method,
                request.url.path,
                response.status_code,
                user_id,
                username,
                duration,
                log_message
            )
        )
        if 100 <= response.status_code < 400:
            logger.info(message)

        return response
    except Exception:
        logger.exception(
            "%s %s | Unhandled Exception",
            request.method,
            request.url.path,
        )
        raise

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):

    #request got from is_authenticated function sets from user return when executed
    user_id = getattr(request.state, "user_id", None)
    username = getattr(request.state, "username", None)

    message = (
            "%s %s | status=%s | user_id=%s | username=%s | detail=%s"
            % (
                request.method,
                request.url.path,
                exc.status_code,
                user_id,
                username,
                exc.detail
            )
    )

    if 400 <= exc.status_code < 500:
        logger.warning(message)

    elif exc.status_code >= 500:
        logger.error(message)

    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):

    logger.warning(
        "%s %s | status=422 | validation_error=%s",
        request.method,
        request.url.path,
        exc.errors(),
    )

    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors()},
    )

# Flow for the code

# Request
#    ↓
# Middleware
#    ↓
# Router
#    ↓
# Dependencies (Depends)
#    ↓
# Controller
#    ↓
# Response
#    ↓
# Middleware (after call_next)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    errors = []

    for error in exc.errors():
        field = error["loc"][-1]

        if error["type"] == "missing":          #if there is a missing field
            errors.append({
                "field": field,
                "message": f"{field.capitalize()} is required"
            })
        else:
            errors.append({
                "field": field,
                "message": error["msg"]
            })

    return JSONResponse(
        status_code=422,
        content={"errors": errors},
    )
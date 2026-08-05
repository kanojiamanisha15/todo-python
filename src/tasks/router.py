from typing import List

from fastapi import APIRouter, Depends, status, Request, Form, UploadFile, File
from sqlalchemy.orm import Session

from src.tasks import controller
from src.tasks.models import TaskSchema, TaskApiResponseSchema, TaskListResponse
from src.user.database_models import UserModel
from src.utils.db import get_db
from src.utils.helpers import is_authenticated

task_router = APIRouter(prefix="/tasks")

#Form(...) in which ... denotes the form field as required

@task_router.post("/create", response_model=TaskApiResponseSchema, status_code=status.HTTP_201_CREATED)
async def create_task( request:Request, title: str = Form(...), description: str = Form(...), is_completed: bool = Form(False), files: list[UploadFile] | None = File(None),db:Session = Depends(get_db), user:UserModel = Depends(is_authenticated)):             #we can also write db:Session=Depends(get_db) directly into the router
    task = TaskSchema(title=title, description=description, is_completed=is_completed)
    return await controller.create_task(data=task, files=files, request=request, db=db, user=user)

@task_router.get("/", response_model=TaskListResponse, status_code=status.HTTP_200_OK)
def get_tasks(request:Request, page:int = 1, limit:int = 10, search:str | None = None, is_completed:bool | None = None, db:Session = Depends(get_db), user:UserModel = Depends(is_authenticated)):                 #we need to inject db.session which depends on get_db function, & need to create dependency on authentication which returns user:User of User model
    return controller.get_tasks(db, user, request, page, limit, search, is_completed)

@task_router.get("/{id}", response_model=TaskApiResponseSchema, status_code=status.HTTP_200_OK)
def get_task_id(id:int, request: Request, db:Session = Depends(get_db), user:UserModel = Depends(is_authenticated)):
    return controller.get_task_by_id(id, db, user, request)

@task_router.put("/{id}", response_model=TaskApiResponseSchema, status_code=status.HTTP_201_CREATED)
async def update_task(id:int, request:Request, title: str = Form(...), description: str = Form(...), is_completed: bool = Form(False), files: list[UploadFile] | None = File(None), db:Session = Depends(get_db), user:UserModel = Depends(is_authenticated)):
    task = TaskSchema(title=title, description=description, is_completed=is_completed)
    return await controller.update_task(id=id, data=task, files=files, db=db, user=user, request=request)

@task_router.delete("/{id}", response_model=None, status_code=status.HTTP_204_NO_CONTENT)
def delete_task(id:int, request: Request, db:Session = Depends(get_db), user:UserModel = Depends(is_authenticated)):
    return controller.delete_task(id, db, user, request)

@task_router.delete("/files/{file_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task_file(file_id:int, request:Request, db:Session = Depends(get_db), user:UserModel = Depends(is_authenticated)):
    return await controller.delete_task_file(file_id, db, user, request)

@task_router.get("/files/{file_id}", status_code=status.HTTP_200_OK)
async def get_task_file(file_id:int, request:Request, db:Session = Depends(get_db), user:UserModel = Depends(is_authenticated)):
    return await controller.get_task_file(file_id, db, user, request)
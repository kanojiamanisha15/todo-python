# Logics for all the api routers
from fastapi import HTTPException, status, Request, UploadFile
from sqlalchemy.orm import Session

from src.tasks.models import TaskSchema, TaskResponseSchema
from src.tasks.database_models import TaskModel
from src.user.database_models import UserModel

from src.utils.file_handler import save_files, validate_files, delete_files
from src.tasks.database_models import TaskFileModel
from pathlib import Path
from fastapi.responses import FileResponse
import math
from sqlalchemy import or_

#before calling every function, it executes & checks for dependency

async def create_task(data: TaskSchema, request: Request, files:list[UploadFile] | None, db:Session, user:UserModel):
    uploaded_files = []
    try:
        await validate_files(files)

        task = data.model_dump()               #model_dump converts the object to dict, but we need actual key value pairs so we use ** this
        task['user_id'] = user.id
        new_task = TaskModel(**task)
        db.add(new_task)

        db.flush()          #generates task.id without committing

        uploaded_files = await save_files(files)

        if uploaded_files:
            for file in uploaded_files:
                db.add(TaskFileModel(
                    task_id = new_task.id,
                    **file
                                    #not adding all the values, as our dictionary already have same keys
                ))
        db.commit()
        db.refresh(new_task, attribute_names=["files"])         #by adding attribute_names, it contains files also

    except Exception:
        db.rollback()

        #delete physical files if saved
        if uploaded_files:
            delete_files([file["file_path"] for file in uploaded_files])
        raise

    success_message = "Task created successfully"

    # Store for middleware logging
    request.state.log_message = success_message

    return {                                #returns 201 -created
        "message": success_message,
        "data": TaskResponseSchema.model_validate(new_task),
    }

def get_tasks(db:Session, user:UserModel, request:Request, page:int, limit:int, search:str | None, is_completed:bool | None):

    if page < 1:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Page must be greater than 0")

    if limit < 1:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Limit must be greater than 1")

    query = db.query(TaskModel).filter(TaskModel.user_id==user.id)

    if search:
        query = query.filter(or_(TaskModel.title.ilike(f"%{search}%"), TaskModel.description.ilike(f"%{search}%")))

    if is_completed is not None:
        query = query.filter(TaskModel.is_completed == is_completed)

    tasks  = query.offset((page-1)*limit).limit(limit).all()

    total_records = query.count()
    total_pages = math.ceil(total_records/limit) if total_records else 1
    has_next = page < total_pages
    has_prev = page > 1

    success_message = "Tasks fetched successfully"
    request.state.log_message = success_message

    return {
        "message": success_message,
        "data": [TaskResponseSchema.model_validate(task) for task in tasks],
        "pagination": {
            "current_page": page,
            "per_page": limit,
            "total_records": total_records,
            "total_pages": total_pages,
            "has_next": has_next,
            "has_prev": has_prev,
        }
    }

def get_task_by_id(id:int, db:Session, user:UserModel, request:Request):
    task = db.get(TaskModel, id)                #this function internally runs SELECT * FROM tasks WHERE id = 1, & it only works when the model searched by a primary key & dont have multiple tasks from a single ID.

    if not task or task.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You are not authorized to view this task")
        # raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    success_message = "Task fetched successfully"
    request.state.log_message = success_message

    return {
        "message": success_message,
        "data": TaskResponseSchema.model_validate(task),
    }

async def update_task(id:int, data:TaskSchema, files: list[UploadFile] | None, db:Session, user:UserModel, request:Request):

    task = db.get(TaskModel, id)

    if not task or task.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You are not authorized to update this task")

    uploaded_files = []

    try:
        #Validate the newly uploaded files before touching the DB
        await validate_files(files)
            # raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

        #Update the task fields
        for key, value in data.model_dump().items():            #model dump converts the pydantic object to pydantic dict, from which we can extract key & values by items(), because data we get is an object
            setattr(task, key, value)                #dynamically sets the attribute on sqlalchemy object
                                                        # and replaces the db_product values with incoming product value via setattr
        #Save uploaded files(if any)
        uploaded_files = await save_files(files)

        if uploaded_files:
            for file in uploaded_files:
                db.add(TaskFileModel(task_id = task.id, **file))

        db.commit()
        db.refresh(task, attribute_names=["files"])             #Refresh the task object above i.e. Task table, & reload files relationship

    except Exception:
        db.rollback()

        #Delete newly uploaded files
        if uploaded_files:
            delete_files([file["file_path"] for file in uploaded_files])
        raise

    success_message = "Task updated successfully"

    request.state.log_message = success_message

    return {
        "message": success_message,
        "data": TaskResponseSchema.model_validate(task),
    }

def delete_task(id:int, db:Session, user:UserModel, request:Request):
    task = db.get(TaskModel, id)

    if not task or task.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You are not authorized to delete this task")

    #collect the physical file paths
    file_paths = [file.file_path for file in task.files]

    #delete files from disk
    delete_files(file_paths)

    db.delete(task)
    db.commit()

    success_message = "Task deleted successfully"
    request.state.log_message = success_message

    return None

async def delete_task_file(file_id:int, db:Session, user:UserModel, request:Request):
    file = db.get(TaskFileModel, file_id)

    if not file:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")

    task = file.task            #file belongs to task & task belongs to user (SQLAlchemy simply loads the ""related task"" because we have added relationship in database models.py file)

    if task.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You are not authorized to delete this task")

    try:
        #Delete physical file
        disk_path = Path(file.file_path)           #Path converts the related file in the Path object so that check the file exists, read, delete from the hard drive
        delete_files([str(disk_path)])

        db.delete(file)
        db.commit()

    except Exception:
        db.rollback()
        raise

    request.state.log_message = "File deleted successfully"

    return None

async def get_task_file(file_id:int, db:Session, user:UserModel, request:Request):
    file = db.get(TaskFileModel, file_id)

    if not file:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")

    task = file.task
    if task.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You are not authorized to view this file")

    disk_path = Path(file.file_path)

    if not disk_path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found on disk")

    request.state.log_message = "File downloaded successfully"

    return FileResponse(path=disk_path, filename=file.original_name, media_type=file.file_type)
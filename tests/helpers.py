from fastapi import status

from src.tasks.database_models import TaskModel, TaskFileModel
from tests.constants.task import CREATE_TASK, UPDATE_TASK

def register_user(test_client, payload):
    response = test_client.post("user/register", json=payload)
    assert response.status_code == status.HTTP_201_CREATED
    return response.json()

def login_user(test_client, payload):
    response = test_client.post("user/login", json=payload)
    assert response.status_code == status.HTTP_200_OK
    return response.json()["token"]

def create_task(test_client, auth_headers=None, data=CREATE_TASK, files=None, expected_status=status.HTTP_201_CREATED):
    response = test_client.post("/tasks/create", data=data, headers=auth_headers, files=files)

    assert response.status_code == expected_status

    if response.status_code == status.HTTP_201_CREATED:
        return response.json()["data"]

    return response

def update_task(test_client, task_id, auth_headers=None, data=UPDATE_TASK, files=None, expected_status=status.HTTP_201_CREATED):
    response = test_client.put(f"/tasks/{task_id}", data=data, headers=auth_headers, files=files)

    assert response.status_code == expected_status

    if response.status_code == status.HTTP_201_CREATED:
        return response.json()["data"]

    return response

def get_db_task(db, task_id):
    return db.query(TaskModel).filter(TaskModel.id == task_id).first()

def get_db_tasks(db_session):
    return db_session.query(TaskModel).all()

def get_db_files(db, file_id):
    return db.query(TaskFileModel).filter(TaskFileModel.id == file_id).all()

def get_db_task_files(db, task_id):
    return db.query(TaskFileModel).filter(TaskFileModel.task_id == task_id).all()

def delete_files(test_client, file_id, auth_headers, expected_status=status.HTTP_204_NO_CONTENT):
    response = test_client.delete(f"/tasks/files/{file_id}", headers=auth_headers)
    assert response.status_code == expected_status
    return response

def get_tasks(test_client, auth_headers=None, params="", expected_status=status.HTTP_200_OK):
    response = test_client.get(f"/tasks/{params}", headers=auth_headers)

    assert response.status_code == expected_status

    if response.status_code == status.HTTP_200_OK:
        return response.json()["data"]
    return response

def delete_tasks(test_client, task_id, auth_headers=None, expected_status=status.HTTP_204_NO_CONTENT):
    response = test_client.delete(f"/tasks/{task_id}", headers=auth_headers)
    assert response.status_code == expected_status
    return response

def list_tasks(test_client, auth_headers=None, page=None, limit=None, search=None, is_completed=None, expected_status=status.HTTP_200_OK):
    params = {}
    if page is not None:
        params["page"] = page
    if limit is not None:
        params["limit"] = limit
    if search is not None:
        params["search"] = search
    if is_completed is not None:
        params["is_completed"] = is_completed

    response = test_client.get("/tasks", params=params, headers=auth_headers)

    assert response.status_code == expected_status

    if expected_status == status.HTTP_200_OK:
        return response.json()
    return response

def get_task(test_client, task_id, auth_headers=None, expected_status=status.HTTP_200_OK):
    response = test_client.get(f"/tasks/{task_id}", headers=auth_headers)
    assert response.status_code == expected_status

    if expected_status == status.HTTP_200_OK:
        return response.json()["data"]
    return response
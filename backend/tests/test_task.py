from src.tasks.database_models import TaskModel, TaskFileModel
from tests.constants.task import CREATE_TASK, CREATE_SECOND_TASK, UPDATE_TASK, CREATE_TASK_MISSING_TITLE, \
    CREATE_TASK_MISSING_DESCRIPTION, CREATE_TASK_MISSING_ISCOMPLETED, CREATE_TASK_INVALID_BOOLEAN, INVALID_TASK_ID, \
    INVALID_FILE_ID, INVALID_PAGE_NO
from fastapi import status
from pathlib import Path
import tempfile
from src.utils.settings import settings
from tests.helpers.task import create_task, update_task, delete_tasks, list_tasks, get_task
from tests.helpers.file import delete_files
from tests.helpers.database import get_db_task, get_db_tasks, get_db_files, get_db_task_files

def test_create_task(test_client, auth_headers, db_session):        #db_session is used only to verify database
    task=create_task(test_client, auth_headers, data=CREATE_TASK, files=None)

    assert task["title"]== CREATE_TASK["title"]
    assert task["description"]== CREATE_TASK["description"]
    assert task["is_completed"]== CREATE_TASK["is_completed"]

    assert "id" in task
    assert task["id"]>0

    assert "user_id" in task
    assert task["user_id"] > 0

    db_task = get_db_tasks(db_session, task["id"])

    assert db_task is not None

    assert db_task.title == CREATE_TASK["title"]
    assert db_task.description == CREATE_TASK["description"]
    assert db_task.is_completed == CREATE_TASK["is_completed"]

    # Verify ownership
    assert db_task.user_id == task["user_id"]

def test_get_all_tasks(test_client, auth_headers, db_session):
    create_task(test_client, auth_headers, data=CREATE_TASK)
    create_task(test_client, auth_headers, data=CREATE_SECOND_TASK)

    get_response = list_tasks(test_client, auth_headers)
    data = get_response["data"]

    assert isinstance(data, list)
    assert len(data) == 2

    titles = [task["title"] for task in data]
    assert CREATE_TASK["title"] in titles
    assert CREATE_SECOND_TASK["title"] in titles

    tasks = db_session.query(TaskModel).all()

    assert len(tasks) == 2

def test_get_task_by_id(test_client, auth_headers, db_session):
    task = create_task(test_client, auth_headers, data=CREATE_TASK)

    task_id = task["id"]            #this id is imp as extracted first and all id's are based on this.

    get_response = get_task(test_client, task_id, auth_headers)

    assert get_response["id"] == task_id
    assert get_response["title"] == CREATE_TASK["title"]
    assert get_response["description"] == CREATE_TASK["description"]
    assert get_response["is_completed"] == CREATE_TASK["is_completed"]

    db_task = get_db_task(db_session, task_id)

    assert db_task is not None
    assert db_task.id == task_id
    assert db_task.title == CREATE_TASK["title"]
    assert db_task.description == CREATE_TASK["description"]
    assert db_task.is_completed == CREATE_TASK["is_completed"]
    assert db_task.user_id == get_response["user_id"]

def test_update_task(test_client, auth_headers, db_session):
    create_response = create_task(test_client, auth_headers, data=CREATE_TASK)
    task_id = create_response["id"]

    task = update_task(test_client, task_id, auth_headers, data=UPDATE_TASK, expected_status=status.HTTP_201_CREATED)

    owner_id = task["user_id"]

    assert task["id"] == task_id
    assert task["title"] == UPDATE_TASK["title"]
    assert task["description"] == UPDATE_TASK["description"]
    assert task["is_completed"] == UPDATE_TASK["is_completed"]

    db_task = get_db_task(db_session, task_id)

    assert db_task is not None
    assert db_task.id == task_id
    assert db_task.title == UPDATE_TASK["title"]
    assert db_task.description == UPDATE_TASK["description"]
    assert db_task.is_completed == UPDATE_TASK["is_completed"]
    assert db_task.user_id == owner_id             #verify the db owner id & task response owner id

def test_delete_task(test_client, auth_headers, db_session):
    task = create_task(test_client, auth_headers, data=CREATE_TASK)
    task_id = task["id"]

    db_task = get_db_task(db_session, task_id)
    assert db_task is not None

    delete_tasks(test_client, task_id, auth_headers)

    db_no_task = get_db_task(db_session, task_id)
    assert db_session.query(TaskModel).count() == 0
    assert db_no_task is None

def test_create_task_unauthorized(test_client):
    create_task(test_client, data=CREATE_TASK, expected_status=status.HTTP_401_UNAUTHORIZED)

def test_get_tasks_unauthorized(test_client):
    list_tasks(test_client, expected_status=status.HTTP_401_UNAUTHORIZED)

def test_get_task_by_id_unauthorized(test_client):
    get_task(test_client, task_id=1, expected_status=status.HTTP_401_UNAUTHORIZED)

def test_update_task_unauthorized(test_client):
    update_task(test_client, 1, data=UPDATE_TASK, expected_status=status.HTTP_401_UNAUTHORIZED)

def test_delete_task_unauthorized(test_client):
    delete_tasks(test_client, 1, expected_status=status.HTTP_401_UNAUTHORIZED)

def test_get_task_not_found(test_client, auth_headers):
    get_task(test_client, task_id=INVALID_TASK_ID, auth_headers=auth_headers, expected_status=status.HTTP_403_FORBIDDEN)

def test_update_task_not_found(test_client, auth_headers):
    update_task(test_client, INVALID_TASK_ID, auth_headers, data=UPDATE_TASK, expected_status=status.HTTP_403_FORBIDDEN)

def test_delete_task_not_found(test_client, auth_headers):
    delete_tasks(test_client, INVALID_TASK_ID, auth_headers, expected_status=status.HTTP_403_FORBIDDEN)

def test_create_task_missing_title(test_client, auth_headers):
    response = create_task(test_client, auth_headers, data=CREATE_TASK_MISSING_TITLE, expected_status=status.HTTP_422_UNPROCESSABLE_CONTENT)
    body = response.json()
    assert body["errors"][0]["field"] == "title"
    assert body["errors"][0]["message"] == "Title is required"
    assert body["errors"][0]["message"] == "Title is required"

def test_create_task_missing_description(test_client, auth_headers):
    response = create_task(test_client, auth_headers, CREATE_TASK_MISSING_DESCRIPTION, expected_status=status.HTTP_422_UNPROCESSABLE_CONTENT)
    body = response.json()
    assert body["errors"][0]["field"] == "description"
    assert body["errors"][0]["message"] == "Description is required"

def test_create_task_missing_is_completed(test_client, auth_headers):
    task = create_task(test_client, auth_headers, data=CREATE_TASK_MISSING_ISCOMPLETED)
    assert task["title"] == CREATE_TASK_MISSING_ISCOMPLETED["title"]
    assert task["description"] == CREATE_TASK_MISSING_ISCOMPLETED["description"]
    assert task["is_completed"] == False                                                #is_completed is missing, still task is created because we have False by default

def test_create_task_empty_payload(test_client, auth_headers):
    response = create_task(test_client, auth_headers, data={}, expected_status=status.HTTP_422_UNPROCESSABLE_CONTENT)
    body = response.json()
    assert len(body["errors"]) == 2                 #there are 2 errors for title & description because is_completed is by default taking False

def test_create_task_invalid_boolean(test_client, auth_headers):
    response = create_task(test_client, auth_headers, data=CREATE_TASK_INVALID_BOOLEAN, expected_status=status.HTTP_422_UNPROCESSABLE_CONTENT)
    body = response.json()
    assert body["errors"][0]["field"] == "is_completed"

def test_other_user_cannot_view_task(test_client, auth_headers, second_auth_headers):
    # User 1 creates task
    task = create_task(test_client, auth_headers, CREATE_TASK)

    task_id = task["id"]

    # User 2 tries to access it
    get_task(test_client, task_id, second_auth_headers, expected_status=status.HTTP_403_FORBIDDEN)

def test_other_user_cannot_update_task(test_client, auth_headers, second_auth_headers):
    # User 1 creates task
    task = create_task(test_client, auth_headers, CREATE_TASK)
    task_id = task["id"]

    # User 2 tries to update it
    update_task(test_client, task_id, second_auth_headers, data=UPDATE_TASK, expected_status=status.HTTP_403_FORBIDDEN)

def test_other_user_cannot_delete_task(test_client, auth_headers, second_auth_headers):
    # User 1 creates task
    task = create_task(test_client, auth_headers, CREATE_TASK)
    task_id = task["id"]

    # User 2 tries to delete it
    delete_tasks(test_client, task_id, second_auth_headers, expected_status=status.HTTP_403_FORBIDDEN)

def test_get_all_tasks_empty(test_client, auth_headers, db_session):
    get_response = list_tasks(test_client, auth_headers)

    assert get_response["data"] == []

    tasks = get_db_tasks(db_session)
    assert len(tasks) == 0

def test_create_task_with_one_file(test_client, auth_headers, db_session, test_image):
    task = create_task(test_client, auth_headers, data=CREATE_TASK, files=[("files",("test.png", test_image, "image/png"))])

    uploaded = task["files"][0]

    assert uploaded["original_name"] == "test.png"
    assert uploaded["file_type"] == "image/png"
    assert uploaded["file_size"] > 0
    assert Path(uploaded["file_path"]).exists()

    db_files = get_db_task_files(db_session, task["id"])
    db_file = db_files[0]

    assert db_file is not None
    assert db_file.original_name == uploaded["original_name"]
    assert db_file.file_type == uploaded["file_type"]
    assert Path(db_file.file_path).exists()

def test_create_task_with_multiple_files(test_client, auth_headers, db_session, test_image, test_pdf):
    task = create_task(test_client, auth_headers, data=CREATE_TASK, files=[
        ("files", ("test.png", test_image, "image/png")),
        ("files", ("test.pdf", test_pdf, "application/pdf")),
    ])
    assert len(task["files"]) == 2

    db_files = get_db_task_files(db_session, task["id"])

    assert len(db_files) == 2

    for file in db_files:
        assert Path(file.file_path).exists()

def test_create_task_invalid_file(test_client, auth_headers, test_exe):
    create_task(test_client, auth_headers, data=CREATE_TASK, files=[("files", ("test.exe", test_exe, "application/octet-stream"))], expected_status=status.HTTP_400_BAD_REQUEST)

def test_update_task_invalid_file(test_client, auth_headers, test_exe):
    task = create_task(test_client, auth_headers, CREATE_TASK)
    task_id = task["id"]


    update_task(test_client, task_id, auth_headers, data=UPDATE_TASK, files=[("files", ("test.exe", test_exe, "application/octet-stream"))], expected_status=status.HTTP_400_BAD_REQUEST)

def test_get_tasks_pagination_first_page(test_client, auth_headers):
    for i in range(15):
        create_task(test_client, auth_headers, data=CREATE_TASK)

    response = list_tasks(test_client, auth_headers, page=1, limit=10)

    assert len(response["data"]) == 10

    pagination = response["pagination"]
    assert pagination["current_page"] == 1
    assert pagination["per_page"] == 10
    assert pagination["total_records"] == 15
    assert pagination["total_pages"] == 2
    assert pagination["has_next"] is True
    assert pagination["has_prev"] is False

def test_get_tasks_pagination_second_page(test_client, auth_headers):
    for i in range(15):
        create_task(test_client, auth_headers, data=CREATE_TASK)
    response = list_tasks(test_client, auth_headers, page=2, limit=10)

    assert len(response["data"]) == 5

    pagination = response["pagination"]
    assert pagination["current_page"] == 2
    assert pagination["per_page"] == 10
    assert pagination["total_records"] == 15
    assert pagination["total_pages"] == 2
    assert pagination["has_next"] is False
    assert pagination["has_prev"] is True

def test_get_tasks_invalid_page(test_client, auth_headers):
    response = list_tasks(test_client, auth_headers, page=0, limit=10, expected_status=status.HTTP_400_BAD_REQUEST)
    assert response.status_code == status.HTTP_400_BAD_REQUEST

def test_get_tasks_invalid_limit(test_client, auth_headers):
    response = list_tasks(test_client, auth_headers, page=1, limit=0, expected_status=status.HTTP_400_BAD_REQUEST)
    assert response.status_code == status.HTTP_400_BAD_REQUEST

def test_search_tasks_by_title(test_client, auth_headers):
    create_task(test_client, auth_headers, CREATE_TASK)
    create_task(test_client, auth_headers, CREATE_SECOND_TASK)

    response = list_tasks(test_client, auth_headers, search="FastAPI")

    assert len(response["data"]) == 1
    assert response["data"][0]["title"] == CREATE_SECOND_TASK["title"]

def test_search_tasks_by_description(test_client, auth_headers):
    create_task(test_client, auth_headers, CREATE_TASK)
    create_task(test_client, auth_headers, CREATE_SECOND_TASK)

    response = list_tasks(test_client, auth_headers, search="integration")

    assert len(response["data"]) == 1
    assert response["data"][0]["description"] == CREATE_SECOND_TASK["description"]

def test_search_and_pagination(test_client, auth_headers):
    for i in range(7):
        create_task(test_client, auth_headers, CREATE_TASK)
    for i in range(8):
        create_task(test_client, auth_headers, CREATE_SECOND_TASK)

    response = list_tasks(test_client, auth_headers, search="FastAPI", page=1, limit=3)

    assert len(response["data"]) == 3
    pagination = response["pagination"]
    assert pagination["current_page"] == 1
    assert pagination["per_page"] == 3
    assert pagination["total_records"] == 8
    assert pagination["total_pages"] == 3
    assert pagination["has_next"] is True
    assert pagination["has_prev"] is False

def test_search_tasks_not_found(test_client, auth_headers):
    create_task(test_client, auth_headers, CREATE_TASK)
    create_task(test_client, auth_headers, CREATE_SECOND_TASK)

    response = list_tasks(test_client, auth_headers, search="not-found")

    assert len(response["data"]) == 0
    assert response["pagination"]["total_records"] == 0

def test_search_tasks_completed_tasks(test_client, auth_headers):
    create_task(test_client, auth_headers, CREATE_TASK)
    create_task(test_client, auth_headers, CREATE_SECOND_TASK)

    response = list_tasks(test_client, auth_headers, is_completed="true")

    assert len(response["data"]) == 1
    assert response["data"][0]["title"] == CREATE_SECOND_TASK["title"]
    assert response["data"][0]["is_completed"] is True

def test_search_tasks_not_completed(test_client, auth_headers):
    create_task(test_client, auth_headers, CREATE_TASK)
    create_task(test_client, auth_headers, CREATE_SECOND_TASK)

    response = list_tasks(test_client, auth_headers, is_completed="false")

    assert len(response["data"]) == 1
    assert response["data"][0]["title"] == CREATE_TASK["title"]
    assert response["data"][0]["is_completed"] is False

def test_search_and_filter_tasks(test_client, auth_headers):
    create_task(test_client, auth_headers, CREATE_TASK)
    create_task(test_client, auth_headers, CREATE_SECOND_TASK)

    response = list_tasks(test_client, auth_headers, search="FastAPI", is_completed="true")
    assert len(response["data"]) == 1
    assert response["data"][0]["title"] == CREATE_SECOND_TASK["title"]
    assert response["data"][0]["is_completed"] is True

def test_create_task_large_file(test_client, auth_headers):
    with tempfile.NamedTemporaryFile(suffix=".txt") as file:            #tempfile is a built-in python module to create the temporary files & directories
        file.write(b"x" * (settings.MAX_FILE_SIZE + 1))                 #b"x" = 1 byte
        file.seek(0)                                                    #moves the pointer back to the beginning

        create_task(test_client, auth_headers, data=CREATE_TASK, files=[("files", ("large.txt", file, "text/plain"))], expected_status=status.HTTP_400_BAD_REQUEST)

def test_update_task_large_file(test_client, auth_headers):
    task = create_task(test_client, auth_headers, data=CREATE_TASK)
    task_id = task["id"]

    with tempfile.NamedTemporaryFile(suffix=".txt") as file:            #tempfile is a built-in python module to create the temporary files & directories
        file.write(b"x" * (settings.MAX_FILE_SIZE + 1))                 #b"x" = 1 byte
        file.seek(0)                                                    #moves the pointer back to the beginning

        update_task(test_client, task_id, auth_headers, data=CREATE_TASK, files=[("files", ("large.txt", file, "text/plain"))], expected_status=status.HTTP_400_BAD_REQUEST)

def test_delete_task_removes_physical_files(test_client, auth_headers, db_session, test_image):
    task = create_task(test_client, auth_headers, data=CREATE_TASK, files=[("files", ("test.png", test_image, "image/png"))])

    db_file = get_db_task_files(db_session, task["id"])
    file_path = Path(db_file[0].file_path)
    assert file_path.exists()

    delete_tasks(test_client, task["id"], auth_headers)

    assert not file_path.exists()

def test_delete_single_attachment(test_client, auth_headers, db_session, test_image):
    task = create_task(test_client, auth_headers, data=CREATE_TASK, files=[("files", ("test.png", test_image, "image/png"))])

    file_id = task["files"][0]["id"]
    db_file = get_db_files(db_session, file_id)

    file_path = Path(db_file[0].file_path)
    assert file_path.exists()
    assert len(db_file) > 0

    delete_files(test_client, file_id, auth_headers)

    assert not file_path.exists()           #check the physical file is deleted
    db_file_2 = get_db_files(db_session, file_id)        #don't use get, instead use full query as throws [] from caches
    assert len(db_file_2) == 0           #check the db records is also deleted

def test_update_task_with_new_files(test_client, auth_headers, db_session, test_image):             #update the task with multiple files test instead of one
    task = create_task(test_client, auth_headers, data=CREATE_TASK)


    update_response = update_task(test_client, task["id"], auth_headers, data=UPDATE_TASK, files=[("files", ("test.png", test_image, "image/png"))])
    assert len(update_response["files"]) == 1

    db_files = get_db_task_files(db_session, task["id"])

    assert len(db_files) == 1
    for file in db_files:
        assert Path(file.file_path).exists()

def test_update_task_with_multiple_files(test_client, auth_headers, db_session, test_image, test_pdf):
    task = create_task(test_client, auth_headers, data=CREATE_TASK)                     #create task with 0 file
    task_id = task["id"]

    update_response = update_task(test_client, task_id, auth_headers, data=UPDATE_TASK, files=[("files", ("test.png", test_image, "image/png")), ("files", ("test.pdf", test_pdf, "application/pdf"))])

    assert len(update_response["files"]) == 2              #api response verification
    names = [file["original_name"] for file in update_response["files"]]

    assert "test.png" in names
    assert "test.pdf" in names

    db_files = get_db_task_files(db_session, task["id"])            #db verification in task_files table

    assert len(db_files) == 2

    for file in db_files:                   #physical files exists verification
        assert Path(file.file_path).exists()


def test_other_user_cannot_delete_attachment(test_client, auth_headers, second_auth_headers, db_session, test_image):
    task = create_task(test_client, auth_headers, data=CREATE_TASK, files=[("files", ("test.png", test_image, "image/png"))])

    file_id = task["files"][0]["id"]

    delete_files(test_client, file_id, second_auth_headers, expected_status=status.HTTP_403_FORBIDDEN)

def test_download_attachment(test_client, auth_headers, test_image):
    task = create_task(test_client, auth_headers, data=CREATE_TASK, files=[("files", ("test.png", test_image, "image/png"))])

    file_id = task["files"][0]["id"]

    response = test_client.get(f"/tasks/files/{file_id}", headers=auth_headers)             #this response can't be converted to json() because it is a file response

    assert response.status_code == status.HTTP_200_OK
    assert response.headers["content-type"] == "image/png"

    content_disposition = response.headers["content-disposition"]           #FASTAPI generated automatically Content-Disposition in responses of FileResponse as {Content-Disposition: attachment; filename=test.png}

    assert "attachment" in content_disposition
    assert "test.png" in content_disposition

    assert response.content != b""

def test_other_user_cannot_download_attachment(test_client, auth_headers, second_auth_headers, test_image):
    task = create_task(test_client, auth_headers, data=CREATE_TASK, files=[("files", ("test.png", test_image, "image/png"))])

    file_id = task["files"][0]["id"]

    response = test_client.get(f"/tasks/files/{file_id}", headers=second_auth_headers)          #user 2 tries to download
    assert response.status_code == status.HTTP_403_FORBIDDEN

def test_download_file_not_found(test_client, auth_headers):
    response = test_client.get(f"/tasks/files/{INVALID_FILE_ID}", headers=auth_headers)

    assert response.status_code == status.HTTP_404_NOT_FOUND

def test_delete_file_not_found(test_client, auth_headers):
    delete_files(test_client, INVALID_FILE_ID, auth_headers, expected_status=status.HTTP_404_NOT_FOUND)

def test_get_tasks_default_pagination(test_client, auth_headers):
    for i in range(15):
        create_task(test_client, auth_headers, data=CREATE_TASK)

    response = list_tasks(test_client, auth_headers)

    assert len(response["data"]) == 10
    pagination = response["pagination"]
    assert pagination["total_records"] == 15
    assert pagination["current_page"] == 1
    assert pagination["per_page"] == 10
    assert pagination["total_pages"] == 2
    assert pagination["has_next"] is True
    assert pagination["has_prev"] is False

def test_get_task_invalid_page_no(test_client, auth_headers):
    for i in range(7):
        create_task(test_client, auth_headers, data=CREATE_TASK)

    response = list_tasks(test_client, auth_headers, page=INVALID_PAGE_NO)

    assert len(response["data"]) == 0
    pagination = response["pagination"]
    assert pagination["total_records"] == 7
    assert pagination["current_page"] == INVALID_PAGE_NO

def test_create_task_too_many_files(test_client, auth_headers, test_image, test_pdf):
        create_task(test_client, auth_headers, data=CREATE_TASK, files=[
                                    ("files", ("test.png", test_image, "image/png")),
                                    ("files", ("test.pdf", test_pdf, "image/png")),
                                    ("files", ("test.pdf", test_pdf, "image/png")),
                                    ("files", ("test.pdf", test_pdf, "image/png")),
                                    ("files", ("test.png", test_image, "image/png")),
                                    ("files", ("test.png", test_image, "image/png")),
                                ], expected_status=status.HTTP_400_BAD_REQUEST)

def test_update_task_too_many_files(test_client, auth_headers, test_image, test_pdf):
    task = create_task(test_client, auth_headers, data=CREATE_TASK)
    task_id = task["id"]

    update_task(test_client, task_id, auth_headers, data=UPDATE_TASK, files=[
                    ("files", ("test.png", test_image, "image/png")),
                    ("files", ("test.pdf", test_pdf, "image/png")),
                    ("files", ("test.pdf", test_pdf, "image/png")),
                    ("files", ("test.pdf", test_pdf, "image/png")),
                    ("files", ("test.png", test_image, "image/png")),
                    ("files", ("test.png", test_image, "image/png"))
                ], expected_status=status.HTTP_400_BAD_REQUEST)

def test_download_delete_files(test_client, auth_headers, test_image):
    task = create_task(test_client, auth_headers, data=CREATE_TASK, files=[("files", ("test.png", test_image, "image/png"))])

    file_id = task["files"][0]["id"]
    file_path = task["files"][0]["file_path"]

    delete_files(test_client, file_id, auth_headers)

    download_response = test_client.get(f"/tasks/files/{file_id}", headers=auth_headers)
    assert download_response.status_code == status.HTTP_404_NOT_FOUND
    assert not Path(file_path).exists()

def test_delete_file_twice(test_client, auth_headers, test_image):
    task = create_task(test_client, auth_headers, data=CREATE_TASK, files=[("files", ("test.png", test_image, "image/png"))])
    file_id = task["files"][0]["id"]

    delete_files(test_client, file_id, auth_headers)
    delete_files(test_client, file_id, auth_headers, expected_status=status.HTTP_404_NOT_FOUND)

def test_delete_task_twice(test_client, auth_headers):
    task = create_task(test_client, auth_headers, data=CREATE_TASK)

    task_id = task["id"]
    delete_tasks(test_client, task_id, auth_headers)
    delete_tasks(test_client, task_id, auth_headers, expected_status=status.HTTP_403_FORBIDDEN)

def test_update_task_already_have_files(test_client, auth_headers, test_pdf, test_image):
    task = create_task(test_client, auth_headers, data=CREATE_TASK, files=[("files", ("test.png", test_image, "image/png"))])

    task_id = task["id"]
    file1 = task["files"][0]

    update_response = update_task(test_client, task_id, auth_headers, data=UPDATE_TASK, files=[("files", ("test.pdf", test_pdf, "application/pdf"))])

    file2 = update_response["files"][1]

    assert Path(file1["file_path"]).exists()
    assert Path(file2["file_path"]).exists()
CREATE_TASK = {
    "title": "This is a title",
    "description": "This is a description!!",
    "is_completed": False,
}

CREATE_SECOND_TASK = {
    "title": "Learn FastAPI",
    "description": "Practice integration testing",
    "is_completed": True,
}

UPDATE_TASK = {
    "title": "Updated Task",
    "description": "Updated Description",
    "is_completed": True,
}

CREATE_TASK_MISSING_TITLE = {
    "description": "This is a description!!",
    "is_completed": False,
}

CREATE_TASK_MISSING_DESCRIPTION = {
    "title": "This is a title",
    "is_completed": False,
}

CREATE_TASK_MISSING_ISCOMPLETED = {
    "title": "This is a title",
    "description": "This is a description!!",
}

CREATE_TASK_INVALID_BOOLEAN = {
    "title": "This is a title",
    "description": "This is a description!!",
    "is_completed": "isCompleted",
}

INVALID_TASK_ID = 999999999

INVALID_FILE_ID = 999999999

INVALID_PAGE_NO = 999999999
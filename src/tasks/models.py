from pydantic import BaseModel, ConfigDict, Field


class TaskSchema(BaseModel):
    title: str
    description: str
    is_completed: bool = False

class TaskFileResponseSchema(BaseModel):
    id: int
    original_name: str
    stored_name: str
    file_path: str
    file_size: int
    file_type: str

    model_config = ConfigDict(from_attributes=True)

class TaskResponseSchema(BaseModel):
    id: int
    title: str
    description: str
    is_completed: bool
    user_id: int

    files: list[TaskFileResponseSchema] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)

class TaskApiResponseSchema(BaseModel):
    message: str
    data: TaskResponseSchema

class PaginationSchema(BaseModel):
    current_page: int
    per_page: int
    total_records: int
    total_pages: int
    has_next: bool
    has_prev: bool

class TaskListResponse(BaseModel):
    message: str
    data: list[TaskResponseSchema]
    pagination: PaginationSchema
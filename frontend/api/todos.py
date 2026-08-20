from api.client import api_client

def get_tasks(token:str|None=None, page:int=1, limit:int=10, search:str | None=None, is_completed:bool | None=None):
    params = {
        'page': page,
        'limit': limit,
    }

    if search:
        params['search'] = search

    if is_completed is not None:
        params['is_completed'] = is_completed

    return api_client.get(endpoint='/tasks', token=token, params=params)

def get_task_by_id(token:str, task_id:int):
    return api_client.get(endpoint=f'/tasks/{task_id}', token=token)

def create_task(token:str, title:str, description:str, is_completed:bool=False, files=None):

    data = {
        "title": title,
        "description": description,
        "is_completed": is_completed,
    }
    return api_client.post(endpoint='/tasks/create', data=data, token=token, files=files)

def update_task(task_id:int, token:str, title:str|None=None, description:str|None=None, is_completed:bool=False, files=None):
    data = {
        "title": title,
        "description": description,
        "is_completed": is_completed,
    }
    return api_client.put(endpoint=f'/tasks/{task_id}', data=data, token=token, files=files)

def delete_task(task_id:int, token:str|None=None) -> dict:
    return api_client.delete(endpoint=f'/tasks/{task_id}', token=token)

def delete_task_file(file_id:int, token:str):
    return api_client.delete(endpoint=f'/tasks/files/{file_id}', token=token)

def get_task_file(token:str|None=None, file_id:int|None=None):
    return api_client.get(endpoint=f'/tasks/files/{file_id}', token=token)
from src.tasks.database_models import TaskModel, TaskFileModel

def get_db_task(db, task_id):
    return db.query(TaskModel).filter(TaskModel.id == task_id).first()

def get_db_tasks(db_session):
    return db_session.query(TaskModel).all()

def get_db_files(db, file_id):
    return db.query(TaskFileModel).filter(TaskFileModel.id == file_id).all()

def get_db_task_files(db, task_id):
    return db.query(TaskFileModel).filter(TaskFileModel.task_id == task_id).all()
import os
import uuid

from fastapi import HTTPException, status, UploadFile
from pathlib import Path

from src.utils.settings import settings
import aiofiles

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".png",
    ".jpg",
    ".jpeg",
    ".doc",
    ".docx",
    ".txt",
    ".xlsx",
    ".csv"
}

# UPLOAD_ROOT = Path(settings.UPLOAD_DIR)                     #root directory where all uploaded files shall be stored
#
# UPLOAD_ROOT.mkdir(parents=True, exist_ok=True)              #creates uploads folder if it doesn't exist

def get_upload_root() -> Path:
    upload_root = Path(settings.UPLOAD_DIR)
    upload_root.mkdir(parents=True, exist_ok=True)
    return upload_root

def validate_file_count(files: list[UploadFile] | None):        #validate the no. of files uploaded
    if not files:
        return
    if len(files) > settings.MAX_FILES_PER_TASK:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=f"Maximum {settings.MAX_FILES_PER_TASK} files are allowed.")

def validate_extension(file: UploadFile):
    extension = Path(file.filename).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=f"{extension} files are not allowed.")

async def validate_file_size(file: UploadFile):         #validate files can read
    content = await file.read()
    if len(content) > settings.MAX_FILE_SIZE:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=f"{file.filename} exceeds the maximum size of {settings.MAX_FILE_SIZE} bytes.")

    await file.seek(0)

async def validate_files(files: list[UploadFile] | None):
    if not files:
        return
    validate_file_count(files)
    for file in files:
        validate_extension(file)
        await validate_file_size(file)

def generate_filename(filename: str) -> str:           #generated unique filename
    extension = Path(filename).suffix                  #this gives .pdf/.jpg extension
    return f"{uuid.uuid4()}{extension}"

async def save_file(file: UploadFile) -> dict:          #save single uploaded file
    stored_name  = generate_filename(file.filename)
    file_path = get_upload_root() / stored_name               #where you want to save file

    #async reading of uploaded file in chunks & saving to disk without blocking the event loop.
    #"wb", w-create/overwrite the file, b-used for images, pdf, videos etc
    #so this below line --open the destination file for writing.
    async with aiofiles.open(file_path, "wb") as out_file:                        #aiofiles handles the local disk files asyncio applications without blocking the mean thread
        while chunk:=await file.read(1024*1024):            #:=walrus operator  , both assigns & checks the value in one line,  reads the file only for 1MB (small portion) in a loop
            #without walrus operator
                # chunk = await file.read(1024 * 1024)
                # if not chunk:
                #     break
            await out_file.write(chunk)             #this loop works on chunks & stops when fully writes the file (eg. 2.3MB file, then 1MB, 1MB, .3MB)

    await file.seek(0)      #resets back the pointer back to the starting point of the file after it reaches the end of the file

    return {
        "original_name": file.filename,
        "stored_name": stored_name,
        "file_path": str(file_path),
        "file_size": file.size,
        "file_type": file.content_type
    }

async def save_files(files: list[UploadFile] | None):           #save multiple files
    if not files:
        return
    uploaded_files = []

    for file in files:
        metadata = await save_file(file)
        uploaded_files.append(metadata)

    return uploaded_files

def delete_files(file_paths: list[str]):
    for path in file_paths:
        disk_path = Path(path)
        if disk_path.exists():        #checks the file exists in uploads folder
            disk_path.unlink()           #deletes the file permanently
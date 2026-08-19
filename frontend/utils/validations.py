import re


def validate_required(value: str|None=None, field_name: str|None=None) -> str | None:
    if not value or not value.strip():
        return f"{field_name} is required."
    return None


def validate_length(value: str, field_name: str, min_length: int | None = None, max_length: int | None = None) -> str | None:
    if not value:
        return None

    length = len(value.strip())

    if min_length is not None and length < min_length:
        return f"{field_name} must be at least {min_length} characters."
    if max_length is not None and length > max_length:
        return f"{field_name} must not exceed {max_length} characters."
    return None


def validate_email(email: str|None=None) -> str | None:
    if not email or not email.strip():
        return "Email is required."

    email_pattern = (
        r"^[A-Za-z0-9._%+-]+@"
        r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
    )

    if not re.match(email_pattern, email.strip()):
        return "Please enter a valid email address."

    return None


def validate_password(password: str, min_length: int = 6) -> str | None:
    if not password:
        return "Password is required."

    if len(password) < min_length:
        return f"Password must be at least {min_length} characters."
    return None

def validate_task_title(title: str) -> str | None:
    error = validate_required(title, "Task title")
    if error:
        return error
    return validate_length(title, "Task title", min_length=1, max_length=255)

def validate_task_description(description: str) -> str | None:
    error = validate_required(description, "Task description")
    if error:
        return error
    return validate_length(description, "Task description", min_length=1, max_length=5000)
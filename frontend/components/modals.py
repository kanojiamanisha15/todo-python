import streamlit as st

from api.todos import create_task, update_task, delete_task, delete_task_file
from utils.errors import AuthenticationError, ValidationError, ApiError
from utils.session import get_token, handle_authentication_failure
from utils.task_stats import clear_task_stats_cache
from components.attachment_manager import get_uploaded_files, show_existing_attachments
from utils.validations import validate_task_title, validate_task_description


def show_add_todo_modal()->None:

    #display add todo form & create todo
    st.subheader("Create Todo")

    with st.form("add_todo_form"):
        title=st.text_input("Title", "Enter a title")
        description=st.text_area("Description", "Enter a description")
        is_completed = st.checkbox("Completed", value=False)
        uploaded_files = st.file_uploader("Attachments", accept_multiple_files=True)

        col1, col2, col3 = st.columns(3)

        with col1:
            submitted = st.form_submit_button("Create Todo", use_container_width=True)

        with col2:
            cancelled = st.form_submit_button("Cancel", use_container_width=True)

    if cancelled:
        st.session_state["show_add_todo"] = False
        st.rerun()

    if not submitted:
        return

    #Validations for frontend
    title_error = validate_task_title(title)

    if title_error:
        st.error(title_error)
        return

    description_error = validate_task_description(description,)

    if description_error:
        st.error(description_error)
        return

    token = get_token()
    if not token:
        st.error("Token is invalid")
        return

    #prepare files
    files = get_uploaded_files(uploaded_files)

    #Create todo
    try:
        with st.spinner("Creating todo..."):
            response = create_task(token=token, title=title.strip(), description=description.strip(), is_completed=is_completed, files=files)
        response_data = response.json()
        st.success(response_data.get("message", "Task created successfully."))
        clear_task_stats_cache()
        st.session_state["show_add_todo"] = False
        st.rerun()
    except AuthenticationError as e:
        handle_authentication_failure()
        st.error(e.message)
        st.rerun()
    except ValidationError as e:
        st.error(e.message)
        if e.detail:
            st.write(e.detail)
    except ApiError as e:
        st.error(e.message)
    except Exception as e:
        st.error(e)

def show_edit_todo_modal()->None:
    task = st.session_state.get("edit_task")
    if not task:
        return

    task_id = task.get("id")

    current_title = task.get("title", "")
    current_description = task.get("description", "")
    current_status = task.get("is_completed", False)
    existing_files = task.get("files", [])

    st.subheader(f"Edit Task")

    #existing attachments
    show_existing_attachments(existing_files)

    with st.form(f"edit_form_{task_id}"):
        title=st.text_input("Title", value=current_title, placeholder="Enter a title")
        description=st.text_area("Description", value=current_description, placeholder="Enter a description", height=150)
        is_completed = st.checkbox("Completed", value=current_status)

        st.markdown("**Add New Attachments**")

        uploaded_files = st.file_uploader("Add Attachments", accept_multiple_files=True, key=f"edit_files_{task_id}", help="Select files to add to this task")

        col1, col2 = st.columns(2)

        with col1:
            submitted = st.form_submit_button("Update Task", use_container_width=True, type="primary")

        with col2:
            cancelled = st.form_submit_button("Cancel", use_container_width=True)

        if cancelled:
            st.session_state.pop("edit_task_id", None)
            st.session_state.pop("edit_task", None)
            st.rerun()

        if not submitted:
            return

        #Validations
        title_error = validate_task_title(title)

        if title_error:
            st.error(title_error)
            return

        description_error = validate_task_description(description)

        if description_error:
            st.error(description_error)
            return

        token = get_token()
        if not token:
            st.error("Token is invalid")
            return

        #prepare files
        files = get_uploaded_files(uploaded_files)

        #update todo
        try:
            with st.spinner("Updating Todo..."):
                response = update_task(task_id=task_id, token=token, title=title, description=description, is_completed=is_completed, files=files)
                response_data = response.json()
                st.success(response_data.get("message", "Task updated successfully."))
                clear_task_stats_cache()
                st.session_state.pop("edit_task_id", None)
                st.session_state.pop("edit_task", None)
                st.rerun()
        except AuthenticationError as error:
            handle_authentication_failure()
            st.warning(error.message)
            st.rerun()
        except ValidationError as error:
            st.error(error.message)
            if error.detail:
                st.write(error.detail)
        except ApiError as error:
            st.error(error.message)
        except Exception as e:
            st.error(e)

def show_delete_todo_modal() -> None:           #by default this function returns None
    task_id = st.session_state.get("delete_task_id")
    if not task_id:
        return

    st.subheader(f"Delete Task {task_id}")
    st.warning(f"Are you sure you want to delete this task? #{task_id}")
    st.write("This action cannot be undone.")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Cancel", key=f"cancel_delete_{task_id}", use_container_width=True):
            st.session_state.pop("delete_task_id", None)
            st.rerun()
    with col2:
        if st.button("Delete", key=f"confirm_delete_{task_id}", use_container_width=True):
            token = get_token()
            if not token:
                st.error("Token is invalid")
                return
            try:
                with st.spinner("Deleting Task..."):
                    response = delete_task(task_id=task_id, token=token)
                    clear_task_stats_cache()
                    st.session_state.pop("delete_task_id", None)
                    st.success("Task deleted successfully.")
                    st.rerun()
            except AuthenticationError as error:
                handle_authentication_failure()
                st.warning(error.message)
                st.rerun()
            except ApiError as error:
                st.error(error.message)
            except Exception as e:
                st.error(e)

def show_delete_file_modal() -> None:
    file_id = st.session_state.get("delete_file_id")
    file_name = st.session_state.get("delete_file_name")

    if not file_id:
        return

    st.subheader(f"Delete File {file_name}")
    st.warning(f"Are you sure you want to delete this file? #{file_name}")
    st.write("This action cannot be undone.")

    col1, col2 = st.columns(2)
    with col1:                          #cancel button
        if st.button("Cancel", key=f"cancel_delete_file_{file_id}", use_container_width=True):
            st.session_state.pop("delete_file_id", None)
            st.session_state.pop("delete_file_name", None)
            st.rerun()

    with col2:                          #delete button
        if st.button("Delete", key=f"confirm_delete_{file_id}", type="primary", use_container_width=True):
            token = get_token()
            if not token:
                st.error("Token is invalid")
                return
            try:
                with st.spinner("Deleting File..."):
                    response = delete_task_file(file_id=file_id, token=token)
                    st.success("File deleted successfully.")
                    st.session_state.pop("delete_file_id", None)
                    st.session_state.pop("delete_file_name", None)
                    st.rerun()
            except AuthenticationError as error:
                handle_authentication_failure()
                st.error(error.message)
                st.rerun()
            except ApiError as error:
                st.error(error.message)
            except Exception as e:
                st.error(e)
import streamlit as st

from api.todos import create_task, update_task, delete_task, delete_task_file
from utils.errors import AuthenticationError, ValidationError, ApiError
from utils.session import get_token, handle_authentication_failure
from utils.task_stats import clear_task_stats_cache
from components.attachment_manager import (
    get_uploaded_files,
    show_existing_attachments,
)
from utils.validations import validate_task_title, validate_task_description


def show_task_modals():

    if st.session_state.get("show_add_task_modal"):
        show_add_todo_modal()

    elif st.session_state.get("show_edit_task_modal"):
        show_edit_todo_modal()

    elif st.session_state.get("show_delete_task_modal"):
        show_delete_todo_modal()


# ============================================================
# CREATE TODO MODAL
# ============================================================

@st.dialog("Create Todo")
def show_add_todo_modal() -> None:

    st.subheader("Create Todo")

    with st.form("add_todo_form"):

        title = st.text_input(
            "Title",
            placeholder="Enter a title",
        )

        description = st.text_area(
            "Description",
            placeholder="Enter a description",
        )

        is_completed = st.checkbox(
            "Completed",
            value=False,
        )

        uploaded_files = st.file_uploader(
            "Attachments",
            accept_multiple_files=True,
        )

        col1, col2 = st.columns(2)

        with col1:
            submitted = st.form_submit_button(
                "Create Todo",
                use_container_width=True,
                type="primary",
            )

        with col2:
            cancelled = st.form_submit_button(
                "Cancel",
                use_container_width=True,
            )

    if cancelled:
        st.session_state["show_add_task_modal"] = False
        st.rerun()

    if not submitted:
        return

    # --------------------------------------------------------
    # Validation
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # Prepare files
    # --------------------------------------------------------

    files = get_uploaded_files(uploaded_files)

    # --------------------------------------------------------
    # Create todo
    # --------------------------------------------------------

    try:

        with st.spinner("Creating todo..."):

            response = create_task(
                token=token,
                title=title.strip(),
                description=description.strip(),
                is_completed=is_completed,
                files=files,
            )

        response_data = response.json()

        st.success(
            response_data.get(
                "message",
                "Task created successfully.",
            )
        )

        clear_task_stats_cache()

        st.session_state["show_add_task_modal"] = False

        st.rerun()

    except AuthenticationError as error:

        handle_authentication_failure()
        st.error(error.message)
        st.rerun()

    except ValidationError as error:

        st.error(error.message)

        if error.detail:
            st.write(error.detail)

    except ApiError as error:

        st.error(error.message)

    except Exception as error:

        st.error(error)


# ============================================================
# EDIT TODO MODAL
# ============================================================

@st.dialog("Edit Task")
def show_edit_todo_modal() -> None:

    task = st.session_state.get("edit_task")

    if not task:
        return

    task_id = task.get("id")

    current_title = task.get("title", "")
    current_description = task.get("description", "")
    current_status = task.get("is_completed", False)
    existing_files = task.get("files", [])

    st.subheader("Edit Task")

    # ========================================================
    # EXISTING ATTACHMENTS
    # ========================================================

    if existing_files:

        st.markdown("### Attachments")

        for file in existing_files:

            file_id = file.get("id")

            file_name = file.get(
                "original_name",
                "Unknown file",
            )

            file_size = file.get(
                "file_size",
                "",
            )

            # ------------------------------------------------
            # Attachment row
            # ------------------------------------------------

            col1, col2 = st.columns(
                [5, 1],
                vertical_alignment="center",
            )

            with col1:

                attachment_text = f"📎 {file_name}"

                if file_size:
                    attachment_text += f" ({file_size})"

                st.write(attachment_text)

            with col2:

                if st.button(
                    "Delete",
                    key=f"delete_file_{task_id}_{file_id}",
                    use_container_width=True,
                ):

                    st.session_state[
                        "confirm_delete_file_id"
                    ] = file_id

                    st.rerun()

            # =================================================
            # DELETE ATTACHMENT CONFIRMATION
            # =================================================
            #
            # IMPORTANT:
            # This is NOT a dialog.
            #
            # It is rendered directly underneath the
            # attachment inside the Edit Task dialog.
            #
            # =================================================

            if (
                st.session_state.get(
                    "confirm_delete_file_id"
                )
                == file_id
            ):

                st.warning(
                    f"Delete **{file_name}**?"
                )

                st.caption(
                    "This attachment will be permanently deleted. "
                    "This action cannot be undone."
                )

                confirm_col, cancel_col = st.columns(2)

                with confirm_col:

                    if st.button(
                        "Delete permanently",
                        key=f"confirm_delete_file_{task_id}_{file_id}",
                        type="primary",
                        use_container_width=True,
                    ):

                        delete_file_from_task(
                            file_id=file_id,
                        )

                with cancel_col:

                    if st.button(
                        "Cancel",
                        key=f"cancel_delete_file_{task_id}_{file_id}",
                        use_container_width=True,
                    ):

                        st.session_state.pop(
                            "confirm_delete_file_id",
                            None,
                        )

                        st.rerun()

    else:

        st.caption("No attachments")

    # ========================================================
    # EDIT FORM
    # ========================================================

    with st.form(f"edit_form_{task_id}"):

        title = st.text_input(
            "Title",
            value=current_title,
            placeholder="Enter a title",
        )

        description = st.text_area(
            "Description",
            value=current_description,
            placeholder="Enter a description",
            height=150,
        )

        is_completed = st.checkbox(
            "Completed",
            value=current_status,
        )

        st.markdown("**Add New Attachments**")

        uploaded_files = st.file_uploader(
            "Add Attachments",
            accept_multiple_files=True,
            key=f"edit_files_{task_id}",
            help="Select files to add to this task",
        )

        col1, col2 = st.columns(2)

        with col1:

            submitted = st.form_submit_button(
                "Update Task",
                use_container_width=True,
                type="primary",
            )

        with col2:

            cancelled = st.form_submit_button(
                "Cancel",
                use_container_width=True,
            )

    # ========================================================
    # CANCEL EDIT
    # ========================================================

    if cancelled:

        st.session_state.pop(
            "edit_task_id",
            None,
        )

        st.session_state.pop(
            "edit_task",
            None,
        )

        st.session_state.pop(
            "confirm_delete_file_id",
            None,
        )

        st.session_state["show_edit_task_modal"] = False

        st.rerun()

    if not submitted:
        return

    # ========================================================
    # VALIDATION
    # ========================================================

    title_error = validate_task_title(title)

    if title_error:
        st.error(title_error)
        return

    description_error = validate_task_description(
        description
    )

    if description_error:
        st.error(description_error)
        return

    token = get_token()

    if not token:
        st.error("Token is invalid")
        return

    # ========================================================
    # PREPARE FILES
    # ========================================================

    files = get_uploaded_files(
        uploaded_files
    )

    # ========================================================
    # UPDATE TODO
    # ========================================================

    try:

        with st.spinner("Updating Todo..."):

            response = update_task(
                task_id=task_id,
                token=token,
                title=title.strip(),
                description=description.strip(),
                is_completed=is_completed,
                files=files,
            )

        response_data = response.json()

        st.success(
            response_data.get(
                "message",
                "Task updated successfully.",
            )
        )

        clear_task_stats_cache()

        st.session_state.pop(
            "edit_task_id",
            None,
        )

        st.session_state.pop(
            "edit_task",
            None,
        )

        st.session_state.pop(
            "confirm_delete_file_id",
            None,
        )

        st.session_state["show_edit_task_modal"] = False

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

    except Exception as error:

        st.error(error)


# ============================================================
# DELETE ATTACHMENT
# ============================================================

def delete_file_from_task(file_id) -> None:
    """
    Delete an attachment while staying inside the Edit Task
    dialog.
    """

    token = get_token()

    if not token:

        st.error("Token is invalid")
        return

    try:

        with st.spinner("Deleting attachment..."):

            response = delete_task_file(
                file_id=file_id,
                token=token,
            )

        # ----------------------------------------------------
        # Remove confirmation state
        # ----------------------------------------------------

        st.session_state.pop(
            "confirm_delete_file_id",
            None,
        )

        # ----------------------------------------------------
        # Update the task's files locally
        # ----------------------------------------------------

        task = st.session_state.get(
            "edit_task"
        )

        if task:

            existing_files = task.get(
                "files",
                [],
            )

            task["files"] = [
                file
                for file in existing_files
                if file.get("id") != file_id
            ]

            st.session_state["edit_task"] = task

        st.success(
            "Attachment deleted successfully."
        )

        st.rerun()

    except AuthenticationError as error:

        handle_authentication_failure()
        st.error(error.message)
        st.rerun()

    except ApiError as error:

        st.error(error.message)

    except Exception as error:

        st.error(error)


# ============================================================
# DELETE TODO MODAL
# ============================================================

@st.dialog("Delete Task")
def show_delete_todo_modal() -> None:

    task_id = st.session_state.get(
        "delete_task_id"
    )

    if not task_id:
        return

    st.subheader(
        f"Delete Task {task_id}"
    )

    st.warning(
        f"Are you sure you want to delete this task? #{task_id}"
    )

    st.write(
        "This action cannot be undone."
    )

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "Cancel",
            key=f"cancel_delete_{task_id}",
            use_container_width=True,
        ):

            st.session_state.pop(
                "delete_task_id",
                None,
            )

            st.session_state[
                "show_delete_task_modal"
            ] = False

            st.rerun()

    with col2:

        if st.button(
            "Delete",
            key=f"confirm_delete_{task_id}",
            use_container_width=True,
            type="primary",
        ):

            token = get_token()

            if not token:

                st.error("Token is invalid")
                return

            try:

                with st.spinner(
                    "Deleting Task..."
                ):

                    delete_task(
                        task_id=task_id,
                        token=token,
                    )

                clear_task_stats_cache()

                st.session_state.pop(
                    "delete_task_id",
                    None,
                )

                st.session_state[
                    "show_delete_task_modal"
                ] = False

                st.success(
                    "Task deleted successfully."
                )

                st.rerun()

            except AuthenticationError as error:

                handle_authentication_failure()
                st.warning(error.message)
                st.rerun()

            except ApiError as error:

                st.error(error.message)

            except Exception as error:

                st.error(error)
import streamlit as st

from api.todos import get_task_file, update_task
from utils.errors import AuthenticationError, ApiError
from utils.session import get_token, handle_authentication_failure
from utils.task_stats import clear_task_stats_cache

def toggle_task_status(task:dict|None=None)->None:            #toggle the completion status
    task_id = task.get('id', None)
    title = task.get('title', "")
    description = task.get('description', "")
    current_status = task.get('is_completed', False)
    new_status = not current_status

    token = get_token()
    if not token:
        st.error("Invalid token")
        return

    try:
        with st.spinner("Updating task status..."):
            update_task(task_id, token=token, title=title, description=description, is_completed=new_status)
        clear_task_stats_cache()
        st.rerun()
    except AuthenticationError as e:
        handle_authentication_failure()
        st.warning(e.message)
        st.rerun()
    except ApiError as e:
        st.error(e.message)
        if e.detail:
            st.warning(e.detail)
    except Exception as e:
        st.error(e)

def show_attachment(file:dict|None)->None:
    file_id = file.get('id', None)
    file_name = file.get('original_name', 'Unknown file')
    file_size = file.get("file_size", 0)
    file_type = file.get("file_type", "application/octet-stream")

    col1, col2 = st.columns([4, 2], vertical_alignment="center",)
    with col1:
        st.write(f"📎 **{file_name}**")
        st.caption(f"{file_size} bytes • {file_type}")
    with col2:
        if st.button("⬇️ Download", key=f"download_file_{file_id}", use_container_width=True):
            token = get_token()
            if not token:
                st.error("Authentication token not found.")
                return
            try:
                with st.spinner("Downloading..."):
                    response = get_task_file(token, file_id)

                st.download_button(label="💾 Save File", data=response.content, file_name=file_name, mime=file_type, key=f"save_file_{file_id}", use_container_width=True,)
            except AuthenticationError:
                handle_authentication_failure()
                st.warning("Your session has expired. Please login again.")
                st.rerun()
            except ApiError as error:
                st.error(error.message)
            except Exception:
                st.error("Unable to download the file.")

def show_todo_card(task: dict) -> None:
    task_id = task.get('id')
    title = task.get('title', "")
    description = task.get('description', "")
    is_completed = task.get('is_completed', False)
    files = task.get('files', [])

    with st.container(border=True):
        title_col, status_col = st.columns([4, 1], vertical_alignment="center")
        with title_col:
            if is_completed:
                st.markdown(f"### ~~{title}~~")
            else:
                st.markdown(f"### {title}")
        with status_col:
            if is_completed:
                st.success(f"Completed")
            else:
                st.info(f"Pending")

        if description:
            st.write(description)

        #attachments
        if files:
            with st.expander(f"📎 Attachments ({len(files)})"):
                for file in files:
                    show_attachment(file=file)

        st.divider()

        status_col, edit_col, delete_col = st.columns(3)

        #toggle status
        with status_col:
            if is_completed:
                status_button_label = "↩️ Mark Pending"
            else:
                status_button_label = "✅ Mark Completed"
            if st.button(status_button_label, key=f"toggle_status_{task_id}", use_container_width=True):
                toggle_task_status(task)

        #edit
        with edit_col:
            if st.button("✏️ Edit", key=f"edit_task_{task_id}", use_container_width=True):
                st.session_state["edit_task_id"] = task_id
                st.session_state["edit_task"] = task
                st.session_state["show_edit_task_modal"] = True
                st.rerun()

        with delete_col:
            if st.button("🗑️ Delete", key=f"delete_task_{task_id}", use_container_width=True):
                st.session_state["delete_task_id"] = task_id
                st.session_state["show_delete_task_modal"] = True
                st.rerun()
from api.todos import get_tasks
from components.dashboard_header import show_dashboard_header
from components.dashboard_stats import show_dashboard_stats
from components.modals import show_add_todo_modal, show_edit_todo_modal, show_delete_todo_modal, show_delete_file_modal
from components.pagination import show_pagination
from components.task_filter import initialize_task_filter_state, get_task_filter_values, show_task_filters
from components.task_list import show_task_list
from utils.errors import AuthenticationError, ApiError
from utils.session import get_token, handle_authentication_failure
import streamlit as st
from components.todo_card import show_todo_card
from utils.task_stats import get_task_statistics

def initialize_todo_page_state():
    initialize_task_filter_state()
    if "todo_limit" not in st.session_state:
        st.session_state["todo_limit"] = 10
    if "show_add_todo" not in st.session_state:
        st.session_state["show_add_todo"] = False

def show_task_modals():
    if st.session_state.get("show_add_todo", False):
        with st.container(border=True):
            show_add_todo_modal()
        st.divider()
    if st.session_state.get("edit_task", False):
        with st.container(border=True):
            show_edit_todo_modal()
        st.divider()
    if st.session_state.get("delete_task_id", False):
        with st.container(border=True):
            show_delete_todo_modal()
        st.divider()
    if st.session_state.get("delete_file_id", False):
        with st.container(border=True):
            show_delete_file_modal()
        st.divider()

def load_dashboard_stats(token:str)->dict|None:
    try:
        return get_task_statistics(token=token)
    except AuthenticationError as e:
        handle_authentication_failure()
        st.warning("Authentication failed")
        st.rerun()
    except ApiError as e:
        st.error(e.message)
    except Exception as e:
        st.error(e)

def show_stats(token:str|None=None)->None:
    statistics = load_dashboard_stats(token)
    if not statistics:
        return

    show_dashboard_stats(
        total_tasks=statistics.get("total", 0),
        completed_tasks=statistics.get("completed", 0),
        pending_tasks=statistics.get("pending", 0),
    )

def load_tasks(token:str, search:str, is_completed:bool|None):
    try:
        with st.spinner("Loading tasks..."):
            response = get_tasks(token=token, page=st.session_state["todo_page"], limit=st.session_state["todo_limit"], search=search or None, is_completed=is_completed)
        return response
    except AuthenticationError as e:
        handle_authentication_failure()
        st.warning("Authentication failed")
        st.rerun()
    except ApiError as e:
        st.error(e.message)
        if e.detail:
            st.caption(str(e.detail))
        return None
    except Exception as e:
        st.error(e)
        return None

def show_tasks(token: str|None=None) -> None:
    search, status, is_completed = get_task_filter_values()

    response = load_tasks(token=token, search=search, is_completed=is_completed)
    if response is None:
        return

    response_data = response.json()

    tasks = response_data.get("data", [])

    pagination = response_data.get("pagination", {})

    show_task_list(tasks=tasks, search=search, status=status)

    if tasks:
        show_pagination(pagination=pagination)

def show_todos_page():
    token = get_token()

    if not token:
        st.error("Authentication token not found.")

    initialize_todo_page_state()
    show_dashboard_header()                 #header
    show_stats(token)                       #statistics
    st.divider()
    show_task_modals()                      #add/edit/delete task/delete file
    show_task_filters()                     #search & filters
    st.divider()
    show_tasks(token)
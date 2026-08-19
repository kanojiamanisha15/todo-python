#handle access_token, user info, authentication state, logout

import streamlit as st

ACCESS_TOKEN_KEY = "access_token"
AUTHENTICATION_KEY = "authenticated"
PAGE_KEY = "page"

def initialize_session()->None:             #initialize session state
    if ACCESS_TOKEN_KEY not in st.session_state:
        st.session_state[ACCESS_TOKEN_KEY] = None
    if AUTHENTICATION_KEY not in st.session_state:
        st.session_state[AUTHENTICATION_KEY] = False
    if PAGE_KEY not in st.session_state:
        st.session_state[PAGE_KEY] = "login"

def set_authenticated(token)->None:         #store token & mark user as authenticated
    st.session_state[ACCESS_TOKEN_KEY] = token
    st.session_state[AUTHENTICATION_KEY] = True
    st.session_state[PAGE_KEY] = "dashboard"

def get_token()->str | None:
    return st.session_state.get(ACCESS_TOKEN_KEY)

def is_authenticated()->bool:
    token = st.session_state.get(ACCESS_TOKEN_KEY)
    authenticated = st.session_state.get(AUTHENTICATION_KEY, False)
    return bool(token and authenticated)

def logout()->None:
    st.session_state[ACCESS_TOKEN_KEY] = None
    st.session_state[AUTHENTICATION_KEY] = False
    st.session_state[PAGE_KEY] = "login"

    keys_to_remove = [
        "todo_page",
        "todo_search",
        "todo_status",
        "todo_limit",
        "show_add_todo",
        "edit_task",
        "edit_task_id",
        "delete_task_id",
        "delete_file_id",
        "delete_file_name",
    ]

    for key in keys_to_remove:
        st.session_state.pop(key, None)

def handle_authentication_failure()->None:
    logout()
    keys_to_remove = [
        "todo_page",
        "todo_search",
        "todo_status",
        "todo_limit",
        "show_add_todo",
        "edit_task",
        "edit_task_id",
        "delete_task_id",
        "delete_file_id",
        "delete_file_name",
    ]
    for key in keys_to_remove:
        st.session_state.pop(key, None)
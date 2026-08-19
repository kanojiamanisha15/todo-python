import streamlit as st

def initialize_task_filter_state():
    if "todo_search" not in st.session_state:
        st.session_state["todo_search"] = ""
    if "todo_status" not in st.session_state:
        st.session_state["todo_status"] = "All"
    if "todo_page" not in st.session_state:
        st.session_state["todo_page"] = 1

def show_task_filters()->None:
    st.subheader("Find Tasks")
    search_col, status_col = st.columns([3, 1.5])
    with search_col:
        search = st.text_input("Search", value=st.session_state["todo_search"], placeholder="Search tasks...", label_visibility="collapsed")
    with status_col:
        status_filter = st.selectbox("Status", options=["All", "Pending", "Completed"], index=["All", "Pending", "Completed"].index(st.session_state["todo_status"]), label_visibility="collapsed")

    col1, col2 = st.columns([1, 5])
    with col1:
        search_button = st.button("🔍 Apply", use_container_width=True, type="primary")
    with col2:
        clear_button = st.button("Clear Filters", use_container_width=False)

    # apply search & filter
    if search_button:
        st.session_state["todo_search"] = search.strip()
        st.session_state["todo_status"] = status_filter

        # always returns to page 1 when filters and search changed
        st.session_state["todo_page"] = 1
        st.rerun()

    if clear_button:
        st.session_state["todo_search"] = ""
        st.session_state["todo_status"] = "All"
        st.session_state["todo_page"] = 1
        st.rerun()

def get_task_filter_values()->tuple[str, str, bool | None]:
    search = st.session_state.get("todo_search", "")
    status = st.session_state.get("todo_status", "All")
    is_completed = None

    if status == "Completed":
        is_completed = True
    if status == "Pending":
        is_completed = False

    return search, status, is_completed
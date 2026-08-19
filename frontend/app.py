import streamlit as st

from utils.session import (
    initialize_session,
    is_authenticated,
    logout,
)

from route_pages.login import show_login_page
from route_pages.todos import show_todos_page

st.set_page_config(
    page_title="Todo App",
    page_icon="✅",
    layout="wide",
)

initialize_session()

if "page" not in st.session_state:
    st.session_state["page"] = "login"

def show_auth_pages() -> None:
    if st.session_state["page"] == "register":
        from route_pages.register import show_register_page
        show_register_page()
        st.divider()
        if st.button(
            "Login",
            use_container_width=True,
        ):
            st.session_state["page"] = "login"
            st.rerun()

    else:
        show_login_page()
        st.divider()
        if st.button(
            "Register",
            use_container_width=True,
        ):
            st.session_state["page"] = "register"
            st.rerun()


def show_dashboard_page() -> None:
    show_todos_page()
    st.divider()
    if st.button(
        "Logout",
        use_container_width=False,
    ):
        logout()
        st.rerun()

def main() -> None:
    if is_authenticated():
        show_dashboard_page()
        return
    show_auth_pages()


if __name__ == "__main__":
    main()
import streamlit as st

def show_dashboard_header()->None:
    #display-title, description, add_todo_button
    col1, col2 = st.columns([4, 1], vertical_alignment="center")

    with col1:
        st.title("Todo Dashboard")
        st.caption("Manage your tasks")
    with col2:
        if st.button("+ Add Todo", use_container_width=True, type="primary"):
            st.session_state["show_add_todo"] = True
            st.rerun()
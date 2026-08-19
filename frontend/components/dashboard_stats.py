import streamlit as st

def show_dashboard_stats(total_tasks:int, completed_tasks:int, pending_tasks:int)->None:
    total_col, pending_col, completed_col = st.columns(3)
    with total_col:
        st.metric("Total Tasks", value=total_tasks)
    with pending_col:
        st.metric("Pending Tasks", value=pending_tasks)
    with completed_col:
        st.metric("Completed Tasks", value=completed_tasks)
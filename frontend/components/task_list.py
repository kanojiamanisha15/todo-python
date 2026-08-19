import streamlit as st
from components.todo_card import show_todo_card

def show_empty_task_state(search:str, status:str):
    st.markdown("""
        <div style="text-align: center; padding: 30px;">
            <h3>📋 No tasks found</h3>
        </div>
        """,unsafe_allow_html=True)

    if search:
        st.info(f"No task found for {search}")
    elif status!="All":
        st.info(f"No {status} task found")
    else:
        st.info(f"You don't have any tasks")

def show_task_list(tasks:list[dict], search:str, status:str)->None:
    if not tasks:
        show_empty_task_state(search, status)
        st.subheader("Your Tasks")
    for task in tasks:
        show_todo_card(task)
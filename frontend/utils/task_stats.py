from api.todos import get_tasks
import streamlit as st

@st.cache_data(ttl=30)          #for streamlit caching
def get_task_statistics(token:str|None=None)->dict:
    #fetch task counts
    total_response = get_tasks(token=token, page=1, limit=1)

    total_data = total_response.json()
    total = total_data.get('pagination', {}).get("total_records", 0)

    completed_response = get_tasks(token=token, page=1, limit=1, is_completed=True)
    completed_data = completed_response.json()
    completed = completed_data.get('pagination', {}).get('total_records', 0)

    pending_response = get_tasks(token=token, page=1, limit=1, is_completed=False)
    pending_data = pending_response.json()
    pending = pending_data.get('pagination', {}).get('total_records', 0)

    return {"total":total, "completed":completed, "pending":pending}

def clear_task_stats_cache()->None:         #cache clearing helper
    get_task_statistics.clear()
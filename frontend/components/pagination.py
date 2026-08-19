import streamlit as st

def show_pagination(pagination:dict)->None:
    if not pagination:
        return
    current_page = pagination.get('current_page', 1)
    total_pages = pagination.get('total_pages', 1)
    has_next = pagination.get('has_next', False)
    has_prev = pagination.get('has_prev', False)

    #don't show pages where there is only one page
    if total_pages<=1:
        return
    st.divider()

    col1, col2, col3 = st.columns([1, 2, 1])

    with col1:
        if has_prev:
            if st.button("← Previous", use_container_width=True):
                st.session_state["todo_page"]-=1
                st.rerun()

    with col2:
        st.markdown(f"<div style='text-align:center;'><b>Page {current_page}</b> of {total_pages}</div>", unsafe_allow_html=True)

    with col3:
        if has_next:
            if st.button("Next →", use_container_width=True):
                st.session_state["todo_page"]+=1
                st.rerun()
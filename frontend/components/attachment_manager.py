import streamlit as st

def show_existing_attachments(files:list[dict])->None:
    st.markdown("**Existing Attachments**")
    if not files:
        st.caption("No Attachments Found")
    for file in files:
        file_id = file.get("id")
        file_name = file.get("original_name")
        file_size = file.get("file_size", 0)
        file_type = file.get("file_type", "application/octet-stream")
        file_col, action_col = st.columns([5, 1])

        with file_col:
            st.write(f"📎 **{file_name}**")
            st.caption(f"{file_size} bytes • {file_type}")

        with action_col:
            if st.button( "🗑️", key=(f"edit_delete_file_{file_id}"), help=(f'Delete {file_name}'),use_container_width=True):
                st.session_state["delete_file_id"] = file_id
                st.session_state["delete_file_name"] = file_name
                st.rerun()

def get_uploaded_files(uploaded_files)->list:
    if not uploaded_files:
        return []
    files = []

    for uploaded_file in uploaded_files:
        files.append(("files", (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type or "application/octet-stream")))
    return files
import streamlit as st
import requests

from api.auth import register_user
from utils.errors import ValidationError, ApiError
from utils.validations import validate_required, validate_email, validate_password


def show_register_page()->None:
    st.title("Register")
    st.write("Create new account")

    with st.form("register_form"):
        name = st.text_input("Name")
        username = st.text_input("Username")
        email = st.text_input("Email")
        password = st.text_input("Password")

        submitted = st.form_submit_button("Register", use_container_width=True)

    if not submitted:
        return

    name_error = validate_required(name, "Name")
    username_error = validate_required(username, "Username")
    email_error = validate_email(email)
    password_error = validate_password(password)

    if name_error:
        st.error(name_error)
        return

    if username_error:
        st.error(username_error)
        return

    if email_error:
        st.error(email_error)
        return

    if password_error:
        st.error(password_error)
        return

    payload = {
        "name": name,
        "username": username,
        "email": email,
        "password": password,
    }

    try:
        with st.spinner("Registering in..."):
            response = register_user(payload)
            response_data = response.json()
            st.success(response_data.get("message", "Registered successfully"))
            st.info("You can now logged in with your credentials.")
            st.session_state["page"] = "login"
            st.rerun()
    except ValidationError as e:
        st.error(e.message)
    except ApiError as e:
        st.error(e.message)
    except Exception as e:
        st.error(e)
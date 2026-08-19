import streamlit as st

from api.auth import login_user
from utils import validations
from utils.errors import AuthenticationError, ValidationError, ApiError
from utils.session import set_authenticated
from utils.validations import validate_required, validate_password


def show_login_page() -> None:

    st.title("Login Page")
    st.write("Login to your Todo account.")
    with st.form("login_form"):

        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        submitted = st.form_submit_button("Login", use_container_width=True)

    if not submitted:
        return

    username_error = validate_required(username, "Username")
    if username_error:
        st.error(username_error)
        return

    password_error = validate_password(password)
    if password_error:
        st.error(password_error)
        return

    payload = {
        "username": username.strip(),
        "password": password,
    }

    try:

        with st.spinner("Logging in..."):
            response = login_user(payload)
            response_data = response.json()
            token = response_data.get("token")
            if not token:
                st.error("Login succeeded but no token was returned.")
                return

            set_authenticated(token)
            st.success(response_data.get("message", "Login successful"))
            st.rerun()

    except AuthenticationError as e:
        st.error(e.message)
    except ValidationError as e:
        st.error(e.message)
        if e.detail:
            st.write(e.detail)
    except ApiError as e:
        st.error(e.message)
    except Exception as e:
        st.error(e)
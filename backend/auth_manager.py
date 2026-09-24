import streamlit as st


ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "CareerMatch@2026"


def admin_login():

    st.sidebar.markdown("---")
    st.sidebar.subheader("🔐 Admin Login")

    username = st.sidebar.text_input("Username")
    password = st.sidebar.text_input(
        "Password",
        type="password"
    )

    if st.sidebar.button("Login"):

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:

            st.session_state.admin_logged_in = True
            st.sidebar.success("Login successful!")

        else:

            st.sidebar.error("Invalid username or password")

    return st.session_state.get("admin_logged_in", False)
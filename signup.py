import streamlit as st
from database import check_user  # Import function to check login

def login():
    st.title("Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        user = check_user(username, password)
        if user:
            st.success(f"Welcome, {username}!")
            st.session_state["logged_in"] = True  # Store login status
            st.session_state["username"] = username  # Store username
        else:
            st.error("Invalid username or password!")

if __name__ == "__main__":
    login()

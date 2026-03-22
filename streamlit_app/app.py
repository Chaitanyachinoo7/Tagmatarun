from __future__ import annotations

import os
from urllib.parse import quote

import httpx
import streamlit as st


API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000").rstrip("/")


def api_headers() -> dict[str, str]:
    token = st.session_state.get("token")
    if not token:
        return {}
    return {"Authorization": f"Bearer {token}"}


def set_token(token: str | None) -> None:
    if token:
        st.session_state["token"] = token
    else:
        st.session_state.pop("token", None)


def auth_panel() -> None:
    st.sidebar.header("Auth")
    if st.session_state.get("token"):
        st.sidebar.success("Logged in")
        if st.sidebar.button("Logout", use_container_width=True):
            set_token(None)
            st.rerun()
        return

    tab_login, tab_register = st.sidebar.tabs(["Login", "Register"])
    with tab_login:
        username = st.text_input("Username", key="login_user")
        password = st.text_input("Password", type="password", key="login_pass")
        if st.button("Login", use_container_width=True):
            r = httpx.post(
                f"{API_BASE_URL}/auth/login",
                json={"username": username, "password": password},
                timeout=15.0,
            )
            if r.status_code == 200:
                set_token(r.json()["access_token"])
                st.rerun()
            else:
                st.error(r.text)
    with tab_register:
        username = st.text_input("New username", key="reg_user")
        password = st.text_input("New password", type="password", key="reg_pass")
        if st.button("Register", use_container_width=True):
            r = httpx.post(
                f"{API_BASE_URL}/auth/register",
                json={"username": username, "password": password},
                timeout=15.0,
            )
            if r.status_code == 200:
                set_token(r.json()["access_token"])
                st.rerun()
            else:
                st.error(r.text)


def require_login() -> bool:
    if not st.session_state.get("token"):
        st.info("Login to use the app")
        return False
    return True


def local_media_tab() -> None:
    if not require_login():
        return
    st.subheader("Local media")
    r = httpx.get(f"{API_BASE_URL}/media/list", headers=api_headers(), timeout=15.0)
    if r.status_code != 200:
        st.error(r.text)
        return
    items = r.json().get("items", [])
    if not items:
        st.caption("No media found. Put files under MEDIA_DIR (default: ./media)")
        return
    choice = st.selectbox("Select a file", items)
    token = st.session_state.get("token")
    stream_url = f"{API_BASE_URL}/stream/local?path={quote(choice)}&token={quote(token)}"
    st.video(stream_url)
    st.code(stream_url, language="text")


def remote_url_tab() -> None:
    if not require_login():
        return
    st.subheader("Remote URL")
    url = st.text_input("Remote media URL (http/https)")
    if not url:
        return
    token = st.session_state.get("token")
    stream_url = f"{API_BASE_URL}/stream/remote?url={quote(url, safe='')}&token={quote(token)}"
    st.video(stream_url)
    st.code(stream_url, language="text")


def recommend_tab() -> None:
    if not require_login():
        return
    st.subheader("Recommendations")
    prompt = st.text_area("Describe what you want", height=120)
    if st.button("Recommend", use_container_width=True):
        r = httpx.post(
            f"{API_BASE_URL}/recommend",
            headers=api_headers(),
            json={"prompt": prompt},
            timeout=30.0,
        )
        if r.status_code == 200:
            items = r.json().get("items", [])
            for it in items:
                st.write(f"- {it}")
        else:
            st.error(r.text)


st.set_page_config(page_title="Movie Faster", layout="wide")
auth_panel()
st.title("Movie Faster")
tabs = st.tabs(["Local media", "Remote URL", "Recommendations"])
with tabs[0]:
    local_media_tab()
with tabs[1]:
    remote_url_tab()
with tabs[2]:
    recommend_tab()


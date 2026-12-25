import streamlit as st
import json
import os
import pandas as pd

USER_DB_FILE = "users_db.json"

st.set_page_config(page_title="Quản lý Tài khoản - MyWeather", page_icon="👤", layout="wide")

def load_users():
    if os.path.exists(USER_DB_FILE):
        with open(USER_DB_FILE, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return {}
    return {}

def save_users(users):
    with open(USER_DB_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=4)

if "logged_in_user" not in st.session_state:
    st.session_state["logged_in_user"] = None

st.title("👤 Quản lý Tài khoản & Thành phố quan tâm")
st.write("Đăng ký, đăng nhập tài khoản và quản lý danh sách các thành phố bạn đã lưu.")

users_db = load_users()

tab_login, tab_register, tab_cities = st.tabs(["🔑 Đăng nhập", "📝 Đăng ký", "⭐ Thành phố quan tâm"])

with tab_login:
    st.subheader("Đăng nhập hệ thống")
    if st.session_state["logged_in_user"]:
        st.success(f"Bạn đang đăng nhập với tài khoản: **{st.session_state['logged_in_user']}**")
        if st.button("Đăng xuất", key="logout_btn"):
            st.session_state["logged_in_user"] = None
            st.rerun()
    else:
        l_user = st.text_input("Tên đăng nhập", key="tab_l_user")
        l_pass = st.text_input("Mật khẩu", type="password", key="tab_l_pass")
        if st.button("Đăng nhập", key="btn_tab_login"):
            if l_user in users_db and users_db[l_user]["password"] == l_pass:
                st.session_state["logged_in_user"] = l_user
                st.success(f"Chào mừng {l_user}!")
                st.rerun()
            else:
                st.error("Sai tên đăng nhập hoặc mật khẩu.")

with tab_register:
    st.subheader("Tạo tài khoản mới")
    r_user = st.text_input("Tên đăng nhập mới", key="tab_r_user")
    r_pass = st.text_input("Mật khẩu", type="password", key="tab_r_pass")
    r_confirm = st.text_input("Xác nhận mật khẩu", type="password", key="tab_r_confirm")
    if st.button("Đăng ký", key="btn_tab_reg"):
        if r_pass != r_confirm:
            st.error("Mật khẩu xác nhận không khớp.")
        elif r_user in users_db:
            st.error("Tên đăng nhập đã tồn tại.")
        elif r_user and r_pass:
            users_db[r_user] = {"password": r_pass, "saved_cities": []}
            save_users(users_db)
            st.success("Đăng ký thành công! Hãy chuyển sang tab Đăng nhập.")
        else:
            st.warning("Vui lòng nhập đầy đủ thông tin.")

with tab_cities:
    st.subheader("Danh sách thành phố quan tâm")
    if not st.session_state["logged_in_user"]:
        st.info("Vui lòng đăng nhập để xem và quản lý danh sách các thành phố đã lưu.")
    else:
        user = st.session_state["logged_in_user"]
        saved_cities = users_db.get(user, {}).get("saved_cities", [])
        if saved_cities:
            records = []
            for idx, c in enumerate(saved_cities):
                if isinstance(c, dict):
                    records.append({
                        "STT": idx + 1,
                        "Thành phố": f"{c.get('city_name')} ({c.get('country')})",
                        "Tọa độ": f"({c.get('lat')}, {c.get('lon')})",
                        "Nhiệt độ (°C)": c.get("temp"),
                        "Độ ẩm (%)": c.get("humidity"),
                        "Gió (m/s)": c.get("wind_speed"),
                        "Mô tả": c.get("description"),
                        "Thời điểm lưu": c.get("saved_at")
                    })
                else:
                    records.append({
                        "STT": idx + 1,
                        "Thành phố": c,
                        "Tọa độ": "N/A",
                        "Nhiệt độ (°C)": "N/A",
                        "Độ ẩm (%)": "N/A",
                        "Gió (m/s)": "N/A",
                        "Mô tả": "N/A",
                        "Thời điểm lưu": "N/A"
                    })
            st.dataframe(pd.DataFrame(records), use_container_width=True, hide_index=True)
            
            # Xóa thành phố
            names = [f"{i+1}. {r['Thành phố']}" for i, r in enumerate(records)]
            col_sel, col_act = st.columns([3, 1])
            chosen = col_sel.selectbox("Chọn thành phố cần xóa:", names)
            if col_act.button("🗑️ Xóa"):
                idx_del = int(chosen.split(".")[0]) - 1
                users_db[user]["saved_cities"].pop(idx_del)
                save_users(users_db)
                st.success("Đã xóa!")
                st.rerun()
        else:
            st.info("Chưa có thành phố nào được lưu. Bạn hãy quay về trang chính MyWeather để tra cứu và lưu thành phố.")

import streamlit as st
import requests
import pandas as pd
import json
import os
from datetime import datetime

# Import các modules tự viết từ thư mục services và utils
from config import API_KEY as DEFAULT_API_KEY
from utils.validators import validate_coordinates
from services.geocode_api import reverse_geocode, direct_geocode
from services.weather_api import get_current_weather, get_air_pollution, get_forecast_weather

# --- CẤU HÌNH TRANG ---
st.set_page_config(
    page_title="MyWeather Application",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- QUẢN LÝ TÀI KHOẢN NGƯỜI DÙNG ---
USER_DB_FILE = "users_db.json"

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

# Khởi tạo các biến Session State để duy trì trạng thái ứng dụng
if "logged_in_user" not in st.session_state:
    st.session_state["logged_in_user"] = None
if "search_executed" not in st.session_state:
    st.session_state["search_executed"] = False
if "weather_data" not in st.session_state:
    st.session_state["weather_data"] = None
if "geocode_data" not in st.session_state:
    st.session_state["geocode_data"] = None
if "pollution_data" not in st.session_state:
    st.session_state["pollution_data"] = None
if "forecast_data" not in st.session_state:
    st.session_state["forecast_data"] = None
if "lat" not in st.session_state:
    st.session_state["lat"] = 21.0285
if "lon" not in st.session_state:
    st.session_state["lon"] = 105.8542

# --- SIDEBAR: CẤU HÌNH API KEY & XÁC THỰC TÀI KHOẢN ---
st.sidebar.title("⚙️ Cấu hình & Tài khoản")

# Nhập API Key: ưu tiên key người dùng nhập, nếu không có sẽ lấy từ file cấu hình / .env
api_key_input = st.sidebar.text_input(
    "🔑 OpenWeather API Key",
    value="",
    type="password",
    help="Nhập API Key cá nhân của bạn. Nếu để trống, hệ thống sẽ sử dụng key mặc định từ file cấu hình (nếu có)."
)
active_api_key = api_key_input.strip() if api_key_input.strip() else DEFAULT_API_KEY

if active_api_key:
    st.sidebar.success("✅ Đã sẵn sàng API Key")
else:
    st.sidebar.warning("⚠️ Chưa có API Key! Vui lòng nhập API Key để sử dụng.")

st.sidebar.markdown("---")
st.sidebar.subheader("👤 Quản lý tài khoản")
auth_mode = st.sidebar.radio("Chọn thao tác:", ["Đăng nhập", "Đăng ký"])
users_db = load_users()

if auth_mode == "Đăng ký":
    reg_user = st.sidebar.text_input("Tên đăng nhập mới", key="reg_user")
    reg_pass = st.sidebar.text_input("Mật khẩu mới", type="password", key="reg_pass")
    if st.sidebar.button("Đăng ký tài khoản"):
        if reg_user in users_db:
            st.sidebar.error("Tên đăng nhập đã tồn tại! Vui lòng chọn tên khác.")
        elif reg_user and reg_pass:
            users_db[reg_user] = {"password": reg_pass, "saved_cities": []}
            save_users(users_db)
            st.sidebar.success("🎉 Đăng ký thành công! Bạn có thể chuyển sang Đăng nhập.")
        else:
            st.sidebar.warning("Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu.")
else:
    login_user = st.sidebar.text_input("Tên đăng nhập", key="login_user")
    login_pass = st.sidebar.text_input("Mật khẩu", type="password", key="login_pass")
    if st.sidebar.button("Đăng nhập"):
        if login_user in users_db and users_db[login_user]["password"] == login_pass:
            st.session_state["logged_in_user"] = login_user
            st.sidebar.success(f"Chào mừng trở lại, **{login_user}**!")
            st.rerun()
        else:
            st.sidebar.error("Tên đăng nhập hoặc mật khẩu không chính xác.")

if st.session_state["logged_in_user"]:
    st.sidebar.info(f"Đang đăng nhập: **{st.session_state['logged_in_user']}**")
    if st.sidebar.button("Đăng xuất"):
        st.session_state["logged_in_user"] = None
        st.rerun()

# --- GIAO DIỆN CHÍNH ---
st.title("🌤️ MyWeather — Ứng dụng Tra cứu Thời tiết Toàn diện")
st.markdown("""
Ứng dụng cho phép tra cứu thời tiết, xác thực tọa độ bản đồ, phân tích chất lượng không khí, trực quan hóa lớp bản đồ vệ tinh, biểu đồ dự báo 5 ngày và lưu trữ danh sách thành phố theo tài khoản người dùng.
""")

# --- KHUNG NHẬP TỌA ĐỘ VỊ TRÍ ---
st.markdown("### 📍 Nhập tọa độ vị trí (từ Google Maps)")
col_lat, col_lon = st.columns(2)
lat_input = col_lat.text_input("Vĩ độ (Latitude)", str(st.session_state["lat"]))
lon_input = col_lon.text_input("Kinh độ (Longitude)", str(st.session_state["lon"]))

if st.button("🚀 Tra cứu thời tiết & Không khí"):
    if not api_key_input:
        st.error("Vui lòng nhập OpenWeather API Key ở thanh bên (Sidebar) trước khi tra cứu!")
    else:
        try:
            lat = float(lat_input)
            lon = float(lon_input)
            if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                raise ValueError()
        except ValueError:
            st.error("Tọa độ không hợp lệ! Vui lòng nhập định dạng số (Latitude: -90 đến 90, Longitude: -180 đến 180).")
            st.stop()

        with st.spinner("Đang truy vấn dữ liệu từ OpenWeather API..."):
            # 2. Gọi Reverse Geocoding API để xác định Tên thành phố & Mã Quốc gia ISO 3166-1 alpha-2
            geo_res = reverse_geocode(lat_input, lon_input, active_api_key)
            # 3. Gọi Current Weather API
            weather_res = get_current_weather(lat_input, lon_input, active_api_key)
            # 4. Gọi Air Pollution API
            pollution_res = get_air_pollution(lat_input, lon_input, active_api_key)
            # 5. Gọi 5-day / 3-hour Forecast API
            forecast_res = get_forecast_weather(lat_input, lon_input, active_api_key)

            st.session_state["geocode_data"] = geo_res
            st.session_state["weather_data"] = weather_res
            st.session_state["pollution_data"] = pollution_res
            st.session_state["forecast_data"] = forecast_res
            st.session_state["lat"] = lat_input
            st.session_state["lon"] = lon_input
            st.session_state["search_executed"] = True

# --- HIỂN THỊ KẾT QUẢ KHI ĐÃ CÓ DỮ LIỆU ---
if st.session_state["search_executed"] and st.session_state["weather_data"]:
    weather_data = st.session_state["weather_data"]
    geocode_data = st.session_state.get("geocode_data", {})
    pollution_data = st.session_state["pollution_data"]
    forecast_data = st.session_state["forecast_data"]
    lat = st.session_state["lat"]
    lon = st.session_state["lon"]

    if "error" in weather_data:
        st.error(f"❌ {weather_data['error']}")
    else:
        # Xác định tên thành phố và mã quốc gia (ưu tiên từ Geocoding API, dự phòng từ Weather API)
        if geocode_data and "error" not in geocode_data:
            city_name = geocode_data.get("city_name") or geocode_data.get("city_name_en")
            country_code = geocode_data.get("country", "")
        else:
            city_name = weather_data.get("name", "Khu vực không rõ tên")
            country_code = weather_data.get("sys", {}).get("country", "")

        city_id = weather_data.get("id", "")
        temp = weather_data.get("main", {}).get("temp")
        feels_like = weather_data.get("main", {}).get("feels_like")
        humidity = weather_data.get("main", {}).get("humidity")
        wind_speed = weather_data.get("wind", {}).get("speed")
        desc = weather_data.get("weather", [{}])[0].get("description", "")
        icon_code = weather_data.get("weather", [{}])[0].get("icon", "")

        st.markdown("---")
        # 1. THÔNG TIN ĐỊA DANH & THỜI TIẾT HIỆN TẠI (Yêu cầu 1 & Yêu cầu 2)
        st.subheader(f"📍 Thông tin vị trí: {city_name} — Quốc gia: `{country_code}` (Mã ISO 3166-1 alpha-2)")
        st.caption(f"Tọa độ địa lý: Vĩ độ **{lat}**, Kinh độ **{lon}**")

        # Nút lưu thành phố dành cho người dùng đã đăng nhập (Nâng cao 3)
        if st.session_state["logged_in_user"]:
            current_user = st.session_state["logged_in_user"]
            if st.button("⭐ Lưu thành phố này vào danh sách quan tâm"):
                users_db = load_users()
                if current_user in users_db:
                    saved_list = users_db[current_user].get("saved_cities", [])
                    new_entry = {
                        "city_name": city_name,
                        "country": country_code,
                        "lat": lat,
                        "lon": lon,
                        "temp": temp,
                        "humidity": humidity,
                        "wind_speed": wind_speed,
                        "description": desc.capitalize() if desc else "N/A",
                        "saved_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }

                    # Kiểm tra trùng lặp theo tọa độ
                    updated = False
                    for i, item in enumerate(saved_list):
                        if isinstance(item, dict) and item.get("lat") == lat and item.get("lon") == lon:
                            saved_list[i] = new_entry
                            updated = True
                            break

                    if not updated:
                        saved_list.append(new_entry)
                        st.success(f"✅ Đã thêm **{city_name} ({country_code})** vào danh sách quan tâm của bạn!")
                    else:
                        st.info(f"🔄 Đã cập nhật dữ liệu thời tiết mới nhất cho **{city_name} ({country_code})**!")

                    users_db[current_user]["saved_cities"] = saved_list
                    save_users(users_db)
        else:
            st.info("💡 Bạn có thể **Đăng nhập** ở thanh bên để lưu các địa điểm quan tâm.")

        # Các chỉ số thời tiết hiện tại
        col_w1, col_w2, col_w3, col_w4 = st.columns(4)
        col_w1.metric("🌡️ Nhiệt độ", f"{temp} °C" if temp is not None else "N/A", f"Cảm giác như {feels_like}°C" if feels_like else None)
        col_w2.metric("💧 Độ ẩm", f"{humidity} %" if humidity is not None else "N/A")
        col_w3.metric("💨 Tốc độ gió", f"{wind_speed} m/s" if wind_speed is not None else "N/A")
        col_w4.metric("☁️ Trạng thái", desc.capitalize() if desc else "N/A")

        # 2. CHẤT LƯỢNG KHÔNG KHÍ (Yêu cầu 4)
        if pollution_data and "error" not in pollution_data and "list" in pollution_data:
            st.markdown("---")
            st.subheader("🍃 Chỉ số Chất lượng Không khí (Air Pollution)")
            aqi = pollution_data["list"][0]["main"]["aqi"]
            components_aqi = pollution_data["list"][0]["components"]

            aqi_levels = {
                1: ("1 - Rất tốt (Good)", "#00E400"),
                2: ("2 - Khá (Fair)", "#FFFF00"),
                3: ("3 - Trung bình (Moderate)", "#FF7E00"),
                4: ("4 - Kém (Poor)", "#FF0000"),
                5: ("5 - Rất nguy hại (Very Poor)", "#7E0023")
            }
            label, color = aqi_levels.get(aqi, ("Không rõ", "#888888"))
            st.markdown(f"**Chỉ số AQI (Air Quality Index):** :blue[{label}]")

            st.caption("Nồng độ các chất ô nhiễm chính (**µg/m³**):")
            p1, p2, p3, p4, p5, p6 = st.columns(6)
            p1.metric("PM2.5", f"{components_aqi.get('pm2_5', 0)}")
            p2.metric("PM10", f"{components_aqi.get('pm10', 0)}")
            p3.metric("CO", f"{components_aqi.get('co', 0)}")
            p4.metric("NO2", f"{components_aqi.get('no2', 0)}")
            p5.metric("O3", f"{components_aqi.get('o3', 0)}")
            p6.metric("SO2", f"{components_aqi.get('so2', 0)}")

        # 3. BẢN ĐỒ THỜI TIẾT CÓ LỚP DỮ LIỆU (Yêu cầu 3)
        st.markdown("---")
        st.subheader("🗺️ Bản đồ thời tiết trực quan (OpenWeather Map Layers)")
        layer_options = {
            "🌡️ Lớp Nhiệt độ (Temperature)": "temp_new",
            "💨 Lớp Tốc độ gió (Wind Speed)": "wind_new",
            "☁️ Lớp Mây (Clouds)": "clouds_new",
            "🌧️ Lớp Lượng mưa (Precipitation)": "precipitation_new"
        }
        selected_layer_label = st.selectbox("Chọn lớp dữ liệu thời tiết hiển thị trên bản đồ:", list(layer_options.keys()))
        selected_layer = layer_options[selected_layer_label]

        if api_key_input:
            weather_map_html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8" />
                <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
                <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
                <style>
                    html, body {{ margin: 0; padding: 0; width: 100%; height: 100%; }}
                    #map {{ width: 100%; height: 420px; border-radius: 8px; }}
                </style>
            </head>
            <body>
                <div id="map"></div>
                <script>
                    var map = L.map('map').setView([{lat}, {lon}], 8);

                    // Bản đồ nền Esri World Street Map (không cần API key, không bị chặn trong iframe)
                    L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{{z}}/{{y}}/{{x}}', {{
                        attribution: 'Tiles &copy; Esri',
                        maxZoom: 19
                    }}).addTo(map);

                    // Lớp phủ dữ liệu thời tiết từ OpenWeatherMap
                    L.tileLayer('https://tile.openweathermap.org/map/{selected_layer}/{{z}}/{{x}}/{{y}}.png?appid={api_key_input}', {{
                        attribution: '&copy; OpenWeatherMap',
                        opacity: 0.75
                    }}).addTo(map);

                    L.marker([{lat}, {lon}]).addTo(map)
                        .bindPopup("<b>{city_name} ({country_code})</b><br>Nhiệt độ: {temp}°C<br>Độ ẩm: {humidity}%<br>Gió: {wind_speed} m/s")
                        .openPopup();

                    setTimeout(function() {{ map.invalidateSize(); }}, 200);
                </script>
            </body>
            </html>
            """
            st.iframe(weather_map_html, height=430)
        else:
            st.warning("Vui lòng nhập API Key ở thanh bên để tải lớp bản đồ thời tiết.")

        # 4. TÍNH NĂNG NÂNG CAO: BIỂU ĐỒ DỰ BÁO 5 NGÀY / 3 GIỜ (Nhiệt độ, độ ẩm, tốc độ gió)
        if forecast_data and "error" not in forecast_data:
            st.markdown("---")
            st.subheader("📈 Biểu đồ biến thiên thời tiết theo chuỗi thời gian (5 ngày / 3 giờ)")
            forecast_list = forecast_data.get("list", [])
            chart_records = []
            for item in forecast_list:
                time_txt = item.get("dt_txt")
                t = item.get("main", {}).get("temp")
                h = item.get("main", {}).get("humidity")
                w = item.get("wind", {}).get("speed")
                chart_records.append({
                    "Thời gian": time_txt,
                    "Nhiệt độ (°C)": t,
                    "Độ ẩm (%)": h,
                    "Tốc độ gió (m/s)": w
                })

            df_chart = pd.DataFrame(chart_records)
            if not df_chart.empty:
                df_chart.set_index("Thời gian", inplace=True)
                st.line_chart(df_chart)

        # 5. TÍNH NĂNG NÂNG CAO: NHÚNG OPENWEATHER WIDGET
        st.markdown("---")
        st.subheader("📌 Tiện ích thời tiết trực quan (OpenWeather Widget)")

        widget_city_id = city_id
        if city_name and api_key_input:
            res_city = requests.get(
                f"https://api.openweathermap.org/data/2.5/weather?q={city_name}&appid={api_key_input}"
            )
            if res_city.status_code == 200:
                widget_city_id = res_city.json().get("id", city_id)

        if widget_city_id and widget_city_id != 0 and api_key_input:
            widget_html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8" />
                <style>
                    body {{
                        margin: 0;
                        padding: 10px 0;
                        display: flex;
                        justify-content: center;
                        overflow-x: hidden;
                    }}
                </style>
                <script>
                    (function() {{
                        function fixUrl(url) {{
                            if (typeof url !== 'string') return url;
                            if (url.startsWith('about://')) return url.replace(/^about:\\/\\//, 'https://');
                            if (url.startsWith('//')) return 'https:' + url;
                            if (url.startsWith('http://openweathermap.org')) return url.replace('http://', 'https://');
                            return url;
                        }}

                        // 1. Chuẩn hóa URL cho fetch()
                        const origFetch = window.fetch;
                        window.fetch = function(resource, init) {{
                            if (typeof resource === 'string') {{
                                resource = fixUrl(resource);
                            }} else if (resource && resource.url) {{
                                resource = new Request(fixUrl(resource.url), resource);
                            }}
                            return origFetch.call(this, resource, init);
                        }};

                        // 2. Chuẩn hóa URL cho XMLHttpRequest (tránh lỗi load vô hạn)
                        const origOpen = XMLHttpRequest.prototype.open;
                        XMLHttpRequest.prototype.open = function(method, url, ...rest) {{
                            return origOpen.call(this, method, fixUrl(url), ...rest);
                        }};

                        // 3. Chuẩn hóa URL cho setAttribute và thuộc tính src của <script>, <img>
                        const origSetAttr = Element.prototype.setAttribute;
                        Element.prototype.setAttribute = function(name, value) {{
                            if (name.toLowerCase() === 'src' || name.toLowerCase() === 'href') {{
                                value = fixUrl(value);
                            }}
                            return origSetAttr.call(this, name, value);
                        }};

                        [HTMLScriptElement, HTMLImageElement].forEach(function(El) {{
                            const desc = Object.getOwnPropertyDescriptor(El.prototype, 'src');
                            if (desc && desc.set) {{
                                Object.defineProperty(El.prototype, 'src', {{
                                    set: function(val) {{ desc.set.call(this, fixUrl(val)); }},
                                    get: desc.get
                                }});
                            }}
                        }});

                        // 4. Tự động sửa đường dẫn thẻ <img> được chèn qua innerHTML (tránh vỡ icon)
                        const observer = new MutationObserver(function(mutations) {{
                            mutations.forEach(function(m) {{
                                m.addedNodes.forEach(function(node) {{
                                    if (node.nodeType === 1) {{
                                        const imgs = node.tagName === 'IMG' ? [node] : node.querySelectorAll('img');
                                        imgs.forEach(function(img) {{
                                            const rawSrc = img.getAttribute('src');
                                            if (rawSrc) {{
                                                const fixed = fixUrl(rawSrc);
                                                if (fixed !== rawSrc) img.setAttribute('src', fixed);
                                            }}
                                        }});
                                    }}
                                }});
                            }});
                        }});
                        observer.observe(document.documentElement, {{ childList: true, subtree: true }});
                    }})();
                </script>
            </head>
            <body>
                <div id="openweathermap-widget-11"></div>
                <script>
                    window.myWidgetParam = window.myWidgetParam || [];
                    window.myWidgetParam.push({{
                        id: 11,
                        cityid: '{widget_city_id}',
                        appid: '{api_key_input}',
                        units: 'metric',
                        containerid: 'openweathermap-widget-11',
                    }});
                    (function() {{
                        var script = document.createElement('script');
                        script.async = true;
                        script.charset = "utf-8";
                        script.src = "https://openweathermap.org/themes/openweathermap/assets/vendor/owm/js/weather-widget-generator.js";
                        var s = document.getElementsByTagName('script')[0];
                        s.parentNode.insertBefore(script, s);
                    }})();
                </script>
            </body>
            </html>
            """
            st.iframe(widget_html, height=300)
        else:
            st.info("Tọa độ hiện tại không có mã thành phố (City ID) tương ứng trên hệ thống OpenWeather Widget.")

# --- TÍNH NĂNG NÂNG CAO: DANH SÁCH THÀNH PHỐ ĐÃ LƯU THEO TÀI KHOẢN ---
if st.session_state["logged_in_user"]:
    st.markdown("---")
    current_user = st.session_state["logged_in_user"]
    st.subheader(f"⭐ Danh sách thành phố quan tâm của: `{current_user}`")

    users_db = load_users()
    saved_cities = users_db.get(current_user, {}).get("saved_cities", [])

    st.sidebar.markdown("---")
    st.sidebar.subheader(f"⭐ Thành phố đã lưu ({len(saved_cities)})")

    if saved_cities:
        table_rows = []
        for idx, item in enumerate(saved_cities):
            if isinstance(item, dict):
                label = f"{item.get('city_name')} ({item.get('country')}) - {item.get('temp')}°C"
                st.sidebar.text(f"{idx + 1}. {label}")
                table_rows.append({
                    "STT": idx + 1,
                    "Thành phố": f"{item.get('city_name')} ({item.get('country')})",
                    "Tọa độ": f"({item.get('lat')}, {item.get('lon')})",
                    "Nhiệt độ (°C)": item.get("temp"),
                    "Độ ẩm (%)": item.get("humidity"),
                    "Tốc độ gió (m/s)": item.get("wind_speed"),
                    "Trạng thái": item.get("description"),
                    "Thời điểm lưu": item.get("saved_at")
                })
            else:
                st.sidebar.text(f"{idx + 1}. {item}")
                table_rows.append({
                    "STT": idx + 1,
                    "Thành phố": item,
                    "Tọa độ": "N/A",
                    "Nhiệt độ (°C)": "N/A",
                    "Độ ẩm (%)": "N/A",
                    "Tốc độ gió (m/s)": "N/A",
                    "Trạng thái": "N/A",
                    "Thời điểm lưu": "N/A"
                })

        st.dataframe(pd.DataFrame(table_rows), use_container_width=True, hide_index=True)

        # Xóa thành phố khỏi danh sách
        city_names_to_delete = [
            f"{i + 1}. {row['Thành phố']}" for i, row in enumerate(table_rows)
        ]
        col_del1, col_del2 = st.columns([3, 1])
        selected_to_delete = col_del1.selectbox("Chọn thành phố muốn xóa khỏi danh mục:", city_names_to_delete)
        if col_del2.button("🗑️ Xóa khỏi danh sách"):
            del_idx = int(selected_to_delete.split(".")[0]) - 1
            users_db[current_user]["saved_cities"].pop(del_idx)
            save_users(users_db)
            st.rerun()
    else:
        st.sidebar.text("Chưa có thành phố nào được lưu.")
        st.info("Danh sách trống. Hãy thực hiện tra cứu một tọa độ và nhấn nút **Lưu thành phố này vào danh sách quan tâm**.")

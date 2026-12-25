# test_services.py
"""
Script kiểm thử các dịch vụ backend và hàm xử lý của ứng dụng MyWeather:
1. Xác thực tính hợp lệ của tọa độ (Google Maps)
2. Geocoding API: Reverse Geocode (tọa độ -> Tên thành phố + Mã ISO 3166-1 alpha-2)
3. Weather API: Current Weather (Thông tin thời tiết hiện tại)
4. Air Pollution API: Chỉ số AQI và nồng độ các chất ô nhiễm
5. Forecast API: Dự báo thời tiết 5 ngày / 3 giờ
"""
from utils.validators import validate_coordinates
from services.geocode_api import reverse_geocode, direct_geocode
from services.weather_api import get_current_weather, get_air_pollution, get_forecast_weather

def run_tests():
    print("=" * 60)
    print(" BẮT ĐẦU KIỂM THỬ CÁC MODULE DỊCH VỤ CỦA MYWEATHER")
    print("=" * 60)

    # 1. Kiểm thử xác thực tọa độ
    print("\n--- 1. Kiểm thử xác thực tọa độ (validate_coordinates) ---")
    valid_lat, valid_lon = "21.0285", "105.8542"
    is_valid, lat, lon = validate_coordinates(valid_lat, valid_lon)
    print(f"Test case 1 (Hợp lệ): lat={valid_lat}, lon={valid_lon} -> Kết quả: {is_valid}, lat={lat}, lon={lon}")

    invalid_lat = "195.5"
    is_valid_inv, msg, _ = validate_coordinates(invalid_lat, valid_lon)
    print(f"Test case 2 (Vĩ độ ngoài phạm vi): lat={invalid_lat} -> Hợp lệ: {is_valid_inv}, Thông báo: {msg}")

    # 2. Kiểm thử Reverse Geocoding
    print("\n--- 2. Kiểm thử Reverse Geocoding API (Xác định thành phố & mã ISO-3166-1) ---")
    geo_res = reverse_geocode(lat, lon)
    if "error" not in geo_res:
        print(f"Thành phố: {geo_res.get('city_name')} | Quốc gia: {geo_res.get('country')} (ISO 3166-1 alpha-2)")
    else:
        print(f"Lỗi hoặc offline: {geo_res.get('error')}")

    # 3. Kiểm thử Current Weather API
    print("\n--- 3. Kiểm thử Current Weather API ---")
    weather_res = get_current_weather(lat, lon)
    if "error" not in weather_res:
        main = weather_res.get("main", {})
        wind = weather_res.get("wind", {})
        print(f"Nhiệt độ: {main.get('temp')}°C | Độ ẩm: {main.get('humidity')}% | Tốc độ gió: {wind.get('speed')} m/s")
    else:
        print(f"Lỗi hoặc offline: {weather_res.get('error')}")

    # 4. Kiểm thử Air Pollution API
    print("\n--- 4. Kiểm thử Air Pollution API (Chất lượng không khí AQI & thành phần ô nhiễm) ---")
    air_res = get_air_pollution(lat, lon)
    if "error" not in air_res and "list" in air_res:
        aqi = air_res["list"][0]["main"]["aqi"]
        components = air_res["list"][0]["components"]
        print(f"AQI: {aqi} | PM2.5: {components.get('pm2_5')} | PM10: {components.get('pm10')} | CO: {components.get('co')}")
    else:
        print(f"Lỗi hoặc offline: {air_res.get('error')}")

    # 5. Kiểm thử 5-day / 3-hour Forecast API
    print("\n--- 5. Kiểm thử 5-day / 3-hour Forecast API ---")
    forecast_res = get_forecast_weather(lat, lon)
    if "error" not in forecast_res and "list" in forecast_res:
        print(f"Tổng số mốc thời gian dự báo nhận được: {len(forecast_res['list'])} mốc (Kỳ vọng: 40 mốc cho 5 ngày)")
    else:
        print(f"Lỗi hoặc offline: {forecast_res.get('error')}")

    print("\n" + "=" * 60)
    print(" HOÀN TẤT KIỂM THỬ")
    print("=" * 60)

if __name__ == "__main__":
    run_tests()

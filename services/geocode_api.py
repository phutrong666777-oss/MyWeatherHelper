"""
services/geocode_api.py
Module phụ trách tương tác với OpenWeather Geocoding API:
1. Reverse Geocoding: Chuyển đổi tọa độ (lat, lon) -> Tên thành phố và mã quốc gia chuẩn ISO 3166-1 alpha-2.
2. Direct Geocoding: Chuyển đổi tên thành phố -> Tọa độ (lat, lon) và mã quốc gia.
"""
import requests
from config import API_KEY

def reverse_geocode(lat, lon, api_key=None):
    """
    Reverse Geocoding: Xác định tên thành phố và mã quốc gia ISO 3166-1 alpha-2 từ tọa độ (lat, lon).
    
    Args:
        lat (float): Vĩ độ (-90 đến 90)
        lon (float): Kinh độ (-180 đến 180)
        api_key (str, optional): OpenWeather API Key. Nếu None sẽ dùng từ config.
        
    Returns:
        dict: Chứa {city_name, country_code, state, lat, lon} hoặc {"error": message}
    """
    key = api_key or API_KEY
    if not key:
        return {"error": "API Key không hợp lệ hoặc chưa được cấu hình."}
        
    url = f"https://api.openweathermap.org/geo/1.0/reverse?lat={lat}&lon={lon}&limit=1&appid={key}"
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data and len(data) > 0:
                location = data[0]
                # Ưu tiên tên tiếng Việt nếu có trong local_names
                local_names = location.get("local_names", {})
                name_vi = local_names.get("vi") or location.get("name", "Unknown")
                
                return {
                    "city_name": name_vi,
                    "city_name_en": location.get("name", "Unknown"),
                    "country": location.get("country", ""),  # Mã quốc gia chuẩn ISO 3166-1 alpha-2 (ví dụ: VN, US, JP)
                    "state": location.get("state", ""),
                    "lat": location.get("lat", lat),
                    "lon": location.get("lon", lon)
                }
            return {
                "city_name": "Khu vực không xác định",
                "city_name_en": "Unknown",
                "country": "N/A",
                "state": "",
                "lat": lat,
                "lon": lon
            }
        else:
            return {"error": f"Lỗi Geocode API ({response.status_code}): {response.text}"}
    except Exception as e:
        return {"error": f"Lỗi kết nối Geocode API: {str(e)}"}


def direct_geocode(city_name, limit=5, api_key=None):
    """
    Direct Geocoding: Tìm kiếm tọa độ (lat, lon) và mã quốc gia từ tên thành phố.
    
    Args:
        city_name (str): Tên thành phố / địa điểm
        limit (int): Số lượng kết quả tối đa trả về
        api_key (str, optional): OpenWeather API Key
        
    Returns:
        list[dict] hoặc dict: Danh sách các địa điểm phù hợp hoặc lỗi {"error": message}
    """
    key = api_key or API_KEY
    if not key:
        return {"error": "API Key không hợp lệ hoặc chưa được cấu hình."}
        
    url = f"https://api.openweathermap.org/geo/1.0/direct?q={city_name}&limit={limit}&appid={key}"
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"Lỗi Geocode API ({response.status_code}): {response.text}"}
    except Exception as e:
        return {"error": f"Lỗi kết nối Geocode API: {str(e)}"}

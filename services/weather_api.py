"""
services/weather_api.py
Module phụ trách tương tác với các OpenWeather Data APIs:
1. Current Weather Data API: Lấy thông tin thời tiết hiện tại.
2. Air Pollution API: Lấy chỉ số AQI và nồng độ các chất ô nhiễm.
3. 5-day / 3-hour Forecast API: Lấy dữ liệu dự báo thời tiết 5 ngày phục vụ vẽ biểu đồ.
"""
import requests
from config import API_KEY

def get_current_weather(lat, lon, api_key=None):
    """
    Gọi Current Weather API để lấy thông tin thời tiết hiện tại.
    
    Args:
        lat (float): Vĩ độ
        lon (float): Kinh độ
        api_key (str, optional): API Key
        
    Returns:
        dict: Dữ liệu thời tiết hiện tại hoặc {"error": message}
    """
    key = api_key or API_KEY
    if not key:
        return {"error": "API Key không hợp lệ hoặc chưa được cấu hình."}
        
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={key}&units=metric&lang=vi"
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"Lỗi Weather API ({response.status_code}): {response.text}"}
    except Exception as e:
        return {"error": f"Lỗi kết nối Weather API: {str(e)}"}


def get_air_pollution(lat, lon, api_key=None):
    """
    Gọi Air Pollution API để lấy chỉ số AQI và nồng độ các chất ô nhiễm (PM2.5, PM10, CO, NO2, O3, SO2).
    
    Args:
        lat (float): Vĩ độ
        lon (float): Kinh độ
        api_key (str, optional): API Key
        
    Returns:
        dict: Dữ liệu chất lượng không khí hoặc {"error": message}
    """
    key = api_key or API_KEY
    if not key:
        return {"error": "API Key không hợp lệ hoặc chưa được cấu hình."}
        
    url = f"https://api.openweathermap.org/data/2.5/air_pollution?lat={lat}&lon={lon}&appid={key}"
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"Lỗi Air Pollution API ({response.status_code}): {response.text}"}
    except Exception as e:
        return {"error": f"Lỗi kết nối Air Pollution API: {str(e)}"}


def get_forecast_weather(lat, lon, api_key=None):
    """
    Gọi 5-day / 3-hour Forecast API phục vụ cho biểu đồ dự báo (Nhiệt độ, độ ẩm, tốc độ gió).
    
    Args:
        lat (float): Vĩ độ
        lon (float): Kinh độ
        api_key (str, optional): API Key
        
    Returns:
        dict: Dữ liệu dự báo thời tiết 5 ngày hoặc {"error": message}
    """
    key = api_key or API_KEY
    if not key:
        return {"error": "API Key không hợp lệ hoặc chưa được cấu hình."}
        
    url = f"https://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&appid={key}&units=metric&lang=vi"
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"Lỗi Forecast API ({response.status_code}): {response.text}"}
    except Exception as e:
        return {"error": f"Lỗi kết nối Forecast API: {str(e)}"}

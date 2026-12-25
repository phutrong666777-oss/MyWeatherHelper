# utils/validators.py

def validate_coordinates(lat, lon):
    """
    Xác thực tọa độ đầu vào từ Google Maps:
    - Vĩ độ (Latitude): từ -90.0 đến 90.0
    - Kinh độ (Longitude): từ -180.0 đến 180.0
    
    Returns:
        tuple: (is_valid: bool, lat: float | str, lon: float | None)
        - Nếu hợp lệ: (True, lat_float, lon_float)
        - Nếu không hợp lệ: (False, error_message, None)
    """
    try:
        if lat is None or lon is None:
            return False, "Vui lòng nhập đầy đủ cả Vĩ độ và Kinh độ.", None
            
        lat_f = float(str(lat).strip())
        lon_f = float(str(lon).strip())
        
        if not (-90.0 <= lat_f <= 90.0):
            return False, f"Vĩ độ {lat_f} không hợp lệ! Phạm vi cho phép là từ -90 đến 90.", None
            
        if not (-180.0 <= lon_f <= 180.0):
            return False, f"Kinh độ {lon_f} không hợp lệ! Phạm vi cho phép là từ -180 đến 180.", None
            
        return True, lat_f, lon_f
    except ValueError:
        return False, "Tọa độ không hợp lệ! Vui lòng nhập định dạng số thập phân (ví dụ: 21.0285, 105.8542).", None

"""
Hardware Configuration for IoT Devices

This file contains configuration for:
- RFID Reader
- Fingerprint Sensor
- Camera for Face Recognition
"""

# ========================================
# RFID Reader Configuration
# ========================================
RFID_READER = {
    'enabled': False,  # Set to True when hardware is connected
    'port': 'COM3',  # Windows: COM3, Linux: /dev/ttyUSB0
    'baudrate': 9600,
    'timeout': 1,
    'read_timeout': 5,  # seconds
}

# ========================================
# Fingerprint Sensor Configuration
# ========================================
FINGERPRINT_SENSOR = {
    'enabled': False,  # Set to True when hardware is connected
    'port': 'COM4',  # Windows: COM4, Linux: /dev/ttyUSB1
    'baudrate': 57600,
    'password': 0x00000000,
    'address': 0xFFFFFFFF,
    'timeout': 2,
}

# ========================================
# Camera Configuration (Face Recognition)
# ========================================
CAMERA = {
    'enabled': False,  # Set to True when camera is connected
    'index': 0,  # 0 for default camera, 1 for external USB camera
    'width': 640,
    'height': 480,
    'fps': 30,
    'face_detection_model': 'hog',  # 'hog' or 'cnn' (cnn is more accurate but slower)
}

# ========================================
# Face Recognition Settings
# ========================================
FACE_RECOGNITION = {
    'tolerance': 0.5,  # Lower is more strict (0.0-1.0) - Optimized for better accuracy
    'model': 'large',  # 'small' or 'large' (large is more accurate)
    'num_jitters': 3,  # Number of times to re-sample face (higher = more accurate but slower)
    'min_face_size': (100, 100),  # Minimum face size in pixels for quality validation
    'quality_threshold': 0.8,  # Face quality score threshold (0.0-1.0)
}

# ========================================
# Attendance Logic Settings
# ========================================
ATTENDANCE_SETTINGS = {
    # First lecture requires RFID + Face
    'first_lecture_requires_face': True,
    
    # Mid-day verification method
    'midday_verification_method': 'FINGERPRINT',  # 'FINGERPRINT' or 'FACE'
    
    # Late arrival threshold (in minutes after lecture start)
    'late_threshold_minutes': 15,
    
    # Auto-mark subsequent lectures after fingerprint verification
    'auto_mark_subsequent_lectures': True,
}

# ========================================
# Hardware Testing Mode
# ========================================
HARDWARE_TESTING_MODE = True  # Set to False in production

# When True, API endpoints will work without actual hardware
# Useful for testing with mock data

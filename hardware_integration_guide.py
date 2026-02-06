"""
Hardware Integration Guide

This guide explains how to connect and configure IoT hardware devices
for the Smart Attendance System.
"""

# ========================================
# STEP 1: Install Required Libraries
# ========================================

"""
Run these commands to install necessary libraries:

pip install pyserial          # For RFID and Fingerprint sensors
pip install opencv-python     # For camera
pip install face-recognition  # For face recognition
pip install twilio            # For SMS (Twilio)
pip install requests          # For Fast2SMS

Optional (for better performance):
pip install dlib              # Required by face-recognition
pip install cmake             # Required to build dlib
"""


# ========================================
# STEP 2: RFID Reader Setup
# ========================================

"""
Hardware: RC522 RFID Reader or similar

Connection:
1. Connect RFID reader to USB-to-Serial adapter
2. Plug into computer USB port
3. Note the COM port (Windows) or /dev/ttyUSB0 (Linux)

Configuration:
1. Open: attendance/hardware_config.py
2. Update RFID_READER settings:
   - port: 'COM3' (or your port)
   - enabled: True

Testing:
python test_rfid.py
"""

# Example RFID reading code
def read_rfid_example():
    import serial
    
    # Open serial port
    ser = serial.Serial('COM3', 9600, timeout=1)
    
    print("Waiting for RFID tag...")
    while True:
        if ser.in_waiting > 0:
            rfid_tag = ser.readline().decode('utf-8').strip()
            print(f"RFID Tag: {rfid_tag}")
            
            # Send to API
            import requests
            response = requests.post('http://127.0.0.1:8000/api/attendance/rfid/', 
                                   json={'rfid_tag': rfid_tag})
            print(response.json())
            break


# ========================================
# STEP 3: Fingerprint Sensor Setup
# ========================================

"""
Hardware: R307 or AS608 Fingerprint Sensor

Connection:
1. Connect sensor to USB-to-TTL adapter
2. Plug into computer USB port
3. Note the COM port

Configuration:
1. Open: attendance/hardware_config.py
2. Update FINGERPRINT_SENSOR settings:
   - port: 'COM4' (or your port)
   - enabled: True

Enrollment:
1. Use admin panel to enroll fingerprints
2. Or use: python enroll_fingerprint.py

Testing:
python test_fingerprint.py
"""

# Example fingerprint reading code
def read_fingerprint_example():
    from pyfingerprint.pyfingerprint import PyFingerprint
    
    # Initialize sensor
    f = PyFingerprint('COM4', 57600, 0xFFFFFFFF, 0x00000000)
    
    print("Waiting for finger...")
    while not f.readImage():
        pass
    
    # Convert and search
    f.convertImage(0x01)
    result = f.searchTemplate()
    
    if result[0] >= 0:
        fingerprint_id = result[0]
        print(f"Fingerprint ID: {fingerprint_id}")
        
        # Send to API
        import requests
        response = requests.post('http://127.0.0.1:8000/api/attendance/fingerprint/',
                               json={'fingerprint_id': fingerprint_id})
        print(response.json())


# ========================================
# STEP 4: Camera Setup (Face Recognition)
# ========================================

"""
Hardware: USB Webcam or Raspberry Pi Camera

Connection:
1. Connect camera to USB port
2. Verify camera works (use Camera app on Windows)

Configuration:
1. Open: attendance/hardware_config.py
2. Update CAMERA settings:
   - index: 0 (default camera) or 1 (external)
   - enabled: True

Enrollment:
1. Use admin panel to capture and enroll faces
2. Or use: python enroll_face.py

Testing:
python test_camera.py
"""

# Example face recognition code
def recognize_face_example():
    import cv2
    import face_recognition
    import requests
    
    # Open camera
    video_capture = cv2.VideoCapture(0)
    
    print("Looking for face...")
    while True:
        ret, frame = video_capture.read()
        
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Find faces
        face_locations = face_recognition.face_locations(rgb_frame)
        
        if len(face_locations) > 0:
            # Get face encoding
            face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
            
            if len(face_encodings) > 0:
                face_encoding = face_encodings[0].tolist()
                
                # Send to API
                response = requests.post('http://127.0.0.1:8000/api/attendance/face/',
                                       json={'face_encoding': face_encoding})
                print(response.json())
                break
        
        # Display
        cv2.imshow('Face Recognition', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    video_capture.release()
    cv2.destroyAllWindows()


# ========================================
# STEP 5: SMS Configuration
# ========================================

"""
Option 1: Twilio (International)
1. Sign up at: https://www.twilio.com
2. Get Account SID, Auth Token, and Phone Number
3. Open: smart_attendance/settings.py
4. Update:
   TWILIO_ACCOUNT_SID = 'your_sid'
   TWILIO_AUTH_TOKEN = 'your_token'
   TWILIO_PHONE_NUMBER = '+1234567890'
   SMS_ENABLED = True
   SMS_PROVIDER = 'TWILIO'

Option 2: Fast2SMS (India)
1. Sign up at: https://www.fast2sms.com
2. Get API Key
3. Open: smart_attendance/settings.py
4. Update:
   FAST2SMS_API_KEY = 'your_api_key'
   SMS_ENABLED = True
   SMS_PROVIDER = 'FAST2SMS'

Testing:
python test_sms.py
"""


# ========================================
# STEP 6: Complete Workflow
# ========================================

"""
First Attendance (Morning):
1. Student scans RFID card
   - System marks as PENDING
   - Requests face verification
   
2. Student looks at camera
   - System verifies face
   - Marks as PRESENT
   - Sends SMS to parent

Mid-Day Verification:
1. Student scans fingerprint
   - System verifies identity
   - Marks attendance for current lecture
   - Auto-marks subsequent lectures (if configured)

Manual Attendance:
1. Teacher uses web interface
   - Marks entire class at once
   - No hardware needed
"""


# ========================================
# STEP 7: Troubleshooting
# ========================================

"""
Common Issues:

1. "Port not found" error
   - Check device manager (Windows)
   - Verify correct COM port
   - Install USB drivers

2. "Permission denied" error (Linux)
   - Add user to dialout group:
     sudo usermod -a -G dialout $USER
   - Logout and login again

3. Face recognition slow
   - Use 'hog' model instead of 'cnn'
   - Reduce camera resolution
   - Use GPU if available

4. SMS not sending
   - Check API credentials
   - Verify phone number format
   - Check account balance

5. RFID not reading
   - Check baud rate (usually 9600)
   - Verify wiring
   - Test with serial monitor
"""


# ========================================
# STEP 8: Production Deployment
# ========================================

"""
Before deploying to production:

1. Security:
   - Set DEBUG = False in settings.py
   - Use HTTPS
   - Add API authentication
   - Secure SMS credentials

2. Performance:
   - Use Redis for caching
   - Optimize database queries
   - Use async for API calls

3. Monitoring:
   - Set up logging
   - Monitor API response times
   - Track SMS costs
   - Monitor hardware status

4. Backup:
   - Regular database backups
   - Backup biometric data
   - Document hardware configuration
"""


if __name__ == "__main__":
    print(__doc__)
    print("\nThis is a documentation file.")
    print("Refer to the code comments for hardware setup instructions.")

"""
Enhanced Face Recognition API Test Script

Tests the improved face recognition matching logic and SMS notifications
"""

import requests
import json

BASE_URL = "http://localhost:8000/api"

def test_face_recognition_api():
    """Test face recognition endpoint with sample data"""
    
    print("\n" + "="*60)
    print("Testing Face Recognition API")
    print("="*60)
    
    # Test 1: Face recognition with student_id (should work)
    print("\n[Test 1] Face attendance with student_id...")
    response = requests.post(
        f"{BASE_URL}/face-attendance/",
        json={
            "student_id": 1,
            "face_encoding": [0.1] * 128  # Dummy encoding
        }
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    # Test 2: Face recognition with only face_encoding (tests matching logic)
    print("\n[Test 2] Face attendance with face_encoding only...")
    print("Note: This will fail if no students have face encodings enrolled")
    response = requests.post(
        f"{BASE_URL}/face-attendance/",
        json={
            "face_encoding": [0.1] * 128  # Dummy encoding
        }
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    # Test 3: RFID + Face workflow
    print("\n[Test 3] RFID + Face verification workflow...")
    
    # Step 1: RFID scan
    print("\nStep 1: RFID scan (creates PENDING)...")
    response = requests.post(
        f"{BASE_URL}/rfid-attendance/",
        json={
            "rfid_tag": "RFID001"
        }
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 200:
        data = response.json()
        if data.get('requires_face_verification'):
            student_id = data.get('student_id')
            
            # Step 2: Face verification
            print(f"\nStep 2: Face verification for student {student_id}...")
            response = requests.post(
                f"{BASE_URL}/face-attendance/",
                json={
                    "student_id": student_id,
                    "face_encoding": [0.1] * 128
                }
            )
            print(f"Status: {response.status_code}")
            print(f"Response: {json.dumps(response.json(), indent=2)}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"\n✓ SMS Sent: {data.get('sms_sent', False)}")
                if 'confidence_score' in data:
                    print(f"✓ Confidence Score: {data['confidence_score']}%")

def test_student_info_api():
    """Test get student info endpoint"""
    
    print("\n" + "="*60)
    print("Testing Get Student Info API")
    print("="*60)
    
    # Test with RFID
    print("\n[Test] Get student by RFID...")
    response = requests.get(
        f"{BASE_URL}/student-info/",
        params={"rfid_tag": "RFID001"}
    )
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_fingerprint_api():
    """Test fingerprint attendance endpoint"""
    
    print("\n" + "="*60)
    print("Testing Fingerprint Attendance API")
    print("="*60)
    
    print("\n[Test] Fingerprint mid-day verification...")
    response = requests.post(
        f"{BASE_URL}/fingerprint-attendance/",
        json={
            "fingerprint_id": 1
        }
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

if __name__ == "__main__":
    print("\n" + "="*60)
    print("SMART ATTENDANCE SYSTEM - API TEST SUITE")
    print("="*60)
    print("\nMake sure the Django server is running on http://localhost:8000")
    print("Press Enter to continue...")
    input()
    
    try:
        test_face_recognition_api()
        test_student_info_api()
        test_fingerprint_api()
        
        print("\n" + "="*60)
        print("✓ All tests completed!")
        print("="*60 + "\n")
        
    except requests.exceptions.ConnectionError:
        print("\n✗ Error: Could not connect to server.")
        print("Make sure Django is running: python manage.py runserver")
    except Exception as e:
        print(f"\n✗ Error: {e}")

"""
Face Recognition Utility Functions

Handles face encoding, comparison, and student identification
"""

import json
import numpy as np


def encode_face_to_json(face_encoding):
    """
    Convert face encoding numpy array to JSON string for database storage
    
    Args:
        face_encoding: numpy array (128-dimensional)
    
    Returns:
        str: JSON string representation
    """
    if isinstance(face_encoding, np.ndarray):
        return json.dumps(face_encoding.tolist())
    elif isinstance(face_encoding, list):
        return json.dumps(face_encoding)
    else:
        raise ValueError("Face encoding must be numpy array or list")


def decode_face_from_json(face_encoding_json):
    """
    Convert JSON string back to numpy array
    
    Args:
        face_encoding_json: JSON string from database
    
    Returns:
        numpy array: 128-dimensional face encoding
    """
    return np.array(json.loads(face_encoding_json))


def compare_faces(known_encoding_json, unknown_encoding, tolerance=0.5):
    """
    Compare a face encoding with stored encoding
    
    Args:
        known_encoding_json: JSON string of known face encoding
        unknown_encoding: numpy array or list of unknown face encoding
        tolerance: Maximum distance for a match (default 0.5, optimized for accuracy)
    
    Returns:
        tuple: (match: bool, distance: float)
    """
    try:
        # Try to use face_recognition library if available
        import face_recognition
        
        known_encoding = decode_face_from_json(known_encoding_json)
        
        if isinstance(unknown_encoding, list):
            unknown_encoding = np.array(unknown_encoding)
        
        # Calculate face distance
        distance = face_recognition.face_distance([known_encoding], unknown_encoding)[0]
        match = distance < tolerance
        
        return match, float(distance)
        
    except ImportError:
        # Fallback to simple Euclidean distance if face_recognition not installed
        known_encoding = decode_face_from_json(known_encoding_json)
        
        if isinstance(unknown_encoding, list):
            unknown_encoding = np.array(unknown_encoding)
        
        # Calculate Euclidean distance
        distance = np.linalg.norm(known_encoding - unknown_encoding)
        match = distance < tolerance
        
        return match, float(distance)


def find_student_by_face(face_encoding, tolerance=0.5):
    """
    Find student by face encoding
    
    Args:
        face_encoding: numpy array or list of face encoding
        tolerance: Maximum distance for a match (default 0.5, optimized for accuracy)
    
    Returns:
        tuple: (Student object or None, distance)
    """
    from attendance.models import Student
    
    best_match = None
    best_distance = float('inf')
    
    # Get all students with face encodings
    students = Student.objects.exclude(face_encoding__isnull=True).exclude(face_encoding='')
    
    for student in students:
        try:
            match, distance = compare_faces(student.face_encoding, face_encoding, tolerance)
            
            if match and distance < best_distance:
                best_match = student
                best_distance = distance
        except Exception as e:
            print(f"Error comparing face for student {student.id}: {e}")
            continue
    
    return best_match, best_distance


def verify_face_match(student, face_encoding, tolerance=0.5):
    """
    Verify if a face encoding matches a specific student
    
    Args:
        student: Student object
        face_encoding: numpy array or list of face encoding
        tolerance: Maximum distance for a match (default 0.5, optimized for accuracy)
    
    Returns:
        tuple: (match: bool, distance: float)
    """
    if not student.face_encoding:
        return False, float('inf')
    
    return compare_faces(student.face_encoding, face_encoding, tolerance)


def get_face_encoding_from_image(image_path):
    """
    Extract face encoding from an image file
    
    Args:
        image_path: Path to image file
    
    Returns:
        numpy array: 128-dimensional face encoding or None
    """
    try:
        import face_recognition
        
        # Load image
        image = face_recognition.load_image_file(image_path)
        
        # Get face encodings
        face_encodings = face_recognition.face_encodings(image)
        
        if len(face_encodings) == 0:
            print("No face found in image")
            return None
        elif len(face_encodings) > 1:
            print(f"Multiple faces found ({len(face_encodings)}). Using first one.")
        
        return face_encodings[0]
        
    except ImportError:
        print("face_recognition library not installed")
        return None
    except Exception as e:
        print(f"Error extracting face encoding: {e}")
        return None


def get_face_encoding_from_camera():
    """
    Capture face encoding from camera
    
    Returns:
        numpy array: 128-dimensional face encoding or None
    """
    try:
        import face_recognition
        import cv2
        
        # Open camera
        video_capture = cv2.VideoCapture(0)
        
        print("Looking for face... Press 'q' to quit")
        
        face_encoding = None
        
        while True:
            ret, frame = video_capture.read()
            
            if not ret:
                break
            
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Find faces
            face_locations = face_recognition.face_locations(rgb_frame)
            
            if len(face_locations) > 0:
                # Get encoding
                face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
                
                if len(face_encodings) > 0:
                    face_encoding = face_encodings[0]
                    print("Face captured!")
                    break
            
            # Display
            cv2.imshow('Capture Face', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        video_capture.release()
        cv2.destroyAllWindows()
        
        return face_encoding
        
    except ImportError:
        print("face_recognition or cv2 library not installed")
        return None
    except Exception as e:
        print(f"Error capturing face: {e}")
        return None

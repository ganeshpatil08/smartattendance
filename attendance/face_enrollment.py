"""
Face Enrollment Utility with Quality Validation

Provides functions for capturing high-quality face encodings during student enrollment
"""

import numpy as np
import json


def calculate_face_quality(image, face_location):
    """
    Calculate face quality score based on multiple factors
    
    Args:
        image: numpy array of image
        face_location: tuple (top, right, bottom, left)
    
    Returns:
        float: Quality score between 0.0 and 1.0
    """
    try:
        import cv2
        
        top, right, bottom, left = face_location
        face_img = image[top:bottom, left:right]
        
        # Check face size
        face_height = bottom - top
        face_width = right - left
        size_score = min(face_height, face_width) / 200.0  # Normalize to 200px
        size_score = min(size_score, 1.0)
        
        # Check brightness (avoid too dark or too bright)
        gray = cv2.cvtColor(face_img, cv2.COLOR_RGB2GRAY)
        brightness = np.mean(gray)
        brightness_score = 1.0 - abs(brightness - 128) / 128.0
        
        # Check blur (using Laplacian variance)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        blur_score = min(laplacian_var / 500.0, 1.0)
        
        # Combined quality score
        quality = (size_score * 0.4 + brightness_score * 0.3 + blur_score * 0.3)
        
        return round(quality, 3)
        
    except Exception as e:
        print(f"Error calculating face quality: {e}")
        return 0.5  # Default medium quality


def get_face_encoding_with_quality(image_path, min_quality=0.6):
    """
    Extract face encoding with quality validation
    
    Args:
        image_path: Path to image file
        min_quality: Minimum quality threshold (default 0.6)
    
    Returns:
        tuple: (face_encoding, quality_score) or (None, 0.0) if quality too low
    """
    try:
        import face_recognition
        from attendance.hardware_config import FACE_RECOGNITION
        
        # Load image
        image = face_recognition.load_image_file(image_path)
        
        # Get face locations
        face_locations = face_recognition.face_locations(image)
        
        if len(face_locations) == 0:
            print("No face found in image")
            return None, 0.0
        elif len(face_locations) > 1:
            print(f"Multiple faces found ({len(face_locations)}). Using largest one.")
            # Use the largest face
            face_locations = [max(face_locations, key=lambda loc: (loc[2]-loc[0]) * (loc[1]-loc[3]))]
        
        face_location = face_locations[0]
        
        # Calculate quality
        quality_score = calculate_face_quality(image, face_location)
        
        if quality_score < min_quality:
            print(f"Face quality too low: {quality_score:.2f} (minimum: {min_quality})")
            return None, quality_score
        
        # Get face encoding with configured jitters
        num_jitters = FACE_RECOGNITION.get('num_jitters', 3)
        face_encodings = face_recognition.face_encodings(
            image, 
            face_locations, 
            num_jitters=num_jitters
        )
        
        if len(face_encodings) == 0:
            print("Could not encode face")
            return None, quality_score
        
        return face_encodings[0], quality_score
        
    except ImportError:
        print("face_recognition library not installed")
        return None, 0.0
    except Exception as e:
        print(f"Error extracting face encoding: {e}")
        return None, 0.0


def capture_multiple_face_angles(num_angles=3, min_quality=0.6):
    """
    Capture multiple face encodings from different angles
    
    Args:
        num_angles: Number of face angles to capture (default 3)
        min_quality: Minimum quality threshold
    
    Returns:
        list: List of (face_encoding, quality_score) tuples
    """
    try:
        import face_recognition
        import cv2
        from attendance.hardware_config import FACE_RECOGNITION
        
        video_capture = cv2.VideoCapture(0)
        encodings = []
        
        print(f"Capturing {num_angles} face angles. Press SPACE to capture, 'q' to quit.")
        
        while len(encodings) < num_angles:
            ret, frame = video_capture.read()
            
            if not ret:
                break
            
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Find faces
            face_locations = face_recognition.face_locations(rgb_frame)
            
            # Draw rectangle around face
            for (top, right, bottom, left) in face_locations:
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            
            # Display instructions
            cv2.putText(
                frame, 
                f"Captured: {len(encodings)}/{num_angles} - Press SPACE to capture",
                (10, 30), 
                cv2.FONT_HERSHEY_SIMPLEX, 
                0.7, 
                (0, 255, 0), 
                2
            )
            
            cv2.imshow('Capture Face Angles', frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord(' '):  # Space bar
                if len(face_locations) > 0:
                    # Calculate quality
                    quality = calculate_face_quality(rgb_frame, face_locations[0])
                    
                    if quality >= min_quality:
                        # Get encoding
                        num_jitters = FACE_RECOGNITION.get('num_jitters', 3)
                        face_encodings = face_recognition.face_encodings(
                            rgb_frame, 
                            face_locations,
                            num_jitters=num_jitters
                        )
                        
                        if len(face_encodings) > 0:
                            encodings.append((face_encodings[0], quality))
                            print(f"Captured angle {len(encodings)}/{num_angles} (quality: {quality:.2f})")
                    else:
                        print(f"Quality too low: {quality:.2f}. Try better lighting or angle.")
                else:
                    print("No face detected. Please position your face in the frame.")
            
            elif key == ord('q'):
                break
        
        video_capture.release()
        cv2.destroyAllWindows()
        
        return encodings
        
    except ImportError:
        print("face_recognition or cv2 library not installed")
        return []
    except Exception as e:
        print(f"Error capturing face angles: {e}")
        return []


def get_best_encoding_from_multiple(encodings_with_quality):
    """
    Select the best encoding from multiple captures
    
    Args:
        encodings_with_quality: List of (encoding, quality) tuples
    
    Returns:
        tuple: (best_encoding, average_quality) or (None, 0.0)
    """
    if not encodings_with_quality:
        return None, 0.0
    
    # Sort by quality
    sorted_encodings = sorted(encodings_with_quality, key=lambda x: x[1], reverse=True)
    
    # Return the highest quality encoding
    best_encoding, best_quality = sorted_encodings[0]
    
    # Calculate average quality
    avg_quality = sum(q for _, q in encodings_with_quality) / len(encodings_with_quality)
    
    return best_encoding, round(avg_quality, 3)

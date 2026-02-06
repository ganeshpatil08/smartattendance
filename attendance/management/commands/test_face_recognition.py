"""
Test Face Recognition Accuracy

Django management command to test face recognition system
"""

from django.core.management.base import BaseCommand
from attendance.models import Student
from attendance.face_utils import find_student_by_face, compare_faces
from attendance.hardware_config import FACE_RECOGNITION
import json


class Command(BaseCommand):
    help = 'Test face recognition accuracy with enrolled students'

    def add_arguments(self, parser):
        parser.add_argument(
            '--tolerance',
            type=float,
            default=None,
            help='Override tolerance setting for testing'
        )

    def handle(self, *args, **options):
        tolerance = options['tolerance'] or FACE_RECOGNITION.get('tolerance', 0.5)
        
        self.stdout.write(self.style.SUCCESS(f'\n=== Face Recognition Accuracy Test ==='))
        self.stdout.write(f'Tolerance: {tolerance}')
        self.stdout.write(f'Model: {FACE_RECOGNITION.get("model", "large")}')
        self.stdout.write(f'Num Jitters: {FACE_RECOGNITION.get("num_jitters", 3)}\n')
        
        # Get all students with face encodings
        students = Student.objects.exclude(face_encoding__isnull=True).exclude(face_encoding='')
        
        if students.count() == 0:
            self.stdout.write(self.style.WARNING('No students with face encodings found.'))
            return
        
        self.stdout.write(f'Testing with {students.count()} enrolled students...\n')
        
        # Test each student's face encoding against database
        correct_matches = 0
        total_tests = 0
        
        for student in students:
            try:
                # Decode the student's own face encoding
                face_encoding = json.loads(student.face_encoding)
                
                # Try to find this student by their face
                found_student, distance = find_student_by_face(face_encoding, tolerance=tolerance)
                
                total_tests += 1
                
                if found_student and found_student.id == student.id:
                    correct_matches += 1
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'✓ {student.user.get_full_name()} - Matched (distance: {distance:.4f})'
                        )
                    )
                elif found_student:
                    self.stdout.write(
                        self.style.ERROR(
                            f'✗ {student.user.get_full_name()} - Wrong match: {found_student.user.get_full_name()} (distance: {distance:.4f})'
                        )
                    )
                else:
                    self.stdout.write(
                        self.style.WARNING(
                            f'⚠ {student.user.get_full_name()} - No match found'
                        )
                    )
                    
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Error testing {student.user.get_full_name()}: {e}')
                )
        
        # Calculate accuracy
        if total_tests > 0:
            accuracy = (correct_matches / total_tests) * 100
            
            self.stdout.write('\n' + '='*50)
            self.stdout.write(self.style.SUCCESS(f'\nResults:'))
            self.stdout.write(f'Total Tests: {total_tests}')
            self.stdout.write(f'Correct Matches: {correct_matches}')
            self.stdout.write(f'Accuracy: {accuracy:.2f}%')
            
            if accuracy >= 95:
                self.stdout.write(self.style.SUCCESS('\n✓ Excellent accuracy!'))
            elif accuracy >= 85:
                self.stdout.write(self.style.SUCCESS('\n✓ Good accuracy'))
            elif accuracy >= 75:
                self.stdout.write(self.style.WARNING('\n⚠ Acceptable accuracy, consider adjusting tolerance'))
            else:
                self.stdout.write(self.style.ERROR('\n✗ Low accuracy, review face enrollment quality'))
            
            self.stdout.write('\n' + '='*50 + '\n')

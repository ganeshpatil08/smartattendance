from django import forms
from attendance.models import Attendance, Student

class AttendanceForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ['student', 'status']
    
    def __init__(self, *args, **kwargs):
        class_id = kwargs.pop('class_id', None)
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})
        
        if class_id:
            self.fields['student'].queryset = Student.objects.filter(student_class_id=class_id)

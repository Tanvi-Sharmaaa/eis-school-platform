from rest_framework import serializers
from .models import Student, Mark


class StudentListSerializer(serializers.ModelSerializer):
    average = serializers.SerializerMethodField()

    class Meta:
        model = Student
        fields = ['admission_no', 'name', 'student_class', 'section', 'dob', 'average']

    def get_average(self, obj):
        marks = [m.marks_obtained for m in obj.marks.all() if m.marks_obtained is not None]
        if not marks:
            return None
        return round(sum(marks) / len(marks), 1)


class MarkDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mark
        fields = ['subject', 'marks_obtained']


class StudentDetailSerializer(serializers.ModelSerializer):
    marks = MarkDetailSerializer(many=True, read_only=True)
    total = serializers.SerializerMethodField()
    average = serializers.SerializerMethodField()

    class Meta:
        model = Student
        fields = ['admission_no', 'name', 'student_class', 'section', 'dob', 'marks', 'total', 'average']

    def get_valid_marks(self, obj):
        return [m.marks_obtained for m in obj.marks.all() if m.marks_obtained is not None]

    def get_total(self, obj):
        marks = self.get_valid_marks(obj)
        return sum(marks) if marks else 0

    def get_average(self, obj):
        marks = self.get_valid_marks(obj)
        if not marks:
            return None
        return round(sum(marks) / len(marks), 1)
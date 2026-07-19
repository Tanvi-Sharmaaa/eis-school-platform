from django.db import models


class Student(models.Model):
    admission_no = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    student_class = models.CharField(max_length=10)
    section = models.CharField(max_length=5)
    dob = models.DateField()

    def __str__(self):
        return f"{self.admission_no} - {self.name}"


class Mark(models.Model):
    SUBJECT_CHOICES = [
        ('Maths', 'Maths'),
        ('English', 'English'),
        ('Science', 'Science'),
        ('Hindi', 'Hindi'),
        ('Social Science', 'Social Science'),
    ]

    student = models.ForeignKey(Student, related_name='marks', on_delete=models.CASCADE)
    subject = models.CharField(max_length=30, choices=SUBJECT_CHOICES)
    marks_obtained = models.IntegerField(null=True, blank=True)

    class Meta:
        unique_together = ('student', 'subject')

    def __str__(self):
        return f"{self.student.admission_no} - {self.subject}: {self.marks_obtained}"
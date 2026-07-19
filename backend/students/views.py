from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q
from .models import Student
from .serializers import StudentListSerializer, StudentDetailSerializer
from django.db.models import Sum, Avg
from .models import Student, Mark


@api_view(['GET'])
def student_list(request):
    search = request.query_params.get('search', '')
    queryset = Student.objects.all()

    if search:
        queryset = queryset.filter(name__icontains=search)

    serializer = StudentListSerializer(queryset, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def student_detail(request, admission_no):
    try:
        student = Student.objects.get(admission_no=admission_no)
    except Student.DoesNotExist:
        return Response(
            {'error': 'Student not found'},
            status=status.HTTP_404_NOT_FOUND
        )

    serializer = StudentDetailSerializer(student)
    return Response(serializer.data)


@api_view(['GET'])
def summary(request):
    subjects = ['Maths', 'English', 'Science', 'Hindi', 'Social Science']
    subject_averages = {}

    for subject in subjects:
        avg = Mark.objects.filter(
            subject=subject, marks_obtained__isnull=False
        ).aggregate(avg=Avg('marks_obtained'))['avg']
        subject_averages[subject] = round(avg, 1) if avg is not None else None

    # top student by total marks
    students = Student.objects.all()
    top_student = None
    top_total = -1

    for student in students:
        marks = [m.marks_obtained for m in student.marks.all() if m.marks_obtained is not None]
        total = sum(marks) if marks else 0
        if total > top_total:
            top_total = total
            top_student = student

    top_student_data = None
    if top_student:
        top_student_data = {
            'admission_no': top_student.admission_no,
            'name': top_student.name,
            'total': top_total,
        }

    return Response({
        'subject_averages': subject_averages,
        'top_student': top_student_data,
    })


VALID_SUBJECTS = ['Maths', 'English', 'Science', 'Hindi', 'Social Science']

@api_view(['POST'])
def submit_correction(request):
    admission_no = request.data.get('admission_no')
    subject = request.data.get('subject')
    marks = request.data.get('marks')

    # validate student exists
    try:
        student = Student.objects.get(admission_no=admission_no)
    except Student.DoesNotExist:
        return Response(
            {'error': f'Student with admission_no {admission_no} does not exist'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # validate subject
    if subject not in VALID_SUBJECTS:
        return Response(
            {'error': f'Invalid subject: {subject}'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # validate marks is an int 0-100
    if not isinstance(marks, int) or isinstance(marks, bool) or marks < 0 or marks > 100:
        return Response(
            {'error': 'marks must be an integer between 0 and 100'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # apply correction: get_or_create handles both "overwrite" and "fill in absent"
    mark, created = Mark.objects.get_or_create(
        student=student,
        subject=subject,
        defaults={'marks_obtained': marks}
    )
    if not created:
        mark.marks_obtained = marks
        mark.save()

    return Response(
        {
            'admission_no': admission_no,
            'subject': subject,
            'marks_obtained': marks,
            'message': 'Correction applied successfully'
        },
        status=status.HTTP_200_OK
    )
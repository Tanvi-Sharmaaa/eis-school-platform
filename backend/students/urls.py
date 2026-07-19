
from django.urls import path
from . import views

urlpatterns = [
    path('students/', views.student_list, name='student-list'),
    path('students/<str:admission_no>/', views.student_detail, name='student-detail'),
    path('summary/', views.summary, name='summary'),
    path('marks/corrections/', views.submit_correction, name='submit-correction'),
]
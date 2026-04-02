from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('courses/', views.course_list_view, name='course_list'),
    path('course/<slug:slug>/', views.course_detail_view, name='course_detail'),
    path('enroll/<int:course_id>/', views.enroll_course, name='enroll_course'),
    path('course/<slug:course_slug>/lesson/<slug:lesson_slug>/', views.lesson_view, name='lesson_detail'),
    path('lesson/complete/<int:lesson_id>/', views.mark_lesson_complete, name='mark_lesson_complete'),
    path('upload/', views.upload_file, name='upload_file'),
    path('download/<int:file_id>/', views.download_file, name='download_file'),
    path('review/<int:course_id>/', views.submit_review, name='submit_review'),
]
from django.urls import path
from . import views

urlpatterns = [
    path('', views.resources_home, name='resources_home'),
    path('upload/', views.upload_resource, name='upload_resource'),
    path('resource/<slug:slug>/', views.resource_detail, name='resource_detail'),
    path('download/<slug:slug>/', views.download_resource, name='download_resource'),
    path('rate/<slug:slug>/', views.rate_resource, name='rate_resource'),
    path('bookmark/<slug:slug>/', views.toggle_bookmark, name='toggle_bookmark'),
    path('api/modules/<int:subject_id>/', views.get_modules_by_subject, name='get_modules_by_subject'),
    path('my-resources/', views.my_resources, name='my_resources'),
    path('my-bookmarks/', views.my_bookmarks, name='my_bookmarks'),
    path('my-downloads/', views.my_downloads, name='my_downloads'),
]
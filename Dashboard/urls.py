from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('my-courses/', views.my_courses_view, name='my_courses'),
    path('notifications/', views.notifications_view, name='notifications'),
    path('notifications/mark-all-read/', views.mark_all_notifications_read, name='mark_all_notifications_read'),
    path('goals/', views.goals_view, name='goals'),
    path('goals/create/', views.create_goal, name='create_goal'),
    path('goals/<int:goal_id>/update/', views.update_goal_progress, name='update_goal_progress'),
    path('bookmarks/', views.bookmarks_view, name='bookmarks'),
    path('bookmarks/add/', views.add_bookmark, name='add_bookmark'),
    path('bookmarks/<int:bookmark_id>/remove/', views.remove_bookmark, name='remove_bookmark'),
    path('certificates/', views.certificates_view, name='certificates'),
    path('analytics/', views.analytics_view, name='analytics'),
    path('settings/', views.settings_view, name='dashboard_settings'),
]
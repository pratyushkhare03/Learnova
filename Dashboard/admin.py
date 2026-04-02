from django.contrib import admin
from .models import Dashboard, Notification, UserActivity, StudySession, UserGoal, Bookmark, Certificate

@admin.register(Dashboard)
class DashboardAdmin(admin.ModelAdmin):
    list_display = ('user', 'theme', 'language', 'email_notifications', 'push_notifications')
    list_filter = ('theme', 'language', 'email_notifications', 'push_notifications')
    search_fields = ('user__email',)

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'notification_type', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('user__email', 'title', 'message')

@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ('user', 'activity_type', 'description', 'timestamp')
    list_filter = ('activity_type', 'timestamp')
    search_fields = ('user__email', 'description')

@admin.register(StudySession)
class StudySessionAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'lesson', 'duration_minutes', 'is_active', 'start_time')
    list_filter = ('is_active', 'start_time')
    search_fields = ('user__email', 'course__title')

@admin.register(UserGoal)
class UserGoalAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'goal_type', 'progress_percentage', 'status', 'target_date')
    list_filter = ('goal_type', 'status', 'target_date')
    search_fields = ('user__email', 'title')

@admin.register(Bookmark)
class BookmarkAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'lesson', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__email', 'course__title', 'lesson__title')

@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'certificate_id', 'issued_at', 'is_valid')
    list_filter = ('is_valid', 'issued_at')
    search_fields = ('user__email', 'course__title', 'certificate_id')

from django.contrib import admin
from .models import SystemSettings, AdminLog, ContentModeration, SystemMetrics, Announcement, BackupLog, EmailTemplate

@admin.register(SystemSettings)
class SystemSettingsAdmin(admin.ModelAdmin):
    list_display = ('site_name', 'contact_email', 'allow_registration', 'require_email_verification')
    
    fieldsets = (
        ('Site Information', {
            'fields': ('site_name', 'site_description', 'site_logo', 'favicon', 'contact_email', 'support_phone')
        }),
        ('Feature Settings', {
            'fields': ('allow_registration', 'require_email_verification', 'enable_course_reviews', 
                      'enable_certificates', 'enable_file_uploads')
        }),
        ('File Upload Settings', {
            'fields': ('max_file_size_mb', 'allowed_file_types')
        }),
        ('Email Settings', {
            'fields': ('smtp_host', 'smtp_port', 'smtp_username', 'smtp_password', 'smtp_use_tls')
        }),
    )

@admin.register(AdminLog)
class AdminLogAdmin(admin.ModelAdmin):
    list_display = ('admin_user', 'action_type', 'target_model', 'description', 'timestamp')
    list_filter = ('action_type', 'timestamp')
    search_fields = ('admin_user__email', 'description', 'target_model')
    readonly_fields = ('timestamp',)

@admin.register(ContentModeration)
class ContentModerationAdmin(admin.ModelAdmin):
    list_display = ('content_type', 'content_id', 'submitted_by', 'status', 'reviewed_by', 'submitted_at')
    list_filter = ('content_type', 'status', 'submitted_at')
    search_fields = ('submitted_by__email', 'reviewed_by__email')

@admin.register(SystemMetrics)
class SystemMetricsAdmin(admin.ModelAdmin):
    list_display = ('metric_type', 'value', 'date')
    list_filter = ('metric_type', 'date')
    date_hierarchy = 'date'

@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('title', 'announcement_type', 'is_active', 'show_to_all_users', 'start_date', 'end_date')
    list_filter = ('announcement_type', 'is_active', 'show_to_all_users', 'start_date')
    search_fields = ('title', 'content')

@admin.register(BackupLog)
class BackupLogAdmin(admin.ModelAdmin):
    list_display = ('backup_type', 'status', 'file_size_mb', 'started_at', 'completed_at')
    list_filter = ('backup_type', 'status', 'started_at')
    readonly_fields = ('started_at',)

@admin.register(EmailTemplate)
class EmailTemplateAdmin(admin.ModelAdmin):
    list_display = ('template_type', 'subject', 'is_active', 'updated_at')
    list_filter = ('template_type', 'is_active', 'updated_at')
    search_fields = ('subject', 'html_content')

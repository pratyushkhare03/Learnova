from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator

User = get_user_model()

class SystemSettings(models.Model):
    """Global system settings"""
    
    site_name = models.CharField(max_length=100, default="Learnova")
    site_description = models.TextField(blank=True)
    site_logo = models.ImageField(upload_to='system/', blank=True, null=True)
    favicon = models.ImageField(upload_to='system/', blank=True, null=True)
    contact_email = models.EmailField(blank=True)
    support_phone = models.CharField(max_length=20, blank=True)
    
    # Feature toggles
    allow_registration = models.BooleanField(default=True)
    require_email_verification = models.BooleanField(default=True)
    enable_course_reviews = models.BooleanField(default=True)
    enable_certificates = models.BooleanField(default=True)
    enable_file_uploads = models.BooleanField(default=True)
    
    # File upload settings
    max_file_size_mb = models.PositiveIntegerField(default=100)
    allowed_file_types = models.TextField(
        default="pdf,doc,docx,ppt,pptx,xls,xlsx,txt,jpg,jpeg,png,gif,mp4,mp3",
        help_text="Comma-separated file extensions"
    )
    
    # Email settings
    smtp_host = models.CharField(max_length=255, blank=True)
    smtp_port = models.PositiveIntegerField(default=587)
    smtp_username = models.CharField(max_length=255, blank=True)
    smtp_password = models.CharField(max_length=255, blank=True)
    smtp_use_tls = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "System Settings"
        verbose_name_plural = "System Settings"
    
    def __str__(self):
        return f"System Settings - {self.site_name}"
    
    def save(self, *args, **kwargs):
        # Ensure only one instance exists
        if not self.pk and SystemSettings.objects.exists():
            raise ValueError("Only one SystemSettings instance is allowed")
        super().save(*args, **kwargs)

class AdminLog(models.Model):
    """Admin action logging"""
    
    ACTION_TYPES = (
        ('create', 'Create'),
        ('update', 'Update'),
        ('delete', 'Delete'),
        ('login', 'Login'),
        ('logout', 'Logout'),
        ('export', 'Export'),
        ('import', 'Import'),
        ('backup', 'Backup'),
        ('restore', 'Restore'),
        ('settings_change', 'Settings Change'),
    )
    
    admin_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='admin_logs')
    action_type = models.CharField(max_length=20, choices=ACTION_TYPES)
    target_model = models.CharField(max_length=100, blank=True)
    target_id = models.PositiveIntegerField(blank=True, null=True)
    description = models.TextField()
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.admin_user.email} - {self.get_action_type_display()}"

class ContentModeration(models.Model):
    """Content moderation queue"""
    
    STATUS_CHOICES = (
        ('pending', 'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('flagged', 'Flagged'),
    )
    
    CONTENT_TYPES = (
        ('course', 'Course'),
        ('lesson', 'Lesson'),
        ('review', 'Review'),
        ('comment', 'Comment'),
        ('file', 'File Upload'),
        ('profile', 'User Profile'),
    )
    
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPES)
    content_id = models.PositiveIntegerField()
    submitted_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='submitted_content')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_content')
    review_notes = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        ordering = ['-submitted_at']
    
    def __str__(self):
        return f"{self.get_content_type_display()} #{self.content_id} - {self.get_status_display()}"

class SystemMetrics(models.Model):
    """System performance and usage metrics"""
    
    METRIC_TYPES = (
        ('user_count', 'Total Users'),
        ('active_users', 'Active Users'),
        ('course_count', 'Total Courses'),
        ('enrollment_count', 'Total Enrollments'),
        ('lesson_completions', 'Lesson Completions'),
        ('file_uploads', 'File Uploads'),
        ('storage_usage', 'Storage Usage (MB)'),
        ('bandwidth_usage', 'Bandwidth Usage (MB)'),
    )
    
    metric_type = models.CharField(max_length=30, choices=METRIC_TYPES)
    value = models.BigIntegerField()
    date = models.DateField(default=timezone.now)
    notes = models.TextField(blank=True)
    
    class Meta:
        unique_together = ['metric_type', 'date']
        ordering = ['-date', 'metric_type']
    
    def __str__(self):
        return f"{self.get_metric_type_display()}: {self.value} ({self.date})"

class Announcement(models.Model):
    """System-wide announcements"""
    
    ANNOUNCEMENT_TYPES = (
        ('info', 'Information'),
        ('warning', 'Warning'),
        ('maintenance', 'Maintenance'),
        ('feature', 'New Feature'),
        ('promotion', 'Promotion'),
    )
    
    title = models.CharField(max_length=200)
    content = models.TextField()
    announcement_type = models.CharField(max_length=20, choices=ANNOUNCEMENT_TYPES, default='info')
    is_active = models.BooleanField(default=True)
    show_to_all_users = models.BooleanField(default=True)
    target_user_types = models.CharField(
        max_length=100, 
        blank=True,
        help_text="Comma-separated user types (student,instructor,admin)"
    )
    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title
    
    @property
    def is_current(self):
        now = timezone.now()
        if self.end_date:
            return self.start_date <= now <= self.end_date
        return self.start_date <= now

class BackupLog(models.Model):
    """Database backup logs"""
    
    STATUS_CHOICES = (
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    )
    
    backup_type = models.CharField(max_length=20, choices=[('full', 'Full'), ('incremental', 'Incremental')])
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='running')
    file_path = models.CharField(max_length=500, blank=True)
    file_size_mb = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    error_message = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True)
    
    class Meta:
        ordering = ['-started_at']
    
    def __str__(self):
        return f"{self.get_backup_type_display()} backup - {self.get_status_display()}"

class EmailTemplate(models.Model):
    """Email templates for system notifications"""
    
    TEMPLATE_TYPES = (
        ('welcome', 'Welcome Email'),
        ('email_verification', 'Email Verification'),
        ('password_reset', 'Password Reset'),
        ('course_enrollment', 'Course Enrollment'),
        ('lesson_reminder', 'Lesson Reminder'),
        ('certificate_issued', 'Certificate Issued'),
        ('course_completed', 'Course Completed'),
        ('assignment_due', 'Assignment Due'),
    )
    
    template_type = models.CharField(max_length=30, choices=TEMPLATE_TYPES, unique=True)
    subject = models.CharField(max_length=200)
    html_content = models.TextField()
    text_content = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.get_template_type_display()} Template"

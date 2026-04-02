from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta

User = get_user_model()

class Dashboard(models.Model):
    """User dashboard configuration"""
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='dashboard')
    theme = models.CharField(max_length=20, choices=[('light', 'Light'), ('dark', 'Dark')], default='light')
    language = models.CharField(max_length=10, default='en')
    timezone = models.CharField(max_length=50, default='UTC')
    email_notifications = models.BooleanField(default=True)
    push_notifications = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Dashboard - {self.user.email}"

class Notification(models.Model):
    """User notifications"""
    
    NOTIFICATION_TYPES = (
        ('course_update', 'Course Update'),
        ('new_lesson', 'New Lesson'),
        ('assignment_due', 'Assignment Due'),
        ('certificate_earned', 'Certificate Earned'),
        ('message', 'Message'),
        ('system', 'System'),
        ('promotion', 'Promotion'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES, default='system')
    is_read = models.BooleanField(default=False)
    action_url = models.URLField(blank=True, help_text="URL to redirect when notification is clicked")
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.user.email}"
    
    def mark_as_read(self):
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save()

class UserActivity(models.Model):
    """Track user activity for analytics"""
    
    ACTIVITY_TYPES = (
        ('login', 'Login'),
        ('logout', 'Logout'),
        ('course_view', 'Course View'),
        ('lesson_start', 'Lesson Start'),
        ('lesson_complete', 'Lesson Complete'),
        ('quiz_attempt', 'Quiz Attempt'),
        ('assignment_submit', 'Assignment Submit'),
        ('profile_update', 'Profile Update'),
        ('file_upload', 'File Upload'),
        ('file_download', 'File Download'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    activity_type = models.CharField(max_length=20, choices=ACTIVITY_TYPES)
    description = models.CharField(max_length=255, blank=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name_plural = "User Activities"
    
    def __str__(self):
        return f"{self.user.email} - {self.get_activity_type_display()}"

class StudySession(models.Model):
    """Track study sessions for analytics"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='study_sessions')
    course = models.ForeignKey('Core.Course', on_delete=models.CASCADE, related_name='study_sessions')
    lesson = models.ForeignKey('Core.Lesson', on_delete=models.CASCADE, blank=True, null=True)
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField(blank=True, null=True)
    duration_minutes = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.user.email} - {self.course.title} session"
    
    def end_session(self):
        if self.is_active:
            self.end_time = timezone.now()
            self.duration_minutes = int((self.end_time - self.start_time).total_seconds() / 60)
            self.is_active = False
            self.save()

class UserGoal(models.Model):
    """User learning goals"""
    
    GOAL_TYPES = (
        ('daily_study', 'Daily Study Time'),
        ('weekly_lessons', 'Weekly Lessons'),
        ('monthly_courses', 'Monthly Courses'),
        ('skill_mastery', 'Skill Mastery'),
        ('certification', 'Certification'),
    )
    
    STATUS_CHOICES = (
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('paused', 'Paused'),
        ('cancelled', 'Cancelled'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='goals')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    goal_type = models.CharField(max_length=20, choices=GOAL_TYPES)
    target_value = models.PositiveIntegerField(help_text="Target number (minutes, lessons, courses, etc.)")
    current_value = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    target_date = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.user.email} - {self.title}"
    
    @property
    def progress_percentage(self):
        if self.target_value > 0:
            return min(100, int((self.current_value / self.target_value) * 100))
        return 0
    
    @property
    def is_overdue(self):
        if self.target_date and self.status == 'active':
            return timezone.now().date() > self.target_date
        return False

class Bookmark(models.Model):
    """User bookmarks for courses and lessons"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookmarks')
    course = models.ForeignKey('Core.Course', on_delete=models.CASCADE, blank=True, null=True)
    lesson = models.ForeignKey('Core.Lesson', on_delete=models.CASCADE, blank=True, null=True)
    note = models.TextField(blank=True, help_text="Personal note about this bookmark")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = [['user', 'course'], ['user', 'lesson']]
    
    def __str__(self):
        if self.course:
            return f"{self.user.email} bookmarked {self.course.title}"
        elif self.lesson:
            return f"{self.user.email} bookmarked {self.lesson.title}"
        return f"Bookmark by {self.user.email}"

class Certificate(models.Model):
    """Course completion certificates"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='certificates')
    course = models.ForeignKey('Core.Course', on_delete=models.CASCADE, related_name='certificates')
    certificate_id = models.CharField(max_length=100, unique=True)
    issued_at = models.DateTimeField(auto_now_add=True)
    is_valid = models.BooleanField(default=True)
    pdf_file = models.FileField(upload_to='certificates/', blank=True, null=True)
    
    class Meta:
        unique_together = ['user', 'course']
    
    def __str__(self):
        return f"Certificate - {self.user.email} - {self.course.title}"

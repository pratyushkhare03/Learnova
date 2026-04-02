from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import FileExtensionValidator
from django.utils.text import slugify
import os
import uuid

User = get_user_model()

class Subject(models.Model):
    """Academic subjects"""
    
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20, unique=True)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)
    semester = models.PositiveIntegerField(help_text="Semester number (1-8)")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['semester', 'name']
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.code}-{self.name}")
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.code} - {self.name}"

class Module(models.Model):
    """Subject modules/units"""
    
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='modules')
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['subject', 'order', 'name']
        unique_together = ['subject', 'code']
    
    def __str__(self):
        return f"{self.subject.code} - {self.name}"

def upload_path(instance, filename):
    """Generate upload path for resources"""
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4().hex}.{ext}"
    return os.path.join('resources', str(instance.subject.semester), instance.subject.code, filename)

class Resource(models.Model):
    """Uploaded academic resources"""
    
    RESOURCE_TYPES = (
        ('notes', 'Notes'),
        ('assignment', 'Assignment'),
        ('question_paper', 'Question Paper'),
        ('solution', 'Solution'),
        ('presentation', 'Presentation'),
        ('book', 'Book/Reference'),
        ('other', 'Other'),
    )
    
    title = models.CharField(max_length=300)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='resources')
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='resources', blank=True, null=True)
    resource_type = models.CharField(max_length=20, choices=RESOURCE_TYPES, default='notes')
    
    # File information
    file = models.FileField(
        upload_to=upload_path,
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx', 'ppt', 'pptx', 'txt', 'jpg', 'jpeg', 'png'])]
    )
    file_size = models.PositiveIntegerField(help_text="File size in bytes")
    original_filename = models.CharField(max_length=255)
    
    # Metadata
    uploader = models.ForeignKey(User, on_delete=models.CASCADE, related_name='uploaded_resources')
    upload_date = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    
    # Engagement metrics
    download_count = models.PositiveIntegerField(default=0)
    view_count = models.PositiveIntegerField(default=0)
    
    # Additional fields
    tags = models.CharField(max_length=500, blank=True, help_text="Comma-separated tags")
    academic_year = models.CharField(max_length=20, blank=True, help_text="e.g., 2024-25")
    
    class Meta:
        ordering = ['-upload_date']
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.title}-{uuid.uuid4().hex[:8]}")
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.title
    
    @property
    def file_size_mb(self):
        return round(self.file_size / (1024 * 1024), 2)
    
    @property
    def file_extension(self):
        return self.original_filename.split('.')[-1].upper()

class ResourceRating(models.Model):
    """Resource ratings and reviews"""
    
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name='ratings')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resource_ratings')
    rating = models.PositiveIntegerField(choices=[(i, i) for i in range(1, 6)])  # 1-5 stars
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['resource', 'user']
    
    def __str__(self):
        return f"{self.resource.title} - {self.rating} stars"

class ResourceDownload(models.Model):
    """Track resource downloads"""
    
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name='downloads')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resource_downloads')
    downloaded_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    
    class Meta:
        ordering = ['-downloaded_at']
    
    def __str__(self):
        return f"{self.user.username} downloaded {self.resource.title}"

class ResourceBookmark(models.Model):
    """User bookmarks for resources"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resource_bookmarks')
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name='bookmarks')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'resource']
    
    def __str__(self):
        return f"{self.user.username} bookmarked {self.resource.title}"

class ResourceReport(models.Model):
    """Report inappropriate or incorrect resources"""
    
    REPORT_REASONS = (
        ('inappropriate', 'Inappropriate Content'),
        ('copyright', 'Copyright Violation'),
        ('incorrect', 'Incorrect Information'),
        ('spam', 'Spam'),
        ('other', 'Other'),
    )
    
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name='reports')
    reporter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resource_reports')
    reason = models.CharField(max_length=20, choices=REPORT_REASONS)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_resolved = models.BooleanField(default=False)
    resolved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='resolved_reports')
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ['resource', 'reporter']
    
    def __str__(self):
        return f"Report: {self.resource.title} - {self.reason}"
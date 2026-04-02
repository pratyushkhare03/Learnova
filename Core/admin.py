from django.contrib import admin
from .models import Category, Course, Module, Lesson, FileUpload, Enrollment, LessonProgress, Review

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}

class ModuleInline(admin.TabularInline):
    model = Module
    extra = 1

class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 1

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'instructor', 'category', 'difficulty_level', 'price', 'status', 'is_featured')
    list_filter = ('status', 'difficulty_level', 'category', 'is_featured', 'created_at')
    search_fields = ('title', 'description', 'instructor__email')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [ModuleInline]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'slug', 'description', 'short_description', 'instructor', 'category')
        }),
        ('Media', {
            'fields': ('thumbnail', 'video_preview')
        }),
        ('Course Details', {
            'fields': ('difficulty_level', 'duration_hours', 'price', 'is_free', 'prerequisites', 'learning_outcomes')
        }),
        ('Status', {
            'fields': ('status', 'is_featured')
        }),
    )

@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'order', 'is_published')
    list_filter = ('is_published', 'created_at')
    search_fields = ('title', 'course__title')
    inlines = [LessonInline]

@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('title', 'module', 'lesson_type', 'duration_minutes', 'order', 'is_published')
    list_filter = ('lesson_type', 'is_published', 'is_free_preview', 'created_at')
    search_fields = ('title', 'content', 'module__title')

@admin.register(FileUpload)
class FileUploadAdmin(admin.ModelAdmin):
    list_display = ('original_filename', 'uploaded_by', 'file_type', 'file_size_mb', 'is_public', 'uploaded_at')
    list_filter = ('file_type', 'is_public', 'uploaded_at')
    search_fields = ('original_filename', 'uploaded_by__email')

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'progress_percentage', 'is_active', 'enrolled_at')
    list_filter = ('is_active', 'enrolled_at', 'certificate_issued')
    search_fields = ('student__email', 'course__title')

@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display = ('enrollment', 'lesson', 'is_completed', 'time_spent_minutes', 'last_accessed')
    list_filter = ('is_completed', 'last_accessed')
    search_fields = ('enrollment__student__email', 'lesson__title')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('course', 'student', 'rating', 'title', 'is_approved', 'created_at')
    list_filter = ('rating', 'is_approved', 'created_at')
    search_fields = ('course__title', 'student__email', 'title', 'comment')

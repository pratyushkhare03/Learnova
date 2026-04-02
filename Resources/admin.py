from django.contrib import admin
from .models import Subject, Module, Resource, ResourceRating, ResourceDownload, ResourceBookmark, ResourceReport

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'semester', 'is_active', 'created_at']
    list_filter = ['semester', 'is_active']
    search_fields = ['name', 'code']
    prepopulated_fields = {'slug': ('code', 'name')}

@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'subject', 'order', 'is_active']
    list_filter = ['subject', 'is_active']
    search_fields = ['name', 'code']
    ordering = ['subject', 'order']

@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ['title', 'subject', 'resource_type', 'uploader', 'upload_date', 'is_approved', 'download_count']
    list_filter = ['resource_type', 'subject', 'is_approved', 'upload_date']
    search_fields = ['title', 'description', 'tags']
    readonly_fields = ['slug', 'download_count', 'view_count', 'upload_date']
    actions = ['approve_resources', 'reject_resources']
    
    def approve_resources(self, request, queryset):
        queryset.update(is_approved=True)
        self.message_user(request, f'{queryset.count()} resources approved.')
    approve_resources.short_description = 'Approve selected resources'
    
    def reject_resources(self, request, queryset):
        queryset.update(is_approved=False)
        self.message_user(request, f'{queryset.count()} resources rejected.')
    reject_resources.short_description = 'Reject selected resources'

@admin.register(ResourceRating)
class ResourceRatingAdmin(admin.ModelAdmin):
    list_display = ['resource', 'user', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['resource__title', 'user__email']

@admin.register(ResourceDownload)
class ResourceDownloadAdmin(admin.ModelAdmin):
    list_display = ['resource', 'user', 'downloaded_at', 'ip_address']
    list_filter = ['downloaded_at']
    search_fields = ['resource__title', 'user__email']
    readonly_fields = ['downloaded_at']

@admin.register(ResourceBookmark)
class ResourceBookmarkAdmin(admin.ModelAdmin):
    list_display = ['resource', 'user', 'created_at']
    list_filter = ['created_at']
    search_fields = ['resource__title', 'user__email']

@admin.register(ResourceReport)
class ResourceReportAdmin(admin.ModelAdmin):
    list_display = ['resource', 'reporter', 'reason', 'is_resolved', 'created_at']
    list_filter = ['reason', 'is_resolved', 'created_at']
    search_fields = ['resource__title', 'reporter__email']
    actions = ['mark_resolved']
    
    def mark_resolved(self, request, queryset):
        queryset.update(is_resolved=True, resolved_by=request.user)
        self.message_user(request, f'{queryset.count()} reports marked as resolved.')
    mark_resolved.short_description = 'Mark selected reports as resolved'

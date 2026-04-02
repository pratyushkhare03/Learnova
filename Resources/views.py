from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse, Http404
from django.views.decorators.csrf import csrf_exempt
from django.core.paginator import Paginator
from django.db.models import Q, Avg, Count
from django.utils import timezone
from django.conf import settings
from .models import Subject, Module, Resource, ResourceRating, ResourceDownload, ResourceBookmark
import os
import json

def resources_home(request):
    """Resources home page with search and filters"""
    # Get filter parameters
    search = request.GET.get('search', '')
    subject_id = request.GET.get('subject')
    module_id = request.GET.get('module')
    semester = request.GET.get('semester')
    resource_type = request.GET.get('type')
    sort_by = request.GET.get('sort', '-upload_date')
    
    # Base queryset
    resources = Resource.objects.filter(is_approved=True)
    
    # Apply filters
    if search:
        resources = resources.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search) |
            Q(tags__icontains=search) |
            Q(subject__name__icontains=search) |
            Q(uploader__first_name__icontains=search) |
            Q(uploader__last_name__icontains=search)
        )
    
    if subject_id:
        resources = resources.filter(subject_id=subject_id)
    
    if module_id:
        resources = resources.filter(module_id=module_id)
    
    if semester:
        resources = resources.filter(subject__semester=semester)
    
    if resource_type:
        resources = resources.filter(resource_type=resource_type)
    
    # Sorting
    if sort_by == 'popular':
        resources = resources.order_by('-download_count', '-view_count')
    elif sort_by == 'rating':
        resources = resources.annotate(avg_rating=Avg('ratings__rating')).order_by('-avg_rating')
    elif sort_by == 'title':
        resources = resources.order_by('title')
    else:
        resources = resources.order_by('-upload_date')
    
    # Pagination
    paginator = Paginator(resources, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get data for filters
    subjects = Subject.objects.filter(is_active=True).order_by('semester', 'name')
    modules = Module.objects.filter(is_active=True).order_by('subject', 'order')
    
    # Get modules for selected subject (for AJAX)
    selected_subject_modules = []
    if subject_id:
        selected_subject_modules = Module.objects.filter(subject_id=subject_id, is_active=True)
    
    context = {
        'page_obj': page_obj,
        'subjects': subjects,
        'modules': modules,
        'selected_subject_modules': selected_subject_modules,
        'current_search': search,
        'current_subject': subject_id,
        'current_module': module_id,
        'current_semester': semester,
        'current_type': resource_type,
        'current_sort': sort_by,
        'resource_types': Resource.RESOURCE_TYPES,
        'total_resources': resources.count(),
    }
    
    return render(request, 'Resources/home.html', context)

@login_required
def upload_resource(request):
    """Upload a new resource"""
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description', '')
        subject_id = request.POST.get('subject')
        module_id = request.POST.get('module')
        resource_type = request.POST.get('resource_type', 'notes')
        tags = request.POST.get('tags', '')
        academic_year = request.POST.get('academic_year', '')
        uploaded_file = request.FILES.get('file')
        
        if not all([title, subject_id, uploaded_file]):
            messages.error(request, 'Please fill in all required fields.')
            return redirect('upload_resource')
        
        try:
            subject = Subject.objects.get(id=subject_id, is_active=True)
            module = None
            if module_id:
                module = Module.objects.get(id=module_id, subject=subject, is_active=True)
            
            # Validate file size (50MB limit)
            if uploaded_file.size > 50 * 1024 * 1024:
                messages.error(request, 'File size must be less than 50MB.')
                return redirect('upload_resource')
            
            # Create resource
            resource = Resource.objects.create(
                title=title,
                description=description,
                subject=subject,
                module=module,
                resource_type=resource_type,
                file=uploaded_file,
                file_size=uploaded_file.size,
                original_filename=uploaded_file.name,
                uploader=request.user,
                tags=tags,
                academic_year=academic_year
            )
            
            messages.success(request, f'Resource "{title}" uploaded successfully!')
            return redirect('resource_detail', slug=resource.slug)
            
        except Subject.DoesNotExist:
            messages.error(request, 'Invalid subject selected.')
        except Module.DoesNotExist:
            messages.error(request, 'Invalid module selected.')
        except Exception as e:
            messages.error(request, f'Error uploading resource: {str(e)}')
        
        return redirect('upload_resource')
    
    # GET request - show upload form
    subjects = Subject.objects.filter(is_active=True).order_by('semester', 'name')
    
    context = {
        'subjects': subjects,
        'resource_types': Resource.RESOURCE_TYPES,
    }
    
    return render(request, 'Resources/upload.html', context)

def resource_detail(request, slug):
    """Resource detail view"""
    resource = get_object_or_404(Resource, slug=slug, is_approved=True)
    
    # Increment view count
    resource.view_count += 1
    resource.save(update_fields=['view_count'])
    
    # Get user's rating if authenticated
    user_rating = None
    if request.user.is_authenticated:
        try:
            user_rating = ResourceRating.objects.get(resource=resource, user=request.user)
        except ResourceRating.DoesNotExist:
            pass
    
    # Get ratings and reviews
    ratings = resource.ratings.all().order_by('-created_at')[:10]
    avg_rating = ratings.aggregate(Avg('rating'))['rating__avg'] or 0
    
    # Check if user has bookmarked this resource
    is_bookmarked = False
    if request.user.is_authenticated:
        is_bookmarked = ResourceBookmark.objects.filter(user=request.user, resource=resource).exists()
    
    # Related resources
    related_resources = Resource.objects.filter(
        subject=resource.subject,
        is_approved=True
    ).exclude(id=resource.id)[:6]
    
    context = {
        'resource': resource,
        'user_rating': user_rating,
        'ratings': ratings,
        'avg_rating': round(avg_rating, 1),
        'is_bookmarked': is_bookmarked,
        'related_resources': related_resources,
    }
    
    return render(request, 'Resources/detail.html', context)

@login_required
def download_resource(request, slug):
    """Download a resource file"""
    resource = get_object_or_404(Resource, slug=slug, is_approved=True)
    
    # Record download
    ResourceDownload.objects.create(
        resource=resource,
        user=request.user,
        ip_address=request.META.get('REMOTE_ADDR')
    )
    
    # Increment download count
    resource.download_count += 1
    resource.save(update_fields=['download_count'])
    
    # Serve file
    file_path = resource.file.path
    if os.path.exists(file_path):
        with open(file_path, 'rb') as fh:
            response = HttpResponse(fh.read(), content_type='application/octet-stream')
            response['Content-Disposition'] = f'attachment; filename="{resource.original_filename}"'
            return response
    
    raise Http404("File not found")

@login_required
@csrf_exempt
def rate_resource(request, slug):
    """Rate a resource"""
    if request.method == 'POST':
        resource = get_object_or_404(Resource, slug=slug, is_approved=True)
        
        try:
            data = json.loads(request.body)
            rating_value = int(data.get('rating', 0))
            comment = data.get('comment', '').strip()
            
            if not (1 <= rating_value <= 5):
                return JsonResponse({'success': False, 'error': 'Invalid rating value'})
            
            # Create or update rating
            rating, created = ResourceRating.objects.update_or_create(
                resource=resource,
                user=request.user,
                defaults={
                    'rating': rating_value,
                    'comment': comment
                }
            )
            
            # Calculate new average rating
            avg_rating = resource.ratings.aggregate(Avg('rating'))['rating__avg'] or 0
            
            return JsonResponse({
                'success': True,
                'message': 'Rating submitted successfully!',
                'avg_rating': round(avg_rating, 1),
                'total_ratings': resource.ratings.count()
            })
            
        except (ValueError, json.JSONDecodeError):
            return JsonResponse({'success': False, 'error': 'Invalid data'})
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

@login_required
@csrf_exempt
def toggle_bookmark(request, slug):
    """Toggle bookmark for a resource"""
    if request.method == 'POST':
        resource = get_object_or_404(Resource, slug=slug, is_approved=True)
        
        bookmark, created = ResourceBookmark.objects.get_or_create(
            user=request.user,
            resource=resource
        )
        
        if not created:
            bookmark.delete()
            bookmarked = False
            message = 'Bookmark removed'
        else:
            bookmarked = True
            message = 'Resource bookmarked'
        
        return JsonResponse({
            'success': True,
            'bookmarked': bookmarked,
            'message': message
        })
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

def get_modules_by_subject(request, subject_id):
    """AJAX endpoint to get modules for a subject"""
    try:
        modules = Module.objects.filter(subject_id=subject_id, is_active=True).order_by('order')
        modules_data = [{'id': m.id, 'name': m.name} for m in modules]
        return JsonResponse({'success': True, 'modules': modules_data})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

@login_required
def my_resources(request):
    """User's uploaded resources"""
    resources = Resource.objects.filter(uploader=request.user).order_by('-upload_date')
    
    # Pagination
    paginator = Paginator(resources, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    
    return render(request, 'Resources/my_resources.html', context)

@login_required
def my_bookmarks(request):
    """User's bookmarked resources"""
    bookmarks = ResourceBookmark.objects.filter(user=request.user).order_by('-created_at')
    
    # Pagination
    paginator = Paginator(bookmarks, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    
    return render(request, 'Resources/bookmarks.html', context)

@login_required
def my_downloads(request):
    """User's download history"""
    downloads = ResourceDownload.objects.filter(user=request.user).order_by('-downloaded_at')
    
    # Pagination
    paginator = Paginator(downloads, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    
    return render(request, 'Resources/downloads.html', context)
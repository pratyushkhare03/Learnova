from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse, Http404
from django.views.decorators.csrf import csrf_exempt
from django.core.paginator import Paginator
from django.db.models import Q, Avg
from .models import Course, Category, Lesson, Module, FileUpload, Enrollment, LessonProgress, Review
from django.utils import timezone
import os
import mimetypes
from django.conf import settings

def home_view(request):
    """Home page view"""
    featured_courses = Course.objects.filter(status='published', is_featured=True)[:6]
    categories = Category.objects.filter(is_active=True)[:8]
    
    context = {
        'featured_courses': featured_courses,
        'categories': categories,
    }
    return render(request, 'core/home.html', context)

def course_list_view(request):
    """Course listing view with filters"""
    courses = Course.objects.filter(status='published')
    categories = Category.objects.filter(is_active=True)
    
    # Filters
    category_id = request.GET.get('category')
    difficulty = request.GET.get('difficulty')
    search = request.GET.get('search')
    sort_by = request.GET.get('sort', 'created_at')
    
    if category_id:
        courses = courses.filter(category_id=category_id)
    
    if difficulty:
        courses = courses.filter(difficulty_level=difficulty)
    
    if search:
        courses = courses.filter(
            Q(title__icontains=search) | 
            Q(description__icontains=search) |
            Q(instructor__first_name__icontains=search) |
            Q(instructor__last_name__icontains=search)
        )
    
    # Sorting
    if sort_by == 'price_low':
        courses = courses.order_by('price')
    elif sort_by == 'price_high':
        courses = courses.order_by('-price')
    elif sort_by == 'rating':
        courses = courses.annotate(avg_rating=Avg('reviews__rating')).order_by('-avg_rating')
    else:
        courses = courses.order_by('-created_at')
    
    # Pagination
    paginator = Paginator(courses, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'categories': categories,
        'current_category': category_id,
        'current_difficulty': difficulty,
        'current_search': search,
        'current_sort': sort_by,
    }
    return render(request, 'core/course_list.html', context)

def course_detail_view(request, slug):
    """Course detail view"""
    course = get_object_or_404(Course, slug=slug, status='published')
    modules = course.modules.filter(is_published=True).prefetch_related('lessons')
    reviews = course.reviews.filter(is_approved=True)[:10]
    
    is_enrolled = False
    enrollment = None
    if request.user.is_authenticated:
        try:
            enrollment = Enrollment.objects.get(student=request.user, course=course)
            is_enrolled = True
        except Enrollment.DoesNotExist:
            pass
    
    context = {
        'course': course,
        'modules': modules,
        'reviews': reviews,
        'is_enrolled': is_enrolled,
        'enrollment': enrollment,
    }
    return render(request, 'core/course_detail.html', context)

@login_required
def enroll_course(request, course_id):
    """Enroll in a course"""
    course = get_object_or_404(Course, id=course_id, status='published')
    
    enrollment, created = Enrollment.objects.get_or_create(
        student=request.user,
        course=course
    )
    
    if created:
        messages.success(request, f'Successfully enrolled in {course.title}!')
    else:
        messages.info(request, f'You are already enrolled in {course.title}.')
    
    return redirect('course_detail', slug=course.slug)

@login_required
def lesson_view(request, course_slug, lesson_slug):
    """Individual lesson view"""
    course = get_object_or_404(Course, slug=course_slug, status='published')
    lesson = get_object_or_404(Lesson, slug=lesson_slug, module__course=course)
    
    # Check enrollment
    try:
        enrollment = Enrollment.objects.get(student=request.user, course=course, is_active=True)
    except Enrollment.DoesNotExist:
        messages.error(request, 'You must be enrolled in this course to access lessons.')
        return redirect('course_detail', slug=course_slug)
    
    # Get or create lesson progress
    progress, created = LessonProgress.objects.get_or_create(
        enrollment=enrollment,
        lesson=lesson
    )
    
    # Get all lessons in the course for navigation
    all_lessons = Lesson.objects.filter(
        module__course=course,
        module__is_published=True,
        is_published=True
    ).order_by('module__order', 'order')
    
    context = {
        'course': course,
        'lesson': lesson,
        'progress': progress,
        'all_lessons': all_lessons,
        'enrollment': enrollment,
    }
    return render(request, 'core/lesson_detail.html', context)

@login_required
@csrf_exempt
def mark_lesson_complete(request, lesson_id):
    """Mark a lesson as complete"""
    if request.method == 'POST':
        lesson = get_object_or_404(Lesson, id=lesson_id)
        
        try:
            enrollment = Enrollment.objects.get(
                student=request.user,
                course=lesson.module.course,
                is_active=True
            )
            
            progress, created = LessonProgress.objects.get_or_create(
                enrollment=enrollment,
                lesson=lesson
            )
            
            progress.is_completed = True
            progress.completed_at = timezone.now()
            progress.save()
            
            # Update course progress
            total_lessons = Lesson.objects.filter(
                module__course=lesson.module.course,
                module__is_published=True,
                is_published=True
            ).count()
            
            completed_lessons = LessonProgress.objects.filter(
                enrollment=enrollment,
                is_completed=True
            ).count()
            
            enrollment.progress_percentage = int((completed_lessons / total_lessons) * 100)
            enrollment.save()
            
            return JsonResponse({'success': True, 'progress': enrollment.progress_percentage})
            
        except Enrollment.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Not enrolled'})
    
    return JsonResponse({'success': False, 'error': 'Invalid request'})

@login_required
@csrf_exempt
def upload_file(request):
    """Handle file uploads"""
    if request.method == 'POST' and request.FILES.get('file'):
        uploaded_file = request.FILES['file']
        lesson_id = request.POST.get('lesson_id')
        
        # Validate file size (100MB limit)
        if uploaded_file.size > 100 * 1024 * 1024:
            return JsonResponse({'success': False, 'error': 'File too large. Maximum size is 100MB.'})
        
        # Determine file type
        file_type = 'other'
        content_type = uploaded_file.content_type
        
        if content_type.startswith('image/'):
            file_type = 'image'
        elif content_type.startswith('video/'):
            file_type = 'video'
        elif content_type.startswith('audio/'):
            file_type = 'audio'
        elif content_type in ['application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document']:
            file_type = 'document'
        elif content_type in ['application/zip', 'application/x-rar-compressed']:
            file_type = 'archive'
        
        # Create file upload record
        file_upload = FileUpload.objects.create(
            uploaded_by=request.user,
            file=uploaded_file,
            original_filename=uploaded_file.name,
            file_type=file_type,
            file_size=uploaded_file.size,
            description=request.POST.get('description', ''),
            is_public=request.POST.get('is_public') == 'true'
        )
        
        # Associate with lesson if provided
        if lesson_id:
            try:
                lesson = Lesson.objects.get(id=lesson_id)
                file_upload.lesson = lesson
                file_upload.save()
            except Lesson.DoesNotExist:
                pass
        
        return JsonResponse({
            'success': True,
            'file_id': file_upload.id,
            'filename': file_upload.original_filename,
            'file_url': file_upload.file.url
        })
    
    return JsonResponse({'success': False, 'error': 'No file provided'})

@login_required
def download_file(request, file_id):
    """Handle file downloads"""
    file_upload = get_object_or_404(FileUpload, id=file_id)
    
    # Check permissions
    if not file_upload.is_public and file_upload.uploaded_by != request.user:
        # Check if user is enrolled in the course (if file is associated with a lesson)
        if file_upload.lesson:
            try:
                Enrollment.objects.get(
                    student=request.user,
                    course=file_upload.lesson.module.course,
                    is_active=True
                )
            except Enrollment.DoesNotExist:
                raise Http404("File not found")
        else:
            raise Http404("File not found")
    
    # Serve the file
    file_path = file_upload.file.path
    if os.path.exists(file_path):
        with open(file_path, 'rb') as fh:
            response = HttpResponse(fh.read(), content_type=mimetypes.guess_type(file_path)[0])
            response['Content-Disposition'] = f'attachment; filename="{file_upload.original_filename}"'
            return response
    
    raise Http404("File not found")

@login_required
def submit_review(request, course_id):
    """Submit course review"""
    if request.method == 'POST':
        course = get_object_or_404(Course, id=course_id)
        
        # Check if user is enrolled
        try:
            enrollment = Enrollment.objects.get(student=request.user, course=course, is_active=True)
        except Enrollment.DoesNotExist:
            messages.error(request, 'You must be enrolled in this course to leave a review.')
            return redirect('course_detail', slug=course.slug)
        
        rating = int(request.POST.get('rating', 5))
        title = request.POST.get('title', '')
        comment = request.POST.get('comment', '')
        
        review, created = Review.objects.update_or_create(
            course=course,
            student=request.user,
            defaults={
                'rating': rating,
                'title': title,
                'comment': comment
            }
        )
        
        if created:
            messages.success(request, 'Review submitted successfully!')
        else:
            messages.success(request, 'Review updated successfully!')
        
        return redirect('course_detail', slug=course.slug)
    
    return redirect('course_list')
def home(request):
    return render(request, 'Core/home.html')
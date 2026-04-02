from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Count, Avg, Sum
from django.utils import timezone
from datetime import timedelta, datetime
from .models import Dashboard, Notification, UserActivity, StudySession, UserGoal, Bookmark, Certificate
from Core.models import Course, Enrollment, LessonProgress
from django.core.paginator import Paginator

@login_required
def dashboard_view(request):
    """Main dashboard view"""
    user = request.user
    
    # Get or create dashboard settings
    dashboard_settings, created = Dashboard.objects.get_or_create(user=user)
    
    # Get user statistics
    enrollments = Enrollment.objects.filter(student=user, is_active=True)
    total_courses = enrollments.count()
    completed_courses = enrollments.filter(progress_percentage=100).count()
    in_progress_courses = enrollments.filter(progress_percentage__gt=0, progress_percentage__lt=100).count()
    
    # Recent activity
    recent_activities = UserActivity.objects.filter(user=user)[:10]
    
    # Notifications
    unread_notifications = Notification.objects.filter(user=user, is_read=False)[:5]
    
    # Study time this week
    week_start = timezone.now() - timedelta(days=7)
    study_sessions = StudySession.objects.filter(
        user=user,
        start_time__gte=week_start,
        is_active=False
    )
    total_study_time = study_sessions.aggregate(Sum('duration_minutes'))['duration_minutes__sum'] or 0
    
    # Active goals
    active_goals = UserGoal.objects.filter(user=user, status='active')[:3]
    
    # Recent courses
    recent_courses = enrollments.order_by('-enrolled_at')[:4]
    
    context = {
        'dashboard_settings': dashboard_settings,
        'total_courses': total_courses,
        'completed_courses': completed_courses,
        'in_progress_courses': in_progress_courses,
        'recent_activities': recent_activities,
        'unread_notifications': unread_notifications,
        'total_study_time': total_study_time,
        'active_goals': active_goals,
        'recent_courses': recent_courses,
    }
    
    return render(request, 'dashboard/dashboard.html', context)

@login_required
def my_courses_view(request):
    """User's enrolled courses"""
    enrollments = Enrollment.objects.filter(student=request.user, is_active=True).order_by('-enrolled_at')
    
    # Filter by status
    status_filter = request.GET.get('status', 'all')
    if status_filter == 'completed':
        enrollments = enrollments.filter(progress_percentage=100)
    elif status_filter == 'in_progress':
        enrollments = enrollments.filter(progress_percentage__gt=0, progress_percentage__lt=100)
    elif status_filter == 'not_started':
        enrollments = enrollments.filter(progress_percentage=0)
    
    # Pagination
    paginator = Paginator(enrollments, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'status_filter': status_filter,
    }
    
    return render(request, 'dashboard/my_courses.html', context)

@login_required
def notifications_view(request):
    """User notifications"""
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
    
    # Mark as read if requested
    if request.GET.get('mark_read'):
        notification_id = request.GET.get('mark_read')
        try:
            notification = notifications.get(id=notification_id)
            notification.mark_as_read()
        except Notification.DoesNotExist:
            pass
    
    # Pagination
    paginator = Paginator(notifications, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    
    return render(request, 'dashboard/notifications.html', context)

@login_required
def mark_all_notifications_read(request):
    """Mark all notifications as read"""
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True, read_at=timezone.now())
    messages.success(request, 'All notifications marked as read.')
    return redirect('notifications')

@login_required
def goals_view(request):
    """User learning goals"""
    goals = UserGoal.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'goals': goals,
    }
    
    return render(request, 'dashboard/goals.html', context)

@login_required
def create_goal(request):
    """Create a new learning goal"""
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description', '')
        goal_type = request.POST.get('goal_type')
        target_value = int(request.POST.get('target_value', 1))
        target_date = request.POST.get('target_date')
        
        goal = UserGoal.objects.create(
            user=request.user,
            title=title,
            description=description,
            goal_type=goal_type,
            target_value=target_value,
            target_date=target_date if target_date else None
        )
        
        messages.success(request, 'Goal created successfully!')
        return redirect('goals')
    
    return render(request, 'dashboard/create_goal.html')

@login_required
def update_goal_progress(request, goal_id):
    """Update goal progress"""
    goal = get_object_or_404(UserGoal, id=goal_id, user=request.user)
    
    if request.method == 'POST':
        current_value = int(request.POST.get('current_value', goal.current_value))
        goal.current_value = current_value
        
        if goal.current_value >= goal.target_value:
            goal.status = 'completed'
            goal.completed_at = timezone.now()
        
        goal.save()
        messages.success(request, 'Goal progress updated!')
    
    return redirect('goals')

@login_required
def bookmarks_view(request):
    """User bookmarks"""
    bookmarks = Bookmark.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'bookmarks': bookmarks,
    }
    
    return render(request, 'dashboard/bookmarks.html', context)

@login_required
def add_bookmark(request):
    """Add bookmark"""
    if request.method == 'POST':
        course_id = request.POST.get('course_id')
        lesson_id = request.POST.get('lesson_id')
        note = request.POST.get('note', '')
        
        bookmark_data = {
            'user': request.user,
            'note': note
        }
        
        if course_id:
            bookmark_data['course_id'] = course_id
        if lesson_id:
            bookmark_data['lesson_id'] = lesson_id
        
        bookmark, created = Bookmark.objects.get_or_create(**bookmark_data)
        
        if created:
            return JsonResponse({'success': True, 'message': 'Bookmark added!'})
        else:
            return JsonResponse({'success': False, 'message': 'Already bookmarked!'})
    
    return JsonResponse({'success': False, 'message': 'Invalid request'})

@login_required
def remove_bookmark(request, bookmark_id):
    """Remove bookmark"""
    bookmark = get_object_or_404(Bookmark, id=bookmark_id, user=request.user)
    bookmark.delete()
    messages.success(request, 'Bookmark removed!')
    return redirect('bookmarks')

@login_required
def certificates_view(request):
    """User certificates"""
    certificates = Certificate.objects.filter(user=request.user, is_valid=True).order_by('-issued_at')
    
    context = {
        'certificates': certificates,
    }
    
    return render(request, 'dashboard/certificates.html', context)

@login_required
def analytics_view(request):
    """User learning analytics"""
    user = request.user
    
    # Study time analytics
    last_30_days = timezone.now() - timedelta(days=30)
    study_sessions = StudySession.objects.filter(
        user=user,
        start_time__gte=last_30_days,
        is_active=False
    )
    
    # Daily study time for the last 30 days
    daily_study_time = {}
    for i in range(30):
        date = (timezone.now() - timedelta(days=i)).date()
        daily_sessions = study_sessions.filter(start_time__date=date)
        total_minutes = daily_sessions.aggregate(Sum('duration_minutes'))['duration_minutes__sum'] or 0
        daily_study_time[date.strftime('%Y-%m-%d')] = total_minutes
    
    # Course progress
    enrollments = Enrollment.objects.filter(student=user, is_active=True)
    course_progress = []
    for enrollment in enrollments:
        course_progress.append({
            'course': enrollment.course.title,
            'progress': enrollment.progress_percentage
        })
    
    # Activity breakdown
    activities = UserActivity.objects.filter(
        user=user,
        timestamp__gte=last_30_days
    ).values('activity_type').annotate(count=Count('id'))
    
    context = {
        'daily_study_time': daily_study_time,
        'course_progress': course_progress,
        'activities': activities,
        'total_study_sessions': study_sessions.count(),
        'total_study_time': study_sessions.aggregate(Sum('duration_minutes'))['duration_minutes__sum'] or 0,
    }
    
    return render(request, 'dashboard/analytics.html', context)

@login_required
def settings_view(request):
    """Dashboard settings"""
    dashboard_settings, created = Dashboard.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        dashboard_settings.theme = request.POST.get('theme', 'light')
        dashboard_settings.language = request.POST.get('language', 'en')
        dashboard_settings.timezone = request.POST.get('timezone', 'UTC')
        dashboard_settings.email_notifications = request.POST.get('email_notifications') == 'on'
        dashboard_settings.push_notifications = request.POST.get('push_notifications') == 'on'
        dashboard_settings.save()
        
        messages.success(request, 'Settings updated successfully!')
        return redirect('dashboard_settings')
    
    context = {
        'dashboard_settings': dashboard_settings,
    }
    
    return render(request, 'dashboard/settings.html', context)
def home(request):  
    return render(request, 'Dashboard/home.html')
def upload(request):
    return render(request, 'Dashboard/upload.html')
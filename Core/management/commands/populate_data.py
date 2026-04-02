from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from Core.models import Category, Course, Module, Lesson
from Dashboard.models import Notification, UserGoal
import random

User = get_user_model()

class Command(BaseCommand):
    help = 'Populate the database with sample data'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')
        
        # Create categories
        categories_data = [
            {'name': 'Web Development', 'description': 'Learn modern web development technologies', 'icon': 'fa-code', 'color': '#3b82f6'},
            {'name': 'Data Science', 'description': 'Master data analysis and machine learning', 'icon': 'fa-chart-bar', 'color': '#10b981'},
            {'name': 'Mobile Development', 'description': 'Build mobile apps for iOS and Android', 'icon': 'fa-mobile-alt', 'color': '#f59e0b'},
            {'name': 'Design', 'description': 'UI/UX design and graphic design courses', 'icon': 'fa-paint-brush', 'color': '#ef4444'},
            {'name': 'Business', 'description': 'Business skills and entrepreneurship', 'icon': 'fa-briefcase', 'color': '#8b5cf6'},
            {'name': 'Marketing', 'description': 'Digital marketing and social media', 'icon': 'fa-bullhorn', 'color': '#06b6d4'},
        ]
        
        categories = []
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults=cat_data
            )
            categories.append(category)
            if created:
                self.stdout.write(f'Created category: {category.name}')
        
        # Create instructors
        instructors_data = [
            {'email': 'john.doe@example.com', 'username': 'johndoe', 'first_name': 'John', 'last_name': 'Doe', 'user_type': 'instructor'},
            {'email': 'jane.smith@example.com', 'username': 'janesmith', 'first_name': 'Jane', 'last_name': 'Smith', 'user_type': 'instructor'},
            {'email': 'mike.johnson@example.com', 'username': 'mikejohnson', 'first_name': 'Mike', 'last_name': 'Johnson', 'user_type': 'instructor'},
            {'email': 'sarah.wilson@example.com', 'username': 'sarahwilson', 'first_name': 'Sarah', 'last_name': 'Wilson', 'user_type': 'instructor'},
        ]
        
        instructors = []
        for inst_data in instructors_data:
            instructor, created = User.objects.get_or_create(
                email=inst_data['email'],
                defaults={**inst_data, 'password': 'pbkdf2_sha256$600000$dummy$dummy'}
            )
            if created:
                instructor.set_password('instructor123')
                instructor.save()
                self.stdout.write(f'Created instructor: {instructor.email}')
            instructors.append(instructor)
        
        # Create sample courses
        courses_data = [
            {
                'title': 'Complete Web Development Bootcamp',
                'short_description': 'Learn HTML, CSS, JavaScript, React, Node.js and more',
                'description': 'A comprehensive course covering all aspects of modern web development from frontend to backend.',
                'difficulty_level': 'beginner',
                'duration_hours': 40,
                'price': 99.99,
                'is_free': False,
                'category': categories[0],  # Web Development
                'instructor': instructors[0],
            },
            {
                'title': 'Python for Data Science',
                'short_description': 'Master Python programming for data analysis and machine learning',
                'description': 'Learn Python programming specifically for data science applications including pandas, numpy, and scikit-learn.',
                'difficulty_level': 'intermediate',
                'duration_hours': 35,
                'price': 79.99,
                'is_free': False,
                'category': categories[1],  # Data Science
                'instructor': instructors[1],
            },
            {
                'title': 'React Native Mobile Development',
                'short_description': 'Build cross-platform mobile apps with React Native',
                'description': 'Create mobile applications for both iOS and Android using React Native framework.',
                'difficulty_level': 'intermediate',
                'duration_hours': 30,
                'price': 89.99,
                'is_free': False,
                'category': categories[2],  # Mobile Development
                'instructor': instructors[2],
            },
            {
                'title': 'UI/UX Design Fundamentals',
                'short_description': 'Learn the principles of user interface and user experience design',
                'description': 'Master the fundamentals of UI/UX design including wireframing, prototyping, and user research.',
                'difficulty_level': 'beginner',
                'duration_hours': 25,
                'price': 0.00,
                'is_free': True,
                'category': categories[3],  # Design
                'instructor': instructors[3],
            },
            {
                'title': 'Digital Marketing Mastery',
                'short_description': 'Complete guide to digital marketing strategies',
                'description': 'Learn SEO, social media marketing, email marketing, and paid advertising strategies.',
                'difficulty_level': 'beginner',
                'duration_hours': 20,
                'price': 59.99,
                'is_free': False,
                'category': categories[5],  # Marketing
                'instructor': instructors[0],
            },
        ]
        
        courses = []
        for course_data in courses_data:
            course, created = Course.objects.get_or_create(
                title=course_data['title'],
                defaults={**course_data, 'status': 'published', 'is_featured': True}
            )
            courses.append(course)
            if created:
                self.stdout.write(f'Created course: {course.title}')
                
                # Create modules for each course
                modules_data = [
                    {'title': 'Introduction', 'description': 'Getting started with the course', 'order': 1},
                    {'title': 'Fundamentals', 'description': 'Core concepts and principles', 'order': 2},
                    {'title': 'Practical Applications', 'description': 'Hands-on projects and exercises', 'order': 3},
                    {'title': 'Advanced Topics', 'description': 'Advanced concepts and techniques', 'order': 4},
                ]
                
                for module_data in modules_data:
                    module = Module.objects.create(
                        course=course,
                        **module_data
                    )
                    
                    # Create lessons for each module
                    lessons_data = [
                        {'title': f'{module.title} - Overview', 'lesson_type': 'video', 'duration_minutes': 15, 'order': 1},
                        {'title': f'{module.title} - Theory', 'lesson_type': 'text', 'duration_minutes': 20, 'order': 2},
                        {'title': f'{module.title} - Practice', 'lesson_type': 'assignment', 'duration_minutes': 30, 'order': 3},
                        {'title': f'{module.title} - Quiz', 'lesson_type': 'quiz', 'duration_minutes': 10, 'order': 4},
                    ]
                    
                    for lesson_data in lessons_data:
                        Lesson.objects.create(
                            module=module,
                            content=f"This is the content for {lesson_data['title']}. In a real course, this would contain detailed explanations, examples, and interactive elements.",
                            **lesson_data
                        )
        
        # Create a sample student user
        student, created = User.objects.get_or_create(
            email='student@example.com',
            defaults={
                'username': 'student',
                'first_name': 'Demo',
                'last_name': 'Student',
                'user_type': 'student'
            }
        )
        if created:
            student.set_password('student123')
            student.save()
            self.stdout.write('Created demo student account')
            
            # Create sample notifications for the student
            notifications_data = [
                {
                    'title': 'Welcome to Learnova!',
                    'message': 'Thank you for joining our learning platform. Start exploring courses to begin your journey.',
                    'notification_type': 'system',
                },
                {
                    'title': 'New Course Available',
                    'message': 'Check out our latest course on UI/UX Design Fundamentals - now available for free!',
                    'notification_type': 'course_update',
                },
                {
                    'title': 'Learning Goal Reminder',
                    'message': 'Don\'t forget to work towards your weekly learning goals. You\'re doing great!',
                    'notification_type': 'system',
                },
            ]
            
            for notif_data in notifications_data:
                Notification.objects.create(
                    user=student,
                    **notif_data
                )
            
            # Create sample goals for the student
            goals_data = [
                {
                    'title': 'Complete 2 courses this month',
                    'description': 'Finish at least 2 courses to improve my skills',
                    'goal_type': 'monthly_courses',
                    'target_value': 2,
                    'current_value': 0,
                },
                {
                    'title': 'Study 30 minutes daily',
                    'description': 'Maintain a consistent daily learning habit',
                    'goal_type': 'daily_study',
                    'target_value': 30,
                    'current_value': 15,
                },
            ]
            
            for goal_data in goals_data:
                UserGoal.objects.create(
                    user=student,
                    **goal_data
                )
        
        self.stdout.write(
            self.style.SUCCESS('Successfully populated database with sample data!')
        )
        self.stdout.write('Demo accounts created:')
        self.stdout.write('- Admin: admin@learnova.com (use the password you set during createsuperuser)')
        self.stdout.write('- Student: student@example.com / student123')
        self.stdout.write('- Instructors: instructor emails with password "instructor123"')
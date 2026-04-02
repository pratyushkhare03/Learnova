from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from Resources.models import Subject, Module, Resource, ResourceRating
from django.core.files.base import ContentFile
import random
import os

User = get_user_model()

class Command(BaseCommand):
    help = 'Populate database with sample resources data'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample resources data...')

        # Create sample subjects
        subjects_data = [
            {'name': 'Data Structures and Algorithms', 'code': 'CS201', 'semester': 3},
            {'name': 'Database Management Systems', 'code': 'CS301', 'semester': 5},
            {'name': 'Computer Networks', 'code': 'CS401', 'semester': 7},
            {'name': 'Software Engineering', 'code': 'CS302', 'semester': 5},
            {'name': 'Operating Systems', 'code': 'CS303', 'semester': 5},
            {'name': 'Machine Learning', 'code': 'CS501', 'semester': 8},
            {'name': 'Web Development', 'code': 'CS202', 'semester': 3},
            {'name': 'Mobile App Development', 'code': 'CS402', 'semester': 7},
        ]

        subjects = []
        for subject_data in subjects_data:
            subject, created = Subject.objects.get_or_create(
                code=subject_data['code'],
                defaults=subject_data
            )
            subjects.append(subject)
            if created:
                self.stdout.write(f'Created subject: {subject.name}')

        # Create sample modules for each subject
        modules_data = {
            'CS201': ['Arrays and Linked Lists', 'Stacks and Queues', 'Trees and Graphs', 'Sorting Algorithms'],
            'CS301': ['SQL Fundamentals', 'Normalization', 'Transactions', 'Query Optimization'],
            'CS401': ['OSI Model', 'TCP/IP', 'Routing Protocols', 'Network Security'],
            'CS302': ['SDLC Models', 'Requirements Engineering', 'Design Patterns', 'Testing'],
            'CS303': ['Process Management', 'Memory Management', 'File Systems', 'Synchronization'],
            'CS501': ['Supervised Learning', 'Unsupervised Learning', 'Neural Networks', 'Deep Learning'],
            'CS202': ['HTML/CSS', 'JavaScript', 'Frontend Frameworks', 'Backend Development'],
            'CS402': ['Android Development', 'iOS Development', 'Cross-Platform', 'UI/UX Design'],
        }

        modules = []
        for subject in subjects:
            if subject.code in modules_data:
                for i, module_name in enumerate(modules_data[subject.code], 1):
                    module, created = Module.objects.get_or_create(
                        subject=subject,
                        code=f'M{i}',
                        defaults={'name': module_name, 'order': i}
                    )
                    modules.append(module)
                    if created:
                        self.stdout.write(f'Created module: {module.name}')

        # Get or create sample users
        users = []
        sample_users = [
            {'email': 'john.doe@example.com', 'first_name': 'John', 'last_name': 'Doe'},
            {'email': 'jane.smith@example.com', 'first_name': 'Jane', 'last_name': 'Smith'},
            {'email': 'mike.johnson@example.com', 'first_name': 'Mike', 'last_name': 'Johnson'},
            {'email': 'sarah.wilson@example.com', 'first_name': 'Sarah', 'last_name': 'Wilson'},
        ]

        for user_data in sample_users:
            user, created = User.objects.get_or_create(
                email=user_data['email'],
                defaults={
                    'first_name': user_data['first_name'],
                    'last_name': user_data['last_name'],
                    'is_active': True,
                }
            )
            if created:
                user.set_password('password123')
                user.save()
                self.stdout.write(f'Created user: {user.email}')
            users.append(user)

        # Create sample resources
        resource_types = ['notes', 'assignment', 'question_paper', 'solution', 'presentation', 'book']
        resource_titles = [
            'Introduction to {subject}',
            'Advanced {subject} Concepts',
            '{subject} Lab Manual',
            '{subject} Question Bank',
            '{subject} Study Notes',
            'Complete {subject} Guide',
            '{subject} Practice Problems',
            '{subject} Reference Material',
            '{subject} Lecture Slides',
            '{subject} Assignment Solutions',
        ]

        descriptions = [
            'Comprehensive study material covering all important topics.',
            'Detailed notes with examples and practice questions.',
            'Complete guide with step-by-step explanations.',
            'Essential reference material for exam preparation.',
            'Practice problems with detailed solutions.',
            'Lecture slides with important concepts highlighted.',
            'Lab exercises and practical implementations.',
            'Previous year questions with solutions.',
            'Quick revision notes for last-minute preparation.',
            'In-depth analysis of complex topics.',
        ]

        # Create dummy file content
        dummy_content = b"This is a sample PDF content for demonstration purposes."

        resources_created = 0
        for subject in subjects:
            subject_modules = modules if not modules else [m for m in modules if m.subject == subject]
            
            for i in range(random.randint(3, 8)):  # 3-8 resources per subject
                title = random.choice(resource_titles).format(subject=subject.name)
                resource_type = random.choice(resource_types)
                description = random.choice(descriptions)
                uploader = random.choice(users)
                module = random.choice(subject_modules) if subject_modules and random.choice([True, False]) else None
                
                # Create a dummy file
                filename = f"{title.replace(' ', '_').lower()}.pdf"
                
                resource = Resource.objects.create(
                    title=title,
                    description=description,
                    subject=subject,
                    module=module,
                    resource_type=resource_type,
                    uploader=uploader,
                    file_size=random.randint(100000, 5000000),  # 100KB to 5MB
                    original_filename=filename,
                    tags=', '.join(random.sample(['important', 'exam', 'theory', 'practical', 'reference', 'notes'], k=random.randint(2, 4))),
                    academic_year='2024-25',
                    download_count=random.randint(0, 100),
                    view_count=random.randint(0, 500),
                    is_approved=True,
                )
                
                # Create dummy file
                resource.file.save(filename, ContentFile(dummy_content), save=True)
                
                # Add some ratings
                for _ in range(random.randint(0, 5)):
                    rating_user = random.choice(users)
                    if not ResourceRating.objects.filter(resource=resource, user=rating_user).exists():
                        ResourceRating.objects.create(
                            resource=resource,
                            user=rating_user,
                            rating=random.randint(3, 5),
                            comment=random.choice([
                                'Very helpful resource!',
                                'Great content, well organized.',
                                'Excellent for exam preparation.',
                                'Clear explanations and examples.',
                                'Highly recommended!',
                                '',  # Some ratings without comments
                            ])
                        )
                
                resources_created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created {resources_created} resources with '
                f'{len(subjects)} subjects and {len(modules)} modules'
            )
        )
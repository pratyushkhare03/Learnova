# Learnova - Online Learning Platform

A modern, feature-rich online learning platform built with Django, featuring a beautiful dark theme UI and comprehensive learning management capabilities.

## 🚀 Features

### 🎓 Core Learning Features
- **Course Management**: Create, organize, and manage courses with modules and lessons
- **Multiple Content Types**: Support for video, text, quizzes, assignments, and file downloads
- **Progress Tracking**: Real-time progress tracking for students
- **Certificates**: Automatic certificate generation upon course completion
- **Reviews & Ratings**: Course review and rating system

### 👤 User Management
- **Multi-role System**: Students, Instructors, and Administrators
- **Custom Authentication**: Email-based login with secure authentication
- **User Profiles**: Comprehensive user profiles with avatars and bio
- **Email Verification**: Secure email verification system

### 📊 Dashboard & Analytics
- **Student Dashboard**: Personalized learning dashboard with progress overview
- **Learning Goals**: Set and track personal learning objectives
- **Bookmarks**: Save favorite courses and lessons for quick access
- **Notifications**: Real-time notifications for course updates and achievements
- **Study Analytics**: Track study time and learning patterns

### 🎨 Modern UI/UX
- **Dark Theme**: Beautiful dark theme with purple/blue gradient accents
- **Responsive Design**: Fully responsive design for all devices
- **Smooth Animations**: Engaging animations and transitions
- **Glass Morphism**: Modern glass-effect design elements
- **Interactive Elements**: Hover effects and micro-interactions

### 🔧 Technical Features
- **File Upload System**: Secure file upload with type validation
- **Search & Filtering**: Advanced course search and filtering
- **Pagination**: Efficient pagination for large datasets
- **Admin Panel**: Comprehensive admin interface for content management
- **RESTful APIs**: JSON APIs for dynamic content loading

## 🛠️ Technology Stack

- **Backend**: Django 5.2.8
- **Database**: SQLite (development) / PostgreSQL (production ready)
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Styling**: Custom CSS with CSS Grid and Flexbox
- **Icons**: Font Awesome 6.4.0
- **Image Processing**: Pillow
- **Authentication**: Django's built-in auth with custom email backend

## 📦 Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Learnova
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run migrations**
   ```bash
   python manage.py migrate
   ```

4. **Create a superuser**
   ```bash
   python manage.py createsuperuser
   ```

5. **Populate with sample data**
   ```bash
   python manage.py populate_data
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Main site: http://127.0.0.1:8000/
   - Admin panel: http://127.0.0.1:8000/admin/

## 👥 Demo Accounts

After running the `populate_data` command, you'll have access to these demo accounts:

- **Admin**: admin@learnova.com (password set during createsuperuser)
- **Student**: student@example.com / student123
- **Instructors**: Various instructor accounts with password "instructor123"

## 🏗️ Project Structure

```
Learnova/
├── Auth/                   # Authentication app
│   ├── models.py          # User models and authentication
│   ├── views.py           # Auth views (login, signup, profile)
│   └── backends.py        # Custom email authentication backend
├── Core/                   # Core learning functionality
│   ├── models.py          # Course, Lesson, Category models
│   ├── views.py           # Course and lesson views
│   └── management/        # Management commands
├── Dashboard/              # User dashboard functionality
│   ├── models.py          # Dashboard, notifications, goals
│   └── views.py           # Dashboard views and analytics
├── Admin/                  # Admin functionality
│   ├── models.py          # Admin models and system settings
│   └── admin.py           # Admin interface customization
├── templates/              # HTML templates
│   ├── base.html          # Base template with navigation
│   ├── Auth/              # Authentication templates
│   ├── Core/              # Course and lesson templates
│   └── Dashboard/         # Dashboard templates
├── media/                  # User uploaded files
├── static/                 # Static files (CSS, JS, images)
└── requirements.txt        # Python dependencies
```

## 🎯 Key Models

### User Management
- **CustomUser**: Extended user model with profile information
- **UserProfile**: Additional user profile data
- **EmailVerification**: Email verification tokens

### Learning Content
- **Category**: Course categories
- **Course**: Main course model with metadata
- **Module**: Course sections/modules
- **Lesson**: Individual lessons with various content types
- **FileUpload**: File upload management

### Progress & Engagement
- **Enrollment**: Student course enrollments
- **LessonProgress**: Individual lesson completion tracking
- **Review**: Course reviews and ratings
- **Certificate**: Course completion certificates

### Dashboard Features
- **Notification**: User notifications system
- **UserGoal**: Personal learning goals
- **Bookmark**: Saved courses and lessons
- **UserActivity**: Activity tracking for analytics

## 🔐 Security Features

- **CSRF Protection**: Built-in CSRF protection for all forms
- **File Upload Security**: File type and size validation
- **User Authentication**: Secure password hashing and session management
- **Permission System**: Role-based access control
- **Input Validation**: Comprehensive input validation and sanitization

## 🎨 UI/UX Features

- **Modern Dark Theme**: Elegant dark theme with purple/blue accents
- **Responsive Design**: Mobile-first responsive design
- **Smooth Animations**: CSS transitions and hover effects
- **Loading States**: Interactive loading states for better UX
- **Error Handling**: User-friendly error messages and validation
- **Accessibility**: Semantic HTML and keyboard navigation support

## 🚀 Deployment Ready

The project is structured for easy deployment with:
- Environment-based settings
- Static file handling
- Media file management
- Database configuration flexibility
- Security best practices

## 📈 Future Enhancements

- **Video Streaming**: Integrated video player with streaming capabilities
- **Live Classes**: Real-time video conferencing for live sessions
- **Discussion Forums**: Course-specific discussion boards
- **Mobile App**: React Native mobile application
- **Payment Integration**: Stripe/PayPal integration for course purchases
- **Advanced Analytics**: Detailed learning analytics and reporting
- **Gamification**: Badges, points, and achievement system
- **Multi-language**: Internationalization support

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Django community for the excellent framework
- Font Awesome for the beautiful icons
- All contributors and testers

---

**Learnova** - Empowering learners worldwide with quality education! 🎓✨
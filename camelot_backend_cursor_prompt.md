# 🏰 Camelot — Backend Scaffold Task (Cursor AI Prompt)

> **Maqsad:** Camelot React frontend loyihasi uchun to'liq ishlaydigan Django + DRF backend yaratish. Quyidagi barcha bo'limlarni ketma-ket bajaring.

---

## 📁 1. Loyiha strukturasi

Joriy frontend papkasi yonida `backend/` papkasini yarating. Yakuniy struktura quyidagicha bo'lsin:

```
camelot/
├── frontend/          # mavjud React kodi
└── backend/
    ├── core/              # Django project settings
    │   ├── settings/
    │   │   ├── base.py
    │   │   ├── development.py
    │   │   └── production.py
    │   ├── urls.py
    │   ├── wsgi.py
    │   └── asgi.py
    ├── apps/
    │   ├── users/
    │   ├── courses/
    │   ├── teachers/
    │   ├── tests/
    │   ├── books/
    │   ├── applications/
    │   └── pages/
    ├── manage.py
    ├── requirements.txt
    ├── Dockerfile
    ├── docker-compose.yml
    ├── .env.example
    └── README.md
```

---

## 🐍 2. Django loyihasini sozlash

### `requirements.txt` ichiga quyidagilarni qo'shing:

```
django>=4.2,<5.0
djangorestframework>=3.15
djangorestframework-simplejwt>=5.3
django-cors-headers>=4.3
django-filter>=23.5
drf-spectacular>=0.27          # OpenAPI/Swagger docs
Pillow>=10.0                    # image handling
python-decouple>=3.8            # .env variables
psycopg2-binary>=2.9            # PostgreSQL adapter
gunicorn>=21.0
django-storages[s3]>=1.14       # S3 support (production)
boto3>=1.34                     # AWS SDK
```

### `core/settings/base.py` — asosiy sozlamalar:

```python
from pathlib import Path
from decouple import config

BASE_DIR = Path(__file__).resolve().parent.parent.parent

SECRET_KEY = config('SECRET_KEY')
DEBUG = config('DEBUG', default=False, cast=bool)
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='').split(',')

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Third-party
    'rest_framework',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
    'corsheaders',
    'django_filters',
    'drf_spectacular',
    # Local apps
    'apps.users',
    'apps.courses',
    'apps.teachers',
    'apps.tests',
    'apps.books',
    'apps.applications',
    'apps.pages',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

AUTH_USER_MODEL = 'users.User'

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticatedOrReadOnly',
    ),
    'DEFAULT_FILTER_BACKENDS': (
        'django_filters.rest_framework.DjangoFilterBackend',
        'rest_framework.filters.SearchFilter',
        'rest_framework.filters.OrderingFilter',
    ),
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
}

SPECTACULAR_SETTINGS = {
    'TITLE': 'Camelot API',
    'DESCRIPTION': 'Camelot learning platform REST API',
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
}

from datetime import timedelta
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
}

CORS_ALLOWED_ORIGINS = [
    'http://localhost:3000',
]
CORS_ALLOW_CREDENTIALS = True
```

---

## 👤 3. `apps/users/` — Foydalanuvchi modeli

### `models.py`

```python
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = 'student', 'Student'
        TEACHER = 'teacher', 'Teacher'
        ADMIN = 'admin', 'Admin'

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.STUDENT)
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    bio = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def is_teacher(self):
        return self.role == self.Role.TEACHER

    def is_student(self):
        return self.role == self.Role.STUDENT
```

### `serializers.py`

```python
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import User

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name',
                  'phone', 'password', 'password2']

    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError("Parollar mos kelmadi.")
        return data

    def create(self, validated_data):
        validated_data.pop('password2')
        return User.objects.create_user(**validated_data)

class UserMeSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name',
                  'role', 'phone', 'avatar', 'bio']
        read_only_fields = ['role']

class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = UserMeSerializer(self.user).data
        return data
```

### `views.py`

```python
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import RegisterSerializer, UserMeSerializer, CustomTokenObtainPairSerializer
from .models import User

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserMeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user

class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer
```

### `urls.py`

```python
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView, TokenBlacklistView
from .views import RegisterView, MeView, CustomTokenObtainPairView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', CustomTokenObtainPairView.as_view(), name='login'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('logout/', TokenBlacklistView.as_view(), name='logout'),
    path('me/', MeView.as_view(), name='me'),
]
```

---

## 📚 4. `apps/courses/` — Kurslar

### `models.py`

```python
from django.db import models
from apps.users.models import User

class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)

    def __str__(self):
        return self.name

class Course(models.Model):
    class Level(models.TextChoices):
        BEGINNER = 'beginner', 'Boshlang\'ich'
        INTERMEDIATE = 'intermediate', 'O\'rta'
        ADVANCED = 'advanced', 'Yuqori'

    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    short_description = models.CharField(max_length=300, blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL,
                                  null=True, related_name='courses')
    teacher = models.ForeignKey(User, on_delete=models.SET_NULL,
                                 null=True, related_name='courses_taught',
                                 limit_choices_to={'role': 'teacher'})
    thumbnail = models.ImageField(upload_to='courses/thumbnails/', blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    level = models.CharField(max_length=20, choices=Level.choices, default=Level.BEGINNER)
    duration_hours = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

class Enrollment(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE,
                                 related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE,
                                related_name='enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True)
    completed = models.BooleanField(default=False)

    class Meta:
        unique_together = ('student', 'course')
```

### `serializers.py`

```python
from rest_framework import serializers
from .models import Course, Category, Enrollment

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug']

class CourseListSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    teacher_name = serializers.CharField(source='teacher.get_full_name', read_only=True)

    class Meta:
        model = Course
        fields = ['id', 'title', 'slug', 'short_description', 'category',
                  'teacher_name', 'thumbnail', 'price', 'level',
                  'duration_hours', 'created_at']

class CourseDetailSerializer(CourseListSerializer):
    class Meta(CourseListSerializer.Meta):
        fields = CourseListSerializer.Meta.fields + ['description']
```

### `views.py`

```python
from rest_framework import viewsets, permissions
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import Course, Category
from .serializers import CourseListSerializer, CourseDetailSerializer, CategorySerializer

class CourseViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Course.objects.filter(is_published=True).select_related('category', 'teacher')
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['category', 'level']
    search_fields = ['title', 'description']
    ordering_fields = ['price', 'created_at']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return CourseDetailSerializer
        return CourseListSerializer

class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
```

---

## 👨‍🏫 5. `apps/teachers/` — O'qituvchilar

### `models.py`

```python
from django.db import models
from apps.users.models import User

class TeacherProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE,
                                 related_name='teacher_profile',
                                 limit_choices_to={'role': 'teacher'})
    specialization = models.CharField(max_length=200)
    experience_years = models.PositiveIntegerField(default=0)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    students_count = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=False)
    linkedin_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.specialization}"
```

### `serializers.py`

```python
from rest_framework import serializers
from .models import TeacherProfile

class TeacherProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source='user.get_full_name', read_only=True)
    avatar = serializers.ImageField(source='user.avatar', read_only=True)
    courses_count = serializers.SerializerMethodField()

    class Meta:
        model = TeacherProfile
        fields = ['id', 'full_name', 'avatar', 'specialization',
                  'experience_years', 'rating', 'students_count',
                  'courses_count', 'is_featured', 'linkedin_url', 'instagram_url']

    def get_courses_count(self, obj):
        return obj.user.courses_taught.filter(is_published=True).count()
```

---

## 🧪 6. `apps/tests/` — Testlar va savollar

### `models.py`

```python
from django.db import models
from apps.users.models import User
from apps.courses.models import Course

class Test(models.Model):
    title = models.CharField(max_length=255)
    course = models.ForeignKey(Course, on_delete=models.CASCADE,
                                related_name='tests', null=True, blank=True)
    description = models.TextField(blank=True)
    duration_minutes = models.PositiveIntegerField(default=30)
    max_attempts = models.PositiveIntegerField(default=3)
    pass_percentage = models.PositiveIntegerField(default=60)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

class Question(models.Model):
    class QuestionType(models.TextChoices):
        SINGLE = 'single', 'Bitta javob'
        MULTIPLE = 'multiple', 'Ko\'p javob'

    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    question_type = models.CharField(max_length=10, choices=QuestionType.choices,
                                      default=QuestionType.SINGLE)
    order = models.PositiveIntegerField(default=0)
    points = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ['order']

class Answer(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers')
    text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)

class TestAttempt(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='attempts')
    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='attempts')
    score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    is_passed = models.BooleanField(default=False)
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    answers_data = models.JSONField(default=dict)  # {question_id: [answer_id, ...]}
```

### `views.py` — Test submit logikasi

```python
from rest_framework import viewsets, generics, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.utils import timezone
from .models import Test, TestAttempt, Question, Answer
from .serializers import TestListSerializer, TestDetailSerializer, TestAttemptSerializer

class TestViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Test.objects.filter(is_published=True)

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return TestDetailSerializer
        return TestListSerializer

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def submit(self, request, pk=None):
        test = self.get_object()
        student = request.user
        answers_data = request.data.get('answers', {})  # {question_id: [answer_id]}

        # Urinishlar sonini tekshirish
        attempts_count = TestAttempt.objects.filter(student=student, test=test).count()
        if attempts_count >= test.max_attempts:
            return Response(
                {'detail': 'Maksimal urinishlar soni tugadi.'},
                status=status.HTTP_403_FORBIDDEN
            )

        # Ball hisoblash
        total_points = 0
        earned_points = 0
        for question in test.questions.prefetch_related('answers'):
            total_points += question.points
            correct_ids = set(
                question.answers.filter(is_correct=True).values_list('id', flat=True)
            )
            submitted_ids = set(answers_data.get(str(question.id), []))
            if correct_ids == submitted_ids:
                earned_points += question.points

        score = (earned_points / total_points * 100) if total_points > 0 else 0
        is_passed = score >= test.pass_percentage

        attempt = TestAttempt.objects.create(
            student=student,
            test=test,
            score=score,
            is_passed=is_passed,
            finished_at=timezone.now(),
            answers_data=answers_data
        )

        return Response({
            'score': score,
            'is_passed': is_passed,
            'attempt_id': attempt.id
        }, status=status.HTTP_201_CREATED)
```

---

## 📖 7. `apps/books/` — Kitoblar

### `models.py`

```python
from django.db import models

class Book(models.Model):
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    cover = models.ImageField(upload_to='books/covers/', blank=True, null=True)
    file = models.FileField(upload_to='books/files/', blank=True, null=True)
    is_free = models.BooleanField(default=True)
    download_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
```

---

## 📝 8. `apps/applications/` — Ariza shakli

### `models.py`

```python
from django.db import models

class Application(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Kutilmoqda'
        REVIEWED = 'reviewed', 'Ko\'rib chiqildi'
        ACCEPTED = 'accepted', 'Qabul qilindi'
        REJECTED = 'rejected', 'Rad etildi'

    full_name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    course_interested = models.CharField(max_length=255, blank=True)
    message = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} — {self.phone}"
```

### `serializers.py`

```python
from rest_framework import serializers
from .models import Application

class ApplicationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = ['full_name', 'phone', 'email', 'course_interested', 'message']
```

### `views.py`

```python
from rest_framework import generics, permissions
from .models import Application
from .serializers import ApplicationCreateSerializer

class ApplicationCreateView(generics.CreateAPIView):
    queryset = Application.objects.all()
    serializer_class = ApplicationCreateSerializer
    permission_classes = [permissions.AllowAny]
```

---

## 🌐 9. `apps/pages/` — Sahifa kontenti (CMS)

### `models.py`

```python
from django.db import models

class SiteSettings(models.Model):
    """Singleton model — faqat bitta yozuv bo'ladi"""
    hero_title = models.CharField(max_length=300)
    hero_subtitle = models.TextField(blank=True)
    hero_image = models.ImageField(upload_to='site/', blank=True, null=True)
    about_text = models.TextField(blank=True)
    contact_phone = models.CharField(max_length=20, blank=True)
    contact_email = models.EmailField(blank=True)
    contact_address = models.CharField(max_length=300, blank=True)
    stats_students = models.PositiveIntegerField(default=0)
    stats_courses = models.PositiveIntegerField(default=0)
    stats_teachers = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Site Settings'
        verbose_name_plural = 'Site Settings'

    def save(self, *args, **kwargs):
        self.pk = 1  # Singleton: har doim birinchi yozuvni yangilaydi
        super().save(*args, **kwargs)

class Banner(models.Model):
    title = models.CharField(max_length=255)
    subtitle = models.CharField(max_length=400, blank=True)
    image = models.ImageField(upload_to='banners/')
    link_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']
```

---

## 🔗 10. Asosiy `core/urls.py`

```python
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

urlpatterns = [
    path('admin/', admin.site.urls),

    # Auth
    path('api/auth/', include('apps.users.urls')),

    # API v1
    path('api/', include([
        path('courses/', include('apps.courses.urls')),
        path('teachers/', include('apps.teachers.urls')),
        path('tests/', include('apps.tests.urls')),
        path('books/', include('apps.books.urls')),
        path('applications/', include('apps.applications.urls')),
        path('pages/', include('apps.pages.urls')),
    ])),

    # OpenAPI / Swagger
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

---

## 🐳 11. Docker va docker-compose

### `Dockerfile`

```dockerfile
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update && apt-get install -y \
    libpq-dev gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["gunicorn", "core.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]
```

### `docker-compose.yml`

```yaml
version: '3.9'

services:
  db:
    image: postgres:15-alpine
    volumes:
      - postgres_data:/var/lib/postgresql/data/
    environment:
      POSTGRES_DB: ${POSTGRES_DB:-camelot_db}
      POSTGRES_USER: ${POSTGRES_USER:-camelot_user}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-camelot_pass}
    ports:
      - "5432:5432"

  backend:
    build: .
    command: >
      sh -c "python manage.py migrate &&
             python manage.py collectstatic --no-input &&
             gunicorn core.wsgi:application --bind 0.0.0.0:8000 --reload"
    volumes:
      - .:/app
      - media_files:/app/media
      - static_files:/app/staticfiles
    ports:
      - "8000:8000"
    env_file:
      - .env
    depends_on:
      - db

volumes:
  postgres_data:
  media_files:
  static_files:
```

### `.env.example`

```env
SECRET_KEY=your-very-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
POSTGRES_DB=camelot_db
POSTGRES_USER=camelot_user
POSTGRES_PASSWORD=camelot_pass
DATABASE_URL=postgres://camelot_user:camelot_pass@db:5432/camelot_db

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:3000

# Media (development)
MEDIA_URL=/media/
MEDIA_ROOT=media/

# AWS S3 (production only)
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_STORAGE_BUCKET_NAME=
AWS_S3_REGION_NAME=
```

---

## 🛡️ 12. Admin panel sozlash

Har bir app uchun `admin.py` da quyidagi pattern'ni ishlating:

```python
# apps/courses/admin.py
from django.contrib import admin
from .models import Course, Category, Enrollment

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['title', 'teacher', 'category', 'level', 'price', 'is_published', 'created_at']
    list_filter = ['is_published', 'level', 'category']
    search_fields = ['title', 'description']
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ['is_published']
    date_hierarchy = 'created_at'

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'enrolled_at', 'completed']
    list_filter = ['completed']
```

---

## ✅ 13. Yakuniy tekshirish ro'yxati (Checklist)

Barcha quyidagilar bajarilganini tekshiring:

- [ ] `python manage.py migrate` xatosiz ishlaydi
- [ ] `python manage.py createsuperuser` ishlaydi
- [ ] `POST /api/auth/register/` yangi user yaratadi
- [ ] `POST /api/auth/login/` access + refresh token qaytaradi
- [ ] `GET /api/courses/` ro'yxat qaytaradi
- [ ] `GET /api/courses/{id}/` detail qaytaradi
- [ ] `GET /api/teachers/` o'qituvchilar ro'yxati
- [ ] `POST /api/tests/{id}/submit/` ball hisoblab qaytaradi
- [ ] `POST /api/applications/` ariza saqlanadi
- [ ] `GET /api/pages/home/` sahifa ma'lumoti
- [ ] `GET /api/docs/` Swagger UI ochiladi
- [ ] Docker compose `up` bilan to'liq ishga tushadi
- [ ] CORS localhost:3000 dan so'rovlarga ruxsat beradi
- [ ] Media fayllar `/media/` URL orqali ochiladi
- [ ] Admin panel orqali barcha modellar boshqariladi

---

## 🚀 14. Frontend integratsiya uchun eslatma

React tomonidan foydalaniladigan base URL:

```javascript
// src/api/config.js
export const BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
export const API_URL = `${BASE_URL}/api`;
```

JWT tokenlarni `localStorage` yoki `httpOnly cookie` da saqlang. Har bir so'rovga header qo'shing:

```javascript
Authorization: Bearer <access_token>
```

Token muddati tugasa, `POST /api/auth/token/refresh/` ga refresh token yuborib yangi access token oling.

---

*Camelot backend scaffold — Cursor AI task prompt v1.0*

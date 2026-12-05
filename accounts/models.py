"""
Accounts models: Custom User, UserProfile, Department
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class Department(models.Model):
    name = models.CharField(max_length=200, unique=True)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class User(AbstractUser):
    ROLE_LEARNER = 'learner'
    ROLE_TRAINER = 'trainer'
    ROLE_ADMIN = 'admin'
    ROLE_CHOICES = [
        (ROLE_LEARNER, 'Learner'),
        (ROLE_TRAINER, 'Trainer'),
        (ROLE_ADMIN, 'Admin'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_LEARNER)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True)
    designation = models.CharField(max_length=200, blank=True)
    employee_id = models.CharField(max_length=50, blank=True, unique=True, null=True)
    phone = models.CharField(max_length=15, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def is_learner(self):
        return self.role == self.ROLE_LEARNER

    @property
    def is_trainer(self):
        return self.role == self.ROLE_TRAINER

    @property
    def is_admin_user(self):
        return self.role == self.ROLE_ADMIN

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username

    def __str__(self):
        return f"{self.get_full_name()} ({self.role})"


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    bio = models.TextField(blank=True)
    linkedin_url = models.URLField(blank=True)
    years_of_experience = models.PositiveIntegerField(default=0)
    education_level = models.CharField(max_length=100, blank=True)
    total_learning_hours = models.FloatField(default=0.0)
    overall_competency_score = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profile of {self.user.get_full_name()}"

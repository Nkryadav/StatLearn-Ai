"""
iGOT Integration models: IGOTCourseMapping and IGOTEnrollment
"""
from django.db import models
from django.conf import settings
from learning.models import Course
from competencies.models import Competency


class IGOTCourseMapping(models.Model):
    STATUS_ACTIVE = 'active'
    STATUS_INACTIVE = 'inactive'
    STATUS_CHOICES = [
        (STATUS_ACTIVE, 'Active'),
        (STATUS_INACTIVE, 'Inactive'),
    ]

    CATEGORY_DOMAIN = 'domain'
    CATEGORY_FUNCTIONAL = 'functional'
    CATEGORY_DIGITAL = 'digital'
    CATEGORY_BEHAVIOURAL = 'behavioural'
    CATEGORY_CHOICES = [
        (CATEGORY_DOMAIN, 'Domain Competency'),
        (CATEGORY_FUNCTIONAL, 'Functional Competency'),
        (CATEGORY_DIGITAL, 'Digital & Data Skills'),
        (CATEGORY_BEHAVIOURAL, 'Behavioural & Leadership'),
    ]

    igot_course_id = models.CharField(max_length=100, unique=True)
    igot_course_title = models.CharField(max_length=300)
    igot_course_url = models.URLField(blank=True)
    igot_provider = models.CharField(max_length=200, blank=True)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default=CATEGORY_DOMAIN)
    language = models.CharField(max_length=50, default='English')
    rating = models.FloatField(default=4.6)
    learners_enrolled = models.PositiveIntegerField(default=1250)
    certificate_available = models.BooleanField(default=True)
    modules_json = models.JSONField(default=list, blank=True, help_text="Static module syllabus items")
    description = models.TextField(blank=True)
    duration_hours = models.FloatField(default=0.0)
    level = models.CharField(
        max_length=20,
        choices=[('beginner', 'Beginner'), ('intermediate', 'Intermediate'), ('advanced', 'Advanced')],
        default='beginner'
    )
    mapped_competencies = models.ManyToManyField(Competency, blank=True)
    local_course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_ACTIVE)
    is_demo_data = models.BooleanField(default=True, help_text="True if this is static/mock iGOT data")
    last_synced = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-rating', 'igot_course_title']

    def __str__(self):
        return f"{self.igot_course_title} [{self.igot_course_id}]"


class IGOTEnrollment(models.Model):
    """Tracks simulated learner enrollment & progress sync with iGOT Karmayogi."""
    STATUS_ENROLLED = 'enrolled'
    STATUS_IN_PROGRESS = 'in_progress'
    STATUS_COMPLETED = 'completed'
    STATUS_CHOICES = [
        (STATUS_ENROLLED, 'Enrolled'),
        (STATUS_IN_PROGRESS, 'In Progress'),
        (STATUS_COMPLETED, 'Completed'),
    ]

    learner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='igot_enrollments')
    igot_course = models.ForeignKey(IGOTCourseMapping, on_delete=models.CASCADE, related_name='enrollments')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_ENROLLED)
    progress_percentage = models.FloatField(default=0.0)
    enrolled_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    last_synced_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('learner', 'igot_course')
        ordering = ['-last_synced_at']

    def __str__(self):
        return f"{self.learner.username} -> {self.igot_course.igot_course_id} ({self.progress_percentage}%)"

"""
Learning models: Course, CourseCompetency, CourseEnrollment,
LearningResource, AIRecommendation
"""
from django.db import models
from django.conf import settings
from competencies.models import Competency


class Course(models.Model):
    LEVEL_BEGINNER = 'beginner'
    LEVEL_INTERMEDIATE = 'intermediate'
    LEVEL_ADVANCED = 'advanced'
    LEVEL_CHOICES = [
        (LEVEL_BEGINNER, 'Beginner'),
        (LEVEL_INTERMEDIATE, 'Intermediate'),
        (LEVEL_ADVANCED, 'Advanced'),
    ]
    SOURCE_INTERNAL = 'internal'
    SOURCE_YOUTUBE = 'youtube'
    SOURCE_IGOT = 'igot'
    SOURCE_EXTERNAL = 'external'
    SOURCE_CHOICES = [
        (SOURCE_INTERNAL, 'Internal'),
        (SOURCE_YOUTUBE, 'YouTube Playlist'),
        (SOURCE_IGOT, 'iGOT Karmayogi'),
        (SOURCE_EXTERNAL, 'External'),
    ]

    title = models.CharField(max_length=300)
    description = models.TextField()
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default=LEVEL_BEGINNER)
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default=SOURCE_YOUTUBE)
    external_id = models.CharField(max_length=100, blank=True, help_text="iGOT or external course ID")
    external_url = models.URLField(blank=True)
    youtube_playlist_id = models.CharField(max_length=100, blank=True, help_text="YouTube playlist ID (e.g. PL...)")
    youtube_playlist_url = models.URLField(blank=True)
    channel_name = models.CharField(max_length=200, blank=True)
    thumbnail_url = models.URLField(blank=True)
    video_count = models.PositiveIntegerField(default=0)
    duration_hours = models.FloatField(default=0.0)
    thumbnail = models.ImageField(upload_to='course_thumbnails/', blank=True, null=True)
    competencies = models.ManyToManyField(Competency, through='CourseCompetency', blank=True)
    instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='taught_courses'
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def get_enrollment_count(self):
        return self.enrollments.count()

    def get_completion_count(self):
        return self.enrollments.filter(is_completed=True).count()

    def get_youtube_embed_url(self):
        if not self.youtube_playlist_id:
            return ""
        first_video = self.resources.filter(is_active=True).exclude(youtube_video_id='').first()
        if first_video:
            return f"https://www.youtube.com/embed/{first_video.youtube_video_id}?list={self.youtube_playlist_id}&rel=0&enablejsapi=1"
        return f"https://www.youtube.com/embed/videoseries?list={self.youtube_playlist_id}&rel=0&enablejsapi=1"


class CourseCompetency(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    competency = models.ForeignKey(Competency, on_delete=models.CASCADE)
    weight = models.FloatField(default=1.0, help_text="Relevance weight")

    class Meta:
        unique_together = ('course', 'competency')

    def __str__(self):
        return f"{self.course.title} ↔ {self.competency.name}"


class CourseEnrollment(models.Model):
    learner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True)
    progress_percentage = models.FloatField(default=0.0)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    learning_hours_spent = models.FloatField(default=0.0)
    watched_seconds = models.PositiveIntegerField(default=0)
    completed_video_ids = models.JSONField(default=list, blank=True)

    class Meta:
        unique_together = ('learner', 'course')
        ordering = ['-enrolled_at']

    def get_time_spent_display(self):
        total = int(self.watched_seconds or (self.learning_hours_spent * 3600))
        hrs, rem = divmod(total, 3600)
        mins, secs = divmod(rem, 60)
        if hrs > 0:
            return f"{hrs}h {mins}m"
        if mins > 0:
            return f"{mins}m {secs}s"
        return f"{secs}s"

    def __str__(self):
        return f"{self.learner.username} → {self.course.title}"


class LearningResource(models.Model):
    TYPE_VIDEO = 'video'
    TYPE_ARTICLE = 'article'
    TYPE_PDF = 'pdf'
    TYPE_SLIDE = 'slide'
    TYPE_CHOICES = [
        (TYPE_VIDEO, 'Video'),
        (TYPE_ARTICLE, 'Article'),
        (TYPE_PDF, 'PDF'),
        (TYPE_SLIDE, 'Slides'),
    ]

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='resources', null=True, blank=True)
    title = models.CharField(max_length=300)
    resource_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default=TYPE_ARTICLE)
    url = models.URLField(blank=True)
    youtube_video_id = models.CharField(max_length=30, blank=True)
    order = models.PositiveIntegerField(default=0)
    file = models.FileField(upload_to='resources/', blank=True, null=True)
    description = models.TextField(blank=True)
    competencies = models.ManyToManyField(Competency, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return self.title


class AIRecommendation(models.Model):
    learner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='recommendations')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, null=True, blank=True)
    competency = models.ForeignKey(Competency, on_delete=models.CASCADE, null=True, blank=True)
    reason = models.TextField()
    priority = models.PositiveIntegerField(default=1, help_text="1=highest priority")
    is_dismissed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['priority', '-created_at']

    def __str__(self):
        return f"Rec for {self.learner.username}: {self.course}"

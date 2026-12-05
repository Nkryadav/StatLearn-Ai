from django.contrib import admin
from .models import Course, CourseEnrollment, LearningResource, AIRecommendation, CourseCompetency


class CourseCompetencyInline(admin.TabularInline):
    model = CourseCompetency
    extra = 1


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'level', 'source', 'channel_name', 'video_count', 'duration_hours', 'is_active', 'get_enrollment_count')
    list_filter = ('level', 'source', 'is_active')
    search_fields = ('title', 'youtube_playlist_id', 'channel_name')
    inlines = [CourseCompetencyInline]


@admin.register(CourseEnrollment)
class CourseEnrollmentAdmin(admin.ModelAdmin):
    list_display = ('learner', 'course', 'progress_percentage', 'is_completed', 'enrolled_at')
    list_filter = ('is_completed',)


@admin.register(AIRecommendation)
class AIRecommendationAdmin(admin.ModelAdmin):
    list_display = ('learner', 'course', 'competency', 'priority', 'is_dismissed', 'created_at')
    list_filter = ('is_dismissed',)

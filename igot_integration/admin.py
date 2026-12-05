from django.contrib import admin
from .models import IGOTCourseMapping, IGOTEnrollment


@admin.register(IGOTCourseMapping)
class IGOTCourseMappingAdmin(admin.ModelAdmin):
    list_display = ('igot_course_title', 'igot_course_id', 'category', 'level', 'duration_hours', 'rating', 'status', 'is_demo_data')
    list_filter = ('status', 'category', 'level', 'is_demo_data')
    filter_horizontal = ('mapped_competencies',)
    search_fields = ('igot_course_title', 'igot_course_id', 'igot_provider')


@admin.register(IGOTEnrollment)
class IGOTEnrollmentAdmin(admin.ModelAdmin):
    list_display = ('learner', 'igot_course', 'status', 'progress_percentage', 'last_synced_at')
    list_filter = ('status',)
    search_fields = ('learner__username', 'igot_course__igot_course_title')

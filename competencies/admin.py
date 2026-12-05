from django.contrib import admin
from .models import Competency, CompetencyAssessment, AssessmentQuestion, LearnerCompetency


class AssessmentQuestionInline(admin.TabularInline):
    model = AssessmentQuestion
    extra = 2


@admin.register(Competency)
class CompetencyAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'domain', 'required_score', 'is_active')
    list_filter = ('domain', 'is_active')
    search_fields = ('name', 'code')


@admin.register(CompetencyAssessment)
class CompetencyAssessmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'competency', 'status', 'duration_minutes', 'created_at')
    list_filter = ('status', 'competency__domain')
    inlines = [AssessmentQuestionInline]
    actions = ['activate_assessments']

    def activate_assessments(self, request, queryset):
        queryset.update(status='active')
    activate_assessments.short_description = 'Set status to Active'


@admin.register(LearnerCompetency)
class LearnerCompetencyAdmin(admin.ModelAdmin):
    list_display = ('learner', 'competency', 'current_score', 'gap_percentage', 'last_assessed')
    list_filter = ('competency',)
    search_fields = ('learner__username', 'competency__name')

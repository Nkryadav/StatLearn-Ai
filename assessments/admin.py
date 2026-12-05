from django.contrib import admin
from .models import GeneratedQuiz, QuizQuestion, QuizAttempt, QuizResponse


class QuizQuestionInline(admin.TabularInline):
    model = QuizQuestion
    extra = 0


@admin.register(GeneratedQuiz)
class GeneratedQuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'difficulty', 'status', 'total_questions', 'is_demo', 'created_by', 'created_at')
    list_filter = ('status', 'difficulty', 'is_demo')
    inlines = [QuizQuestionInline]
    actions = ['publish_quizzes']

    def publish_quizzes(self, request, queryset):
        queryset.update(status='published', reviewed_by=request.user)
        self.message_user(request, f'{queryset.count()} quiz(zes) published.')
    publish_quizzes.short_description = 'Publish selected quizzes'


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ('learner', 'quiz', 'score', 'correct_answers', 'total_questions', 'status', 'completed_at')
    list_filter = ('status',)

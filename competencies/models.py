"""
Competencies models: Competency, CompetencyAssessment, AssessmentQuestion,
AssessmentAttempt, LearnerCompetency
"""
from django.db import models
from django.conf import settings


class Competency(models.Model):
    DOMAIN_STATISTICAL = 'statistical'
    DOMAIN_TECHNICAL = 'technical'
    DOMAIN_MANAGERIAL = 'managerial'
    DOMAIN_CHOICES = [
        (DOMAIN_STATISTICAL, 'Statistical'),
        (DOMAIN_TECHNICAL, 'Technical'),
        (DOMAIN_MANAGERIAL, 'Managerial'),
    ]

    name = models.CharField(max_length=200, unique=True)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField()
    domain = models.CharField(max_length=30, choices=DOMAIN_CHOICES, default=DOMAIN_STATISTICAL)
    required_score = models.FloatField(default=80.0, help_text="Required proficiency % for a professional")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Competencies'
        ordering = ['domain', 'name']

    def __str__(self):
        return self.name


class CompetencyAssessment(models.Model):
    STATUS_DRAFT = 'draft'
    STATUS_ACTIVE = 'active'
    STATUS_ARCHIVED = 'archived'
    STATUS_CHOICES = [
        (STATUS_DRAFT, 'Draft'),
        (STATUS_ACTIVE, 'Active'),
        (STATUS_ARCHIVED, 'Archived'),
    ]

    title = models.CharField(max_length=300)
    competency = models.ForeignKey(Competency, on_delete=models.CASCADE, related_name='assessments')
    description = models.TextField(blank=True)
    duration_minutes = models.PositiveIntegerField(default=30)
    passing_score = models.FloatField(default=60.0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_DRAFT)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    def get_question_count(self):
        return self.questions.count()


class AssessmentQuestion(models.Model):
    DIFFICULTY_EASY = 'easy'
    DIFFICULTY_MEDIUM = 'medium'
    DIFFICULTY_HARD = 'hard'
    DIFFICULTY_CHOICES = [
        (DIFFICULTY_EASY, 'Easy'),
        (DIFFICULTY_MEDIUM, 'Medium'),
        (DIFFICULTY_HARD, 'Hard'),
    ]
    TYPE_MCQ = 'mcq'
    TYPE_TF = 'true_false'
    TYPE_CHOICES = [
        (TYPE_MCQ, 'Multiple Choice'),
        (TYPE_TF, 'True/False'),
    ]

    assessment = models.ForeignKey(CompetencyAssessment, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    question_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default=TYPE_MCQ)
    option_a = models.CharField(max_length=500)
    option_b = models.CharField(max_length=500)
    option_c = models.CharField(max_length=500, blank=True)
    option_d = models.CharField(max_length=500, blank=True)
    correct_answer = models.CharField(max_length=1, help_text="a/b/c/d")
    explanation = models.TextField(blank=True)
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default=DIFFICULTY_MEDIUM)
    marks = models.FloatField(default=1.0)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"Q{self.order}: {self.question_text[:60]}"

    def get_options(self):
        opts = [('a', self.option_a), ('b', self.option_b)]
        if self.option_c:
            opts.append(('c', self.option_c))
        if self.option_d:
            opts.append(('d', self.option_d))
        return opts


class AssessmentAttempt(models.Model):
    STATUS_IN_PROGRESS = 'in_progress'
    STATUS_COMPLETED = 'completed'
    STATUS_ABANDONED = 'abandoned'
    STATUS_CHOICES = [
        (STATUS_IN_PROGRESS, 'In Progress'),
        (STATUS_COMPLETED, 'Completed'),
        (STATUS_ABANDONED, 'Abandoned'),
    ]

    learner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='assessment_attempts')
    assessment = models.ForeignKey(CompetencyAssessment, on_delete=models.CASCADE, related_name='attempts')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_IN_PROGRESS)
    score = models.FloatField(null=True, blank=True)
    total_marks = models.FloatField(default=0)
    obtained_marks = models.FloatField(default=0)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    time_taken_minutes = models.FloatField(null=True, blank=True)

    class Meta:
        ordering = ['-started_at']

    def __str__(self):
        return f"{self.learner.username} - {self.assessment.title} ({self.score}%)"

    def get_score_percentage(self):
        if self.total_marks and self.total_marks > 0:
            return round((self.obtained_marks / self.total_marks) * 100, 1)
        return 0.0


class AttemptResponse(models.Model):
    attempt = models.ForeignKey(AssessmentAttempt, on_delete=models.CASCADE, related_name='responses')
    question = models.ForeignKey(AssessmentQuestion, on_delete=models.CASCADE)
    selected_answer = models.CharField(max_length=1, blank=True)
    is_correct = models.BooleanField(default=False)
    marks_obtained = models.FloatField(default=0)

    def __str__(self):
        return f"Response: {self.attempt} Q{self.question.order}"


class LearnerCompetency(models.Model):
    """Tracks a learner's current proficiency per competency."""
    learner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='competency_scores')
    competency = models.ForeignKey(Competency, on_delete=models.CASCADE)
    current_score = models.FloatField(default=0.0)
    gap_percentage = models.FloatField(default=0.0)
    last_assessed = models.DateTimeField(null=True, blank=True)
    attempts_count = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('learner', 'competency')
        ordering = ['competency__name']

    def __str__(self):
        return f"{self.learner.username} - {self.competency.name}: {self.current_score}%"

    def get_gap(self):
        return max(0, self.competency.required_score - self.current_score)

    def get_status(self):
        gap = self.get_gap()
        if gap == 0:
            return 'proficient'
        elif gap <= 20:
            return 'developing'
        else:
            return 'gap'

    def save(self, *args, **kwargs):
        self.gap_percentage = self.get_gap()
        super().save(*args, **kwargs)

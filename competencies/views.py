"""Competencies views: assessments, gap analysis, reports."""
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import (
    Competency, CompetencyAssessment, AssessmentQuestion,
    AssessmentAttempt, AttemptResponse, LearnerCompetency
)


@login_required
def competency_list(request):
    competencies = Competency.objects.filter(is_active=True)
    learner_scores = {}
    for lc in LearnerCompetency.objects.filter(learner=request.user):
        learner_scores[lc.competency_id] = lc

    comp_data = []
    for c in competencies:
        lc = learner_scores.get(c.id)
        comp_data.append({
            'competency': c,
            'learner_comp': lc,
            'current_score': lc.current_score if lc else 0,
            'gap': lc.gap_percentage if lc else c.required_score,
            'status': lc.get_status() if lc else 'gap',
        })

    return render(request, 'competencies/list.html', {'comp_data': comp_data})


@login_required
def gap_analysis(request):
    """Competency gap analysis report for the current learner."""
    learner_comps = LearnerCompetency.objects.filter(
        learner=request.user
    ).select_related('competency').order_by('-gap_percentage')

    # Competencies not yet assessed
    assessed_ids = learner_comps.values_list('competency_id', flat=True)
    unassessed = Competency.objects.filter(is_active=True).exclude(id__in=assessed_ids)

    gap_data = []
    for lc in learner_comps:
        gap_data.append({
            'competency': lc.competency.name,
            'current_score': lc.current_score,
            'required_score': lc.competency.required_score,
            'gap': lc.gap_percentage,
            'status': lc.get_status(),
        })

    # Generate AI report
    ai_report = None
    if gap_data:
        from ai_engine.services import generate_gap_report
        ai_report = generate_gap_report(request.user.get_full_name(), gap_data)

    # Trigger recommendation generation
    if gap_data:
        _generate_recommendations(request.user, gap_data)

    chart_labels = json.dumps([d['competency'][:20] for d in gap_data])
    chart_current = json.dumps([round(d['current_score'], 1) for d in gap_data])
    chart_required = json.dumps([round(d['required_score'], 1) for d in gap_data])

    return render(request, 'competencies/gap_analysis.html', {
        'gap_data': gap_data,
        'unassessed': unassessed,
        'ai_report': ai_report,
        'chart_labels': chart_labels,
        'chart_current': chart_current,
        'chart_required': chart_required,
        'total_assessed': len(gap_data),
        'gaps_count': sum(1 for d in gap_data if d['status'] == 'gap'),
        'proficient_count': sum(1 for d in gap_data if d['status'] == 'proficient'),
    })


def _generate_recommendations(user, gap_data):
    """Auto-generate course recommendations based on gaps."""
    from learning.models import Course, AIRecommendation, CourseCompetency
    from competencies.models import Competency

    # Clear old recommendations
    AIRecommendation.objects.filter(learner=user).delete()

    top_gaps = sorted(gap_data, key=lambda x: -x['gap'])[:5]

    for priority, gap_item in enumerate(top_gaps, 1):
        try:
            competency = Competency.objects.get(name=gap_item['competency'])
            # Find courses addressing this competency
            course_comps = CourseCompetency.objects.filter(
                competency=competency
            ).select_related('course').order_by('-weight')[:2]

            for cc in course_comps:
                if cc.course.is_active:
                    AIRecommendation.objects.get_or_create(
                        learner=user,
                        course=cc.course,
                        competency=competency,
                        defaults={
                            'reason': f'Recommended to address your {gap_item["gap"]:.0f}% gap in {competency.name}.',
                            'priority': priority,
                        }
                    )
        except Competency.DoesNotExist:
            pass


@login_required
def take_assessment(request, pk):
    assessment = get_object_or_404(CompetencyAssessment, pk=pk, status='active')
    questions = list(assessment.questions.all())

    # Check for existing incomplete attempt
    existing = AssessmentAttempt.objects.filter(
        learner=request.user, assessment=assessment, status='in_progress'
    ).first()

    if not existing:
        existing = AssessmentAttempt.objects.create(
            learner=request.user,
            assessment=assessment,
            total_marks=sum(q.marks for q in questions),
        )

    if request.method == 'POST':
        obtained = 0
        for q in questions:
            answer = request.POST.get(f'q_{q.id}', '')
            is_correct = answer.lower() == q.correct_answer.lower()
            marks = q.marks if is_correct else 0
            obtained += marks
            AttemptResponse.objects.update_or_create(
                attempt=existing,
                question=q,
                defaults={'selected_answer': answer, 'is_correct': is_correct, 'marks_obtained': marks}
            )

        total = existing.total_marks or 1
        score = round((obtained / total) * 100, 1)
        existing.obtained_marks = obtained
        existing.score = score
        existing.status = 'completed'
        existing.completed_at = timezone.now()
        existing.save()

        # Update LearnerCompetency
        lc, _ = LearnerCompetency.objects.get_or_create(
            learner=request.user,
            competency=assessment.competency
        )
        if lc.current_score == 0:
            lc.current_score = score
        else:
            lc.current_score = round(0.7 * score + 0.3 * lc.current_score, 1)
        lc.attempts_count += 1
        lc.last_assessed = timezone.now()
        lc.save()

        messages.success(request, f'Assessment completed! Score: {score}%')
        return redirect('competencies:assessment_result', pk=existing.pk)

    return render(request, 'competencies/take_assessment.html', {
        'assessment': assessment,
        'questions': questions,
        'attempt': existing,
    })


@login_required
def assessment_result(request, pk):
    attempt = get_object_or_404(AssessmentAttempt, pk=pk, learner=request.user)
    responses = attempt.responses.select_related('question').all()
    return render(request, 'competencies/assessment_result.html', {
        'attempt': attempt,
        'responses': responses,
    })


@login_required
def assessment_list(request):
    assessments = CompetencyAssessment.objects.filter(status='active').select_related('competency')
    my_attempts = {
        a.assessment_id: a
        for a in AssessmentAttempt.objects.filter(learner=request.user, status='completed')
    }
    assessment_items = [
        {'assessment': a, 'attempt': my_attempts.get(a.id)}
        for a in assessments
    ]
    return render(request, 'competencies/assessment_list.html', {
        'assessment_items': assessment_items,
        'competencies': Competency.objects.filter(is_active=True),
    })


@login_required
def generate_ai_assessment(request, competency_id):
    """Generate a fresh competency assessment via Gemini API and launch it."""
    competency = get_object_or_404(Competency, pk=competency_id, is_active=True)
    if request.method == 'POST':
        num_q = int(request.POST.get('num_questions', 5))
        difficulty = request.POST.get('difficulty', 'medium')
        from ai_engine.services import generate_topic_quiz
        questions_data = generate_topic_quiz(
            topic=competency.name,
            competency_name=competency.name,
            num_questions=num_q,
            difficulty=difficulty,
            question_type='mcq',
        )
        assessment = CompetencyAssessment.objects.create(
            title=f"{competency.name} — Gemini AI Assessment",
            competency=competency,
            description=f"AI-generated competency assessment covering {competency.name}.",
            duration_minutes=max(10, num_q * 2),
            passing_score=60.0,
            status='active',
            created_by=request.user,
        )
        for idx, q in enumerate(questions_data, start=1):
            AssessmentQuestion.objects.create(
                assessment=assessment,
                question_text=q['question'],
                option_a=q['option_a'],
                option_b=q['option_b'],
                option_c=q.get('option_c', ''),
                option_d=q.get('option_d', ''),
                correct_answer=q['correct_answer'],
                explanation=q.get('explanation', ''),
                difficulty=q.get('difficulty', difficulty),
                order=idx,
            )
        messages.success(request, f'Generated {len(questions_data)} Gemini AI questions for {competency.name}!')
        return redirect('competencies:take', pk=assessment.pk)
    return redirect('competencies:assessment_list')

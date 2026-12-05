"""Assessments (quiz) views."""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.conf import settings
from .models import GeneratedQuiz, QuizQuestion, QuizAttempt, QuizResponse


@login_required
def quiz_generator(request):
    """Quiz generation page — trainer/admin can generate from documents."""
    from documents.models import UploadedDocument
    from competencies.models import Competency

    if request.method == 'POST':
        doc_id = request.POST.get('document_id')
        num_q = int(request.POST.get('num_questions', 10))
        difficulty = request.POST.get('difficulty', 'medium')
        question_type = request.POST.get('question_type', 'mcq')
        topic = request.POST.get('topic', '').strip()
        competency_id = request.POST.get('competency_id')

        competency = None
        if competency_id:
            try:
                competency = Competency.objects.get(pk=competency_id)
            except Competency.DoesNotExist:
                pass

        doc = None
        text = ''
        if doc_id:
            doc = get_object_or_404(UploadedDocument, pk=doc_id)
            text = doc.extracted_text
        else:
            text = request.POST.get('manual_text', '').strip()

        from ai_engine.services import generate_mcqs, generate_topic_quiz
        if len(text) >= 100:
            questions_data = generate_mcqs(text, num_q, difficulty, topic, question_type=question_type)
        elif topic or competency:
            questions_data = generate_topic_quiz(
                topic=topic,
                competency_name=competency.name if competency else '',
                num_questions=num_q,
                difficulty=difficulty,
                question_type=question_type,
            )
        else:
            messages.error(request, 'Select a document, paste at least 100 characters, or specify a Topic / Competency for Gemini AI.')
            return redirect('assessments:generator')

        # Create the quiz
        quiz_title = request.POST.get('title') or f"Gemini Quiz - {topic or (competency.name if competency else 'Statistics')} ({difficulty.capitalize()})"

        is_demo = questions_data[0].get('_demo', False) if questions_data else False
        quiz = GeneratedQuiz.objects.create(
            title=quiz_title,
            source_document=doc,
            competency=competency,
            difficulty=difficulty,
            total_questions=len(questions_data),
            created_by=request.user,
            is_demo=is_demo,
            status='pending' if (request.user.is_trainer or request.user.is_admin_user) else 'published',
        )

        for i, q_data in enumerate(questions_data):
            QuizQuestion.objects.create(
                quiz=quiz,
                question_text=q_data['question'],
                question_type=q_data.get('question_type', question_type),
                option_a=q_data['option_a'],
                option_b=q_data['option_b'],
                option_c=q_data.get('option_c', ''),
                option_d=q_data.get('option_d', ''),
                correct_answer=q_data['correct_answer'],
                explanation=q_data.get('explanation', ''),
                topic=q_data.get('topic', topic),
                difficulty=q_data.get('difficulty', difficulty),
                source_reference=q_data.get('source_reference', ''),
                order=i + 1,
            )

        if is_demo:
            messages.warning(request, f'Quiz created with {len(questions_data)} demo questions (AI demo mode active). Connect a Gemini API key for real AI-generated questions.')
        else:
            messages.success(request, f'Quiz "{quiz.title}" generated with {len(questions_data)} questions!')

        return redirect('assessments:quiz_review', pk=quiz.pk)

    documents = UploadedDocument.objects.filter(
        status='ready'
    ).order_by('-uploaded_at')
    if not (request.user.is_admin_user or request.user.is_staff or request.user.is_trainer):
        documents = documents.filter(uploader=request.user)

    competencies = None
    try:
        from competencies.models import Competency
        competencies = Competency.objects.filter(is_active=True)
    except Exception:
        pass

    return render(request, 'assessments/generator.html', {
        'documents': documents,
        'competencies': competencies,
        'ai_demo_mode': settings.AI_DEMO_MODE,
    })


@login_required
def quiz_list(request):
    if request.user.is_admin_user or request.user.is_staff or request.user.is_trainer:
        quizzes = GeneratedQuiz.objects.all().select_related('competency', 'created_by')
    else:
        quizzes = GeneratedQuiz.objects.filter(status='published').select_related('competency')
    return render(request, 'assessments/quiz_list.html', {'quizzes': quizzes})


@login_required
def quiz_review(request, pk):
    quiz = get_object_or_404(GeneratedQuiz, pk=pk)
    questions = quiz.questions.all()
    can_manage = request.user.is_admin_user or request.user.is_staff or request.user.is_trainer

    if request.method == 'POST' and can_manage:
        action = request.POST.get('action')
        if action == 'publish':
            quiz.status = 'published'
            quiz.reviewed_by = request.user
            quiz.save()
            messages.success(request, f'Quiz "{quiz.title}" published successfully!')
            return redirect('assessments:quiz_list')
        elif action == 'archive':
            quiz.status = 'archived'
            quiz.save()
            messages.info(request, 'Quiz archived.')
            return redirect('assessments:quiz_list')
        elif action == 'edit_question':
            q_id = request.POST.get('question_id')
            q_obj = get_object_or_404(QuizQuestion, pk=q_id, quiz=quiz)
            q_obj.question_text = request.POST.get('question_text', q_obj.question_text).strip()
            q_obj.option_a = request.POST.get('option_a', q_obj.option_a).strip()
            q_obj.option_b = request.POST.get('option_b', q_obj.option_b).strip()
            q_obj.option_c = request.POST.get('option_c', q_obj.option_c).strip()
            q_obj.option_d = request.POST.get('option_d', q_obj.option_d).strip()
            q_obj.correct_answer = request.POST.get('correct_answer', q_obj.correct_answer).strip().lower()
            q_obj.explanation = request.POST.get('explanation', q_obj.explanation).strip()
            q_obj.save()
            if quiz.status == 'pending':
                quiz.status = 'reviewed'
                quiz.reviewed_by = request.user
                quiz.save()
            messages.success(request, f'Question #{q_obj.order} updated.')
            return redirect('assessments:quiz_review', pk=quiz.pk)

    return render(request, 'assessments/quiz_review.html', {
        'quiz': quiz,
        'questions': questions,
        'can_manage': can_manage,
    })


@login_required
def attempt_quiz(request, pk):
    quiz = get_object_or_404(GeneratedQuiz, pk=pk, status='published')
    questions = list(quiz.questions.all())

    # Check for existing incomplete attempt
    attempt = QuizAttempt.objects.filter(
        learner=request.user, quiz=quiz, status='in_progress'
    ).first()

    if not attempt:
        # Check if already completed
        completed = QuizAttempt.objects.filter(
            learner=request.user, quiz=quiz, status='completed'
        ).first()
        if completed:
            messages.info(request, 'You have already completed this quiz.')
            return redirect('assessments:quiz_result', pk=completed.pk)

        attempt = QuizAttempt.objects.create(
            learner=request.user,
            quiz=quiz,
            total_questions=len(questions),
        )

    if request.method == 'POST':
        # Save responses and evaluate
        correct_count = 0
        for question in questions:
            answer = request.POST.get(f'q_{question.id}', '')
            is_correct = answer.lower() == question.correct_answer.lower()
            if is_correct:
                correct_count += 1
            QuizResponse.objects.update_or_create(
                attempt=attempt,
                question=question,
                defaults={'selected_answer': answer, 'is_correct': is_correct}
            )

        score = round((correct_count / len(questions)) * 100, 1) if questions else 0
        attempt.correct_answers = correct_count
        attempt.score = score
        attempt.status = 'completed'
        attempt.completed_at = timezone.now()
        attempt.save()

        # Update learner competency score if quiz has a competency
        if quiz.competency:
            _update_competency_score(request.user, quiz.competency, score)

        messages.success(request, f'Quiz submitted! Your score: {score}%')
        return redirect('assessments:quiz_result', pk=attempt.pk)

    # GET — show quiz
    return render(request, 'assessments/attempt.html', {
        'quiz': quiz,
        'questions': questions,
        'attempt': attempt,
    })


def _update_competency_score(user, competency, new_score):
    """Update learner competency score with exponential moving average."""
    from competencies.models import LearnerCompetency
    from django.utils import timezone
    lc, created = LearnerCompetency.objects.get_or_create(
        learner=user, competency=competency
    )
    if created or lc.current_score == 0:
        lc.current_score = new_score
    else:
        # Weighted average: 70% new, 30% old
        lc.current_score = round(0.7 * new_score + 0.3 * lc.current_score, 1)
    lc.attempts_count += 1
    lc.last_assessed = timezone.now()
    lc.save()


@login_required
def quiz_result(request, pk):
    attempt = get_object_or_404(QuizAttempt, pk=pk, learner=request.user)
    responses = attempt.responses.select_related('question').all()

    response_map = {}
    for r in responses:
        response_map[r.question.id] = r

    questions_with_results = []
    for q in attempt.quiz.questions.all():
        resp = response_map.get(q.id)
        questions_with_results.append({
            'question': q,
            'response': resp,
            'is_correct': resp.is_correct if resp else False,
            'selected': resp.selected_answer if resp else '',
        })

    return render(request, 'assessments/result.html', {
        'attempt': attempt,
        'questions_with_results': questions_with_results,
    })


@login_required
def quiz_history(request):
    attempts = QuizAttempt.objects.filter(
        learner=request.user, status='completed'
    ).select_related('quiz').order_by('-completed_at')
    return render(request, 'assessments/history.html', {'attempts': attempts})

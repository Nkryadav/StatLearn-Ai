"""
Management command: load_sample_data
Populates the database with realistic demo data for StatLearn AI.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = 'Load sample data for StatLearn AI demonstration'

    def handle(self, *args, **options):
        self.stdout.write('Loading sample data for StatLearn AI...\n')
        self._create_departments()
        self._create_competencies()
        self._create_users()
        self._create_courses()
        self._create_assessments()
        self._create_sample_quizzes()
        self._create_igot_courses()
        self.stdout.write(self.style.SUCCESS('\nâœ“ Sample data loaded successfully!\n'))
        self.stdout.write('  Admin:   admin / admin123\n')
        self.stdout.write('  Trainer: trainer1 / trainer123\n')
        self.stdout.write('  Learner: learner1 / learner123\n')

    def _create_departments(self):
        from accounts.models import Department
        departments = [
            ('Ministry of Statistics and PI', 'MOSPI'),
            ('National Statistical Office', 'NSO'),
            ('Central Statistics Office', 'CSO'),
            ('Office of the Registrar General', 'ORG'),
            ('National Sample Survey Office', 'NSSO'),
            ('Directorate of Economics and Statistics', 'DES'),
            ('Planning Commission Secretariat', 'PCS'),
            ('Economic Advisor Office', 'EAO'),
        ]
        for name, code in departments:
            Department.objects.get_or_create(name=name, defaults={'code': code, 'description': f'Department: {name}'})
        self.stdout.write('  âœ“ Departments created')

    def _create_competencies(self):
        from competencies.models import Competency
        competencies_data = [
            ('Statistical Methods', 'STAT001', 'statistical', 'Fundamental statistical methods and mathematical statistics', 80),
            ('Survey Methodology', 'SURV001', 'statistical', 'Principles and practice of survey design and execution', 80),
            ('Sampling Techniques', 'SAMP001', 'statistical', 'Probability and non-probability sampling methods', 75),
            ('Data Collection', 'DATA001', 'statistical', 'Methods, tools and processes for data collection', 75),
            ('Data Validation and Quality Assurance', 'QUAL001', 'statistical', 'Ensuring data accuracy, completeness, and consistency', 85),
            ('Statistical Data Analysis', 'ANAL001', 'statistical', 'Applied statistical analysis methods and interpretation', 80),
            ('Data Visualization', 'VIZZ001', 'statistical', 'Visual representation of statistical data and findings', 70),
            ('Official Statistics', 'OFST001', 'statistical', 'Principles and practice of official statistics production', 85),
            ('National Accounts Statistics', 'NACT001', 'statistical', 'GDP, GNP, and national income accounting', 80),
            ('Census and Survey Operations', 'CENS001', 'statistical', 'Planning and executing large-scale census and survey operations', 75),
            ('Python for Statistical Analysis', 'PYTH001', 'technical', 'Python programming for data analysis and statistics', 70),
            ('Database Management', 'DBMS001', 'technical', 'Relational databases and data management for statistics', 70),
        ]
        for name, code, domain, desc, req_score in competencies_data:
            Competency.objects.get_or_create(
                code=code,
                defaults={'name': name, 'domain': domain, 'description': desc, 'required_score': req_score}
            )
        self.stdout.write('  âœ“ Competencies created')

    def _create_users(self):
        from accounts.models import Department

        dept = Department.objects.first()

        # Admin
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser('admin', 'admin@statlearn.gov.in', 'admin123')
            admin.role = 'admin'
            admin.first_name = 'System'
            admin.last_name = 'Administrator'
            admin.department = dept
            admin.designation = 'System Administrator'
            admin.save()

        # Trainer
        if not User.objects.filter(username='trainer1').exists():
            trainer = User.objects.create_user('trainer1', 'trainer@statlearn.gov.in', 'trainer123')
            trainer.role = 'trainer'
            trainer.first_name = 'Dr. Priya'
            trainer.last_name = 'Sharma'
            trainer.department = dept
            trainer.designation = 'Senior Statistical Trainer'
            trainer.save()

        # Learners
        learners_data = [
            ('learner1', 'learner1@gov.in', 'learner123', 'Rahul', 'Kumar', 'Statistical Officer'),
            ('learner2', 'learner2@gov.in', 'learner123', 'Meera', 'Patel', 'Data Analyst'),
            ('learner3', 'learner3@gov.in', 'learner123', 'Arjun', 'Singh', 'Survey Coordinator'),
        ]
        for username, email, password, first, last, designation in learners_data:
            if not User.objects.filter(username=username).exists():
                u = User.objects.create_user(username, email, password)
                u.role = 'learner'
                u.first_name = first
                u.last_name = last
                u.department = dept
                u.designation = designation
                u.save()

        self.stdout.write('  âœ“ Users created')

    def _create_courses(self):
        from learning.models import Course
        from learning.youtube_service import sync_curated_youtube_courses

        Course.objects.filter(source=Course.SOURCE_INTERNAL, youtube_playlist_id='').delete()
        count = sync_curated_youtube_courses()
        self.stdout.write(f'  OK {count} YouTube playlist courses synced')

    def _create_assessments(self):
        from competencies.models import Competency, CompetencyAssessment, AssessmentQuestion
        import random

        admin = User.objects.filter(role='admin').first() or User.objects.filter(is_superuser=True).first()

        assessment_data = [
            {
                'competency_code': 'STAT001',
                'title': 'Statistical Methods Assessment',
                'questions': [
                    {
                        'q': 'Which measure of central tendency is most affected by extreme values (outliers)?',
                        'a': 'Mean', 'b': 'Median', 'c': 'Mode', 'd': 'Geometric Mean',
                        'correct': 'a', 'diff': 'easy',
                        'exp': 'The mean uses all values in its calculation, making it sensitive to extreme values.',
                    },
                    {
                        'q': 'In a normal distribution, approximately what percentage of data falls within one standard deviation of the mean?',
                        'a': '50%', 'b': '68%', 'c': '95%', 'd': '99.7%',
                        'correct': 'b', 'diff': 'medium',
                        'exp': 'The 68-95-99.7 rule: 68% within Â±1Ïƒ, 95% within Â±2Ïƒ, 99.7% within Â±3Ïƒ.',
                    },
                    {
                        'q': 'What is the null hypothesis in a statistical test?',
                        'a': 'The hypothesis that the researcher wants to prove',
                        'b': 'A statement of no effect or no difference',
                        'c': 'The alternative hypothesis',
                        'd': 'A hypothesis with zero probability',
                        'correct': 'b', 'diff': 'medium',
                        'exp': 'The null hypothesis (Hâ‚€) assumes no effect, relationship, or difference exists.',
                    },
                    {
                        'q': 'Which type of data is measured on a scale with a true zero point?',
                        'a': 'Nominal', 'b': 'Ordinal', 'c': 'Interval', 'd': 'Ratio',
                        'correct': 'd', 'diff': 'hard',
                        'exp': 'Ratio data has a meaningful zero point (e.g., height, weight, income).',
                    },
                    {
                        'q': 'The standard error of the mean measures:',
                        'a': 'The standard deviation of the population',
                        'b': 'The variability of sample means around the population mean',
                        'c': 'The error in data collection',
                        'd': 'The range of the sample',
                        'correct': 'b', 'diff': 'hard',
                        'exp': 'Standard error = Ïƒ/âˆšn; it measures precision of the sample mean as an estimate of population mean.',
                    },
                ],
            },
            {
                'competency_code': 'SURV001',
                'title': 'Survey Methodology Assessment',
                'questions': [
                    {
                        'q': 'Which sampling method gives every unit in the population an equal probability of selection?',
                        'a': 'Convenience sampling', 'b': 'Purposive sampling',
                        'c': 'Simple random sampling', 'd': 'Quota sampling',
                        'correct': 'c', 'diff': 'easy',
                        'exp': 'Simple Random Sampling (SRS) assigns equal probability to all units.',
                    },
                    {
                        'q': 'Non-response bias in surveys occurs when:',
                        'a': 'The questionnaire is too long',
                        'b': 'Non-respondents differ systematically from respondents',
                        'c': 'The interviewer makes recording errors',
                        'd': 'The sample size is too small',
                        'correct': 'b', 'diff': 'medium',
                        'exp': 'Non-response bias is introduced when the characteristics of non-respondents differ systematically from respondents.',
                    },
                    {
                        'q': 'What is a sampling frame?',
                        'a': 'The physical boundary of the survey area',
                        'b': 'A list or map of all units in the target population',
                        'c': 'The time period covered by the survey',
                        'd': 'The questionnaire structure',
                        'correct': 'b', 'diff': 'easy',
                        'exp': 'A sampling frame is the list from which the sample is drawn; it should closely match the target population.',
                    },
                    {
                        'q': 'Stratified random sampling is most beneficial when:',
                        'a': 'The population is homogeneous',
                        'b': 'There are distinct subgroups that differ on the variable of interest',
                        'c': 'The population is very large',
                        'd': 'We need to minimize time and cost',
                        'correct': 'b', 'diff': 'medium',
                        'exp': 'Stratified sampling improves precision when the population has identifiable subgroups (strata) with different characteristics.',
                    },
                    {
                        'q': 'The design effect (DEFF) in complex surveys measures:',
                        'a': 'The effect of survey design on response rates',
                        'b': 'The ratio of the variance of a complex design to that of SRS',
                        'c': 'The interviewer effect on data quality',
                        'd': 'The cost efficiency of the survey design',
                        'correct': 'b', 'diff': 'hard',
                        'exp': 'DEFF = Var(complex design) / Var(SRS). Values > 1 indicate loss of efficiency from clustering.',
                    },
                ],
            },
        ]

        for adata in assessment_data:
            try:
                comp = Competency.objects.get(code=adata['competency_code'])
                assessment, created = CompetencyAssessment.objects.get_or_create(
                    title=adata['title'],
                    defaults={
                        'competency': comp,
                        'description': f'Assessment for {comp.name}',
                        'duration_minutes': 20,
                        'passing_score': 60,
                        'status': 'active',
                        'created_by': admin,
                    }
                )
                if created:
                    for i, q in enumerate(adata['questions']):
                        AssessmentQuestion.objects.create(
                            assessment=assessment,
                            question_text=q['q'],
                            option_a=q['a'],
                            option_b=q['b'],
                            option_c=q.get('c', ''),
                            option_d=q.get('d', ''),
                            correct_answer=q['correct'],
                            difficulty=q['diff'],
                            explanation=q.get('exp', ''),
                            order=i + 1,
                        )
            except Competency.DoesNotExist:
                pass

        self.stdout.write('  âœ“ Assessments and questions created')

    def _create_sample_quizzes(self):
        from assessments.models import GeneratedQuiz, QuizQuestion
        from competencies.models import Competency
        from ai_engine.services import generate_topic_quiz

        if GeneratedQuiz.objects.exists():
            self.stdout.write('  OK Quizzes already present')
            return

        trainer = User.objects.filter(role='trainer').first() or User.objects.first()
        seeds = [
            ('SURV001', 'Survey Methodology & Sampling Quiz', 'medium', 5),
            ('PYTH001', 'Python & Pandas Statistical Analysis Quiz', 'easy', 5),
        ]
        for code, title, diff, num_q in seeds:
            comp = Competency.objects.filter(code=code).first()
            questions = generate_topic_quiz(
                topic=title,
                competency_name=comp.name if comp else title,
                num_questions=num_q,
                difficulty=diff,
                question_type='mcq',
            )
            is_demo = questions[0].get('_demo', False) if questions else False
            quiz = GeneratedQuiz.objects.create(
                title=title,
                competency=comp,
                difficulty=diff,
                total_questions=len(questions),
                duration_minutes=15,
                status='published',
                created_by=trainer,
                reviewed_by=trainer,
                is_demo=is_demo,
            )
            for idx, q in enumerate(questions, start=1):
                QuizQuestion.objects.create(
                    quiz=quiz,
                    question_text=q['question'],
                    question_type=q.get('question_type', 'mcq'),
                    option_a=q['option_a'],
                    option_b=q['option_b'],
                    option_c=q.get('option_c', ''),
                    option_d=q.get('option_d', ''),
                    correct_answer=q['correct_answer'],
                    explanation=q.get('explanation', ''),
                    topic=q.get('topic', title),
                    difficulty=q.get('difficulty', diff),
                    source_reference=q.get('source_reference', ''),
                    order=idx,
                )
        self.stdout.write('  OK Sample Gemini quizzes created')

    def _create_igot_courses(self):
        from igot_integration.services import IGOTPlatformAdapter
        count = IGOTPlatformAdapter.sync_static_catalog()
        self.stdout.write(f'  OK {count} static iGOT Karmayogi courses synced')


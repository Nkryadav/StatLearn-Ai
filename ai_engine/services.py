"""
AI Engine — Google Gemini service layer using google-genai SDK.
Handles: MCQ & True/False generation, competency gap reports, RAG chat,
document summarization, and personalized recommendations.
"""
import json
import re
import logging
from django.conf import settings

logger = logging.getLogger(__name__)

DEMO_MCQ = [
    {
        "question": "Which sampling technique gives every element in the population an equal chance of being selected?",
        "option_a": "Cluster sampling",
        "option_b": "Stratified sampling",
        "option_c": "Simple random sampling",
        "option_d": "Systematic sampling",
        "correct_answer": "c",
        "explanation": "Simple random sampling (SRS) assigns an equal probability of selection to every unit in the population.",
        "topic": "Sampling Techniques",
        "difficulty": "easy",
        "source_reference": "Demo content",
        "question_type": "mcq",
    },
    {
        "question": "What does GDP stand for in National Accounts Statistics?",
        "option_a": "Gross Domestic Product",
        "option_b": "General Development Plan",
        "option_c": "Gross Departmental Procurement",
        "option_d": "Global Development Programme",
        "correct_answer": "a",
        "explanation": "GDP stands for Gross Domestic Product, the total monetary value of goods and services produced within a country's borders.",
        "topic": "National Accounts Statistics",
        "difficulty": "easy",
        "source_reference": "Demo content",
        "question_type": "mcq",
    },
    {
        "question": "Which of the following is NOT a measure of central tendency?",
        "option_a": "Mean",
        "option_b": "Median",
        "option_c": "Variance",
        "option_d": "Mode",
        "correct_answer": "c",
        "explanation": "Variance is a measure of dispersion, not central tendency. Mean, Median, and Mode are measures of central tendency.",
        "topic": "Statistical Methods",
        "difficulty": "easy",
        "source_reference": "Demo content",
        "question_type": "mcq",
    },
    {
        "question": "In survey methodology, what is a 'non-response bias'?",
        "option_a": "Error from using wrong sampling frame",
        "option_b": "Systematic difference between respondents and non-respondents",
        "option_c": "Measurement error in survey instruments",
        "option_d": "Random error in data entry",
        "correct_answer": "b",
        "explanation": "Non-response bias occurs when people who do not respond to a survey differ systematically from those who do.",
        "topic": "Survey Methodology",
        "difficulty": "medium",
        "source_reference": "Demo content",
        "question_type": "mcq",
    },
    {
        "question": "Which Python library is primarily used for tabular data manipulation and analysis?",
        "option_a": "NumPy",
        "option_b": "Pandas",
        "option_c": "Matplotlib",
        "option_d": "SciPy",
        "correct_answer": "b",
        "explanation": "Pandas is the primary library for data manipulation and analysis in Python, providing DataFrames and Series.",
        "topic": "Python for Statistical Analysis",
        "difficulty": "easy",
        "source_reference": "Demo content",
        "question_type": "mcq",
    },
    {
        "question": "What is stratified random sampling?",
        "option_a": "Sampling where only volunteers are selected",
        "option_b": "Dividing the population into subgroups and sampling from each",
        "option_c": "Selecting every nth element from a list",
        "option_d": "Sampling entire geographic clusters",
        "correct_answer": "b",
        "explanation": "Stratified sampling divides the population into homogeneous subgroups (strata) and draws random samples from each stratum.",
        "topic": "Sampling Techniques",
        "difficulty": "medium",
        "source_reference": "Demo content",
        "question_type": "mcq",
    },
    {
        "question": "The Consumer Price Index (CPI) measures:",
        "option_a": "Changes in government expenditure",
        "option_b": "Changes in prices of goods and services consumed by households",
        "option_c": "Changes in industrial production",
        "option_d": "Changes in export prices",
        "correct_answer": "b",
        "explanation": "CPI measures the average change in prices paid by households for a representative basket of goods and services.",
        "topic": "Official Statistics",
        "difficulty": "medium",
        "source_reference": "Demo content",
        "question_type": "mcq",
    },
    {
        "question": "What is the purpose of data validation in statistical surveys?",
        "option_a": "To increase sample size",
        "option_b": "To ensure collected data meets quality standards",
        "option_c": "To publish final results",
        "option_d": "To design the questionnaire",
        "correct_answer": "b",
        "explanation": "Data validation ensures that collected data is accurate, complete, consistent, and meets predefined quality standards.",
        "topic": "Data Validation and Quality Assurance",
        "difficulty": "easy",
        "source_reference": "Demo content",
        "question_type": "mcq",
    },
    {
        "question": "Which chart is best for showing the composition of a whole?",
        "option_a": "Line chart",
        "option_b": "Scatter plot",
        "option_c": "Pie chart",
        "option_d": "Box plot",
        "correct_answer": "c",
        "explanation": "Pie charts show how individual parts contribute to a whole, making them suitable for composition analysis.",
        "topic": "Data Visualization",
        "difficulty": "easy",
        "source_reference": "Demo content",
        "question_type": "mcq",
    },
    {
        "question": "In hypothesis testing, the p-value represents:",
        "option_a": "The probability that the null hypothesis is true",
        "option_b": "The significance level chosen by the researcher",
        "option_c": "The probability of observing results at least as extreme as the sample, assuming the null hypothesis is true",
        "option_d": "The power of the statistical test",
        "correct_answer": "c",
        "explanation": "The p-value is the probability of obtaining test results at least as extreme as the observed results, under the assumption that the null hypothesis is true.",
        "topic": "Statistical Data Analysis",
        "difficulty": "hard",
        "source_reference": "Demo content",
        "question_type": "mcq",
    },
]

DEMO_TRUE_FALSE = [
    {
        "question": "In Simple Random Sampling, every unit in the sampling frame has a known and equal non-zero probability of selection.",
        "option_a": "True",
        "option_b": "False",
        "option_c": "",
        "option_d": "",
        "correct_answer": "a",
        "explanation": "Simple Random Sampling ensures equal probability of selection for every population unit.",
        "topic": "Sampling Techniques",
        "difficulty": "easy",
        "source_reference": "Demo content",
        "question_type": "true_false",
    },
    {
        "question": "Sampling error can be completely eliminated by increasing the questionnaire length.",
        "option_a": "True",
        "option_b": "False",
        "option_c": "",
        "option_d": "",
        "correct_answer": "b",
        "explanation": "Sampling error is reduced by increasing sample size or improving sampling design, not questionnaire length.",
        "topic": "Survey Methodology",
        "difficulty": "medium",
        "source_reference": "Demo content",
        "question_type": "true_false",
    },
]

DEMO_CHAT_RESPONSES = {
    "default": (
        "I'm StatLearn AI's learning assistant (fallback demo response).\n\n"
        "I can help you with:\n"
        "- **Statistical concepts**: sampling, surveys, data quality, national accounts\n"
        "- **Study guidance**: competency gap analysis and learning recommendations\n"
        "- **Document Q&A**: upload a document and ask questions grounded in its content\n\n"
        "Please ask any statistics or survey methodology question!"
    ),
    "sampling": (
        "**Sampling Techniques** are methods used to select a representative subset from a population.\n\n"
        "**Key Probability Methods:**\n"
        "- **Simple Random Sampling (SRS)**: Equal probability for every unit\n"
        "- **Stratified Sampling**: Population divided into homogeneous strata; samples drawn from each\n"
        "- **Cluster / Multi-stage Sampling**: Geographic or administrative clusters sampled first\n"
        "- **Systematic Sampling**: Selecting every k-th unit after a random start\n"
        "- **PPS Sampling**: Probability Proportional to Size, widely used in NSSO surveys"
    ),
}


def _get_genai_client():
    """Return configured google.genai.Client with fast failover or None."""
    api_key = getattr(settings, 'GEMINI_API_KEY', '')
    if not api_key:
        return None
    try:
        from google import genai
        from google.genai import types
        return genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=12000,
                retry_options=types.HttpRetryOptions(attempts=1),
            ),
        )
    except Exception as e:
        logger.error(f"Gemini client init error: {e}")
        return None


def _generate_with_fallback(prompt: str, json_mode: bool = False) -> str:
    """Call Gemini generate_content trying configured model candidates in order."""
    client = _get_genai_client()
    if not client:
        raise RuntimeError("Gemini API key not configured")

    from google.genai import types
    models = getattr(settings, 'GEMINI_MODELS', [
        'gemini-3.5-flash-lite',
        'gemini-3.5-flash',
        'gemini-3.8-flash',
    ])
    config = types.GenerateContentConfig(response_mime_type='application/json') if json_mode else None
    last_err = None
    for model_name in models:
        try:
            kwargs = {'model': model_name, 'contents': prompt}
            if config and not model_name.startswith('gemma'):
                kwargs['config'] = config
            response = client.models.generate_content(**kwargs)
            if response and getattr(response, 'text', None):
                return response.text.strip()
        except Exception as e:
            last_err = e
            logger.warning(f"Gemini model {model_name} failed: {e}")
            continue
    raise last_err or RuntimeError("All Gemini models failed")


def _parse_and_validate_questions(raw: str, question_type: str, default_topic: str,
                                  default_difficulty: str, default_ref: str = '') -> list[dict]:
    """Parse Gemini JSON response and validate question schema safely."""
    cleaned = re.sub(r'^```(?:json)?\s*', '', raw.strip())
    cleaned = re.sub(r'\s*```$', '', cleaned)
    match = re.search(r'\[.*\]', cleaned, re.DOTALL)
    if match:
        cleaned = match.group(0)
    try:
        questions = json.loads(cleaned)
    except json.JSONDecodeError:
        # Escape stray unescaped backslashes (e.g. LaTeX or Windows paths)
        repaired = re.sub(r'\\(?![\\"/bfnrtu])', r'\\\\', cleaned)
        questions = json.loads(repaired)

    if not isinstance(questions, list):
        raise ValueError("Expected JSON array from Gemini")

    validated = []
    valid_answers = {'a', 'b'} if question_type == 'true_false' else {'a', 'b', 'c', 'd'}
    for q in questions:
        if not isinstance(q, dict):
            continue
        if not all(k in q for k in ('question', 'option_a', 'option_b', 'correct_answer')):
            continue
        ans = str(q['correct_answer']).strip().lower()[:1]
        if ans not in valid_answers:
            ans = 'a'
        diff_val = str(q.get('difficulty', default_difficulty)).lower()
        if diff_val not in ('easy', 'medium', 'hard'):
            diff_val = default_difficulty
        validated.append({
            'question': str(q['question']).strip(),
            'option_a': 'True' if question_type == 'true_false' else str(q['option_a']).strip(),
            'option_b': 'False' if question_type == 'true_false' else str(q['option_b']).strip(),
            'option_c': '' if question_type == 'true_false' else str(q.get('option_c', '')).strip(),
            'option_d': '' if question_type == 'true_false' else str(q.get('option_d', '')).strip(),
            'correct_answer': ans,
            'explanation': str(q.get('explanation', '')).strip(),
            'topic': str(q.get('topic', default_topic)).strip(),
            'difficulty': diff_val,
            'source_reference': str(q.get('source_reference', default_ref)).strip(),
            'question_type': question_type,
            '_demo': False,
        })
    if not validated:
        raise ValueError("No valid questions parsed from Gemini output")
    return validated


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Generate embeddings for a list of strings using Gemini embedding model."""
    client = _get_genai_client()
    if not client or not texts:
        return []
    embed_model = getattr(settings, 'GEMINI_EMBEDDING_MODEL', 'gemini-embedding-001')
    vectors = []
    # Batch in small chunks to respect payload limits
    batch_size = 20
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        res = client.models.embed_content(model=embed_model, contents=batch)
        for emb in res.embeddings:
            vectors.append(list(emb.values))
    return vectors


def _demo_questions(num_questions: int, question_type: str) -> list[dict]:
    pool = DEMO_TRUE_FALSE if question_type == 'true_false' else DEMO_MCQ
    result = []
    for idx in range(num_questions):
        item = dict(pool[idx % len(pool)])
        item['_demo'] = True
        result.append(item)
    return result


def generate_mcqs(text: str, num_questions: int = 10, difficulty: str = 'medium',
                  topic: str = '', question_type: str = 'mcq') -> list[dict]:
    """
    Generate MCQs or True/False questions from text using Gemini API.
    Falls back to clearly labeled demo questions if AI_DEMO_MODE=True or API fails.
    """
    if settings.AI_DEMO_MODE:
        return _demo_questions(num_questions, question_type)

    if question_type == 'true_false':
        type_instructions = (
            '- Question type: True/False only.\n'
            '- Set "option_a": "True", "option_b": "False", "option_c": "", "option_d": "".\n'
            '- "correct_answer" must be "a" (True) or "b" (False).'
        )
    else:
        type_instructions = (
            '- Question type: Multiple Choice (4 distinct options).\n'
            '- Provide "option_a", "option_b", "option_c", "option_d".\n'
            '- "correct_answer" must be one of "a", "b", "c", "d".'
        )

    prompt = f"""You are an expert educator creating a rigorous assessment for Indian government statistical officers.

Generate exactly {num_questions} questions strictly based on the CONTENT provided below.

Requirements:
- Difficulty: {difficulty}
{type_instructions}
- Topic focus: {topic if topic else 'derived from the content'}
- Every question must be grounded in facts or concepts from the provided content.

Return ONLY a valid JSON array with this exact schema:
[
  {{
    "question": "Question text here?",
    "option_a": "First option",
    "option_b": "Second option",
    "option_c": "Third option",
    "option_d": "Fourth option",
    "correct_answer": "a",
    "explanation": "Concise explanation referencing the concept",
    "topic": "Specific topic from the content",
    "difficulty": "{difficulty}",
    "source_reference": "Short quote or section hint from content"
  }}
]

CONTENT:
{text[:12000]}

Return only the JSON array, with no markdown or extra commentary."""

    try:
        raw = _generate_with_fallback(prompt, json_mode=True)
        validated = _parse_and_validate_questions(raw, question_type, topic, difficulty)
        return validated[:num_questions]

    except Exception as e:
        logger.error(f"MCQ generation error: {e}")
        return _demo_questions(num_questions, question_type)


def generate_topic_quiz(topic: str, competency_name: str = '', num_questions: int = 10,
                        difficulty: str = 'medium', question_type: str = 'mcq') -> list[dict]:
    """
    Generate a quiz directly from a statistical topic or competency via Gemini API
    (no uploaded document required).
    """
    subject = topic.strip() or competency_name.strip() or "India Official Statistical System"
    synthetic_context = (
        f"Subject: {subject}\n"
        f"Competency Domain: {competency_name or subject}\n"
        f"Target Audience: Indian Government Statistical Officers (MoSPI / NSO / CSO / State DES).\n"
        f"Cover core principles, formulas/definitions, practical field/survey applications, "
        f"data quality considerations, and official Indian statistical standards related to {subject}."
    )
    if settings.AI_DEMO_MODE:
        return _demo_questions(num_questions, question_type)

    if question_type == 'true_false':
        type_instructions = (
            '- Question type: True/False only.\n'
            '- Set "option_a": "True", "option_b": "False", "option_c": "", "option_d": "".\n'
            '- "correct_answer" must be "a" (True) or "b" (False).'
        )
    else:
        type_instructions = (
            '- Question type: Multiple Choice (4 distinct options).\n'
            '- Provide "option_a", "option_b", "option_c", "option_d".\n'
            '- "correct_answer" must be one of "a", "b", "c", "d".'
        )

    prompt = f"""You are a senior psychometrician and statistics educator for India's Official Statistical System.

Generate exactly {num_questions} high-quality {difficulty}-level questions on:
{synthetic_context}

Requirements:
{type_instructions}
- Questions should test conceptual clarity and real-world statistical application.
- Avoid trivial or ambiguous phrasing.

Return ONLY a valid JSON array with this exact schema:
[
  {{
    "question": "Question text here?",
    "option_a": "First option",
    "option_b": "Second option",
    "option_c": "Third option",
    "option_d": "Fourth option",
    "correct_answer": "a",
    "explanation": "Clear explanation of why the answer is correct",
    "topic": "{subject}",
    "difficulty": "{difficulty}",
    "source_reference": "Gemini AI - {subject}"
  }}
]

Return only the JSON array."""

    try:
        raw = _generate_with_fallback(prompt, json_mode=True)
        validated = _parse_and_validate_questions(
            raw, question_type, subject, difficulty, default_ref=f'Gemini AI - {subject}'
        )
        return validated[:num_questions]
    except Exception as e:
        logger.error(f"Topic quiz generation error: {e}")
        return _demo_questions(num_questions, question_type)


def generate_gap_report(learner_name: str, gap_data: list[dict]) -> str:
    """
    Generate a personalized competency gap analysis narrative.
    gap_data: list of dicts with keys: competency, current_score, required_score, gap
    """
    if settings.AI_DEMO_MODE:
        gaps = [d for d in gap_data if d.get('gap', 0) > 0]
        if not gaps:
            return f"**{learner_name}** has met or exceeded all required competency levels. Excellent work!"
        gap_names = ', '.join(d['competency'] for d in gaps[:3])
        return (
            f"**Demo Mode** — AI-generated report not available without a Gemini API key.\n\n"
            f"**{learner_name}**, your assessment shows competency gaps in: **{gap_names}**. "
            f"Prioritize these areas through targeted training courses."
        )

    gaps_text = '\n'.join(
        f"- {d['competency']}: Current {d['current_score']}% | Required {d['required_score']}% | Gap {d['gap']}%"
        for d in gap_data
    )
    prompt = f"""You are an expert learning advisor for India's Official Statistical System (MoSPI / NSO / iGOT Karmayogi).

Generate a personalized competency gap analysis report for {learner_name}.

Competency assessment results:
{gaps_text}

Write a clear, encouraging 180-250 word report that:
1. Summarizes the officer's overall competency profile
2. Highlights the top competency gaps needing immediate focus
3. Recommends a practical learning sequence (foundational -> applied)
4. Connects improvements to official statistical operations (surveys, data quality, national accounts)

Use concise professional formatting."""

    try:
        return _generate_with_fallback(prompt)
    except Exception as e:
        logger.error(f"Gap report generation error: {e}")
        gaps = [d for d in gap_data if d.get('gap', 0) > 0]
        if not gaps:
            return f"{learner_name} has met all required competency thresholds."
        gap_names = ', '.join(d['competency'] for d in gaps[:3])
        return (
            f"**Summary Report (Offline Fallback)**\n\n"
            f"{learner_name} currently has priority competency gaps in **{gap_names}**. "
            f"Review the detailed gap table below and enroll in recommended internal or iGOT Karmayogi courses."
        )


def chat_with_ai(message: str, context_text: str = '', history: list = None, sources: list = None) -> dict:
    """
    Chat with Gemini, optionally using RAG retrieved document context.
    Returns: {response: str, sources: list, is_demo: bool}
    """
    sources = sources or []
    if settings.AI_DEMO_MODE:
        response_text = DEMO_CHAT_RESPONSES['default']
        for keyword in ['sampling', 'cpi', 'gdp', 'survey']:
            if keyword in message.lower():
                response_text = DEMO_CHAT_RESPONSES['sampling']
                break
        return {'response': response_text, 'sources': sources, 'is_demo': True}

    system_prompt = (
        "You are StatLearn AI's learning assistant for India's Official Statistical System.\n"
        "You specialize in:\n"
        "- Survey methodology, sampling design, and census operations\n"
        "- Official statistics (CPI, IIP, National Accounts / GDP, PLFS)\n"
        "- Data validation, quality assurance (DQAF), and statistical analysis\n"
        "- Python (pandas, numpy, scipy) and database management for statistics\n"
        "Explain concepts clearly, cite uploaded document excerpts when provided, and help learners understand incorrect quiz answers."
    )

    if context_text:
        system_prompt += (
            "\n\nRETRIEVED DOCUMENT CONTEXT (prioritize this when answering document-related questions):\n"
            f"{context_text[:6000]}"
        )

    history_text = ''
    if history:
        for msg in history[-6:]:
            role = 'User' if msg['role'] == 'user' else 'Assistant'
            history_text += f"{role}: {msg['content']}\n"

    full_prompt = f"{system_prompt}\n\n{history_text}User: {message}\nAssistant:"

    try:
        text = _generate_with_fallback(full_prompt)
        return {'response': text, 'sources': sources, 'is_demo': False}
    except Exception as e:
        logger.error(f"Chat error: {e}")
        return {
            'response': f"AI service temporarily unavailable ({type(e).__name__}). Please try again in a moment.",
            'sources': sources,
            'is_demo': False,
        }


def summarize_document(title: str, text: str) -> str:
    """Summarize an uploaded learning document using Gemini."""
    if settings.AI_DEMO_MODE:
        return f"Demo Summary for **{title}**: {text[:400]}..."
    prompt = f"""Summarize the following statistical training document titled "{title}" for Indian statistical officers.
Provide:
1. A 3-sentence executive summary
2. 4-6 key bullet-point takeaways
3. Main statistical competencies covered

DOCUMENT EXCERPT:
{text[:10000]}"""
    try:
        return _generate_with_fallback(prompt)
    except Exception as e:
        logger.error(f"Document summary error: {e}")
        return f"Unable to generate AI summary right now: {e}"


def generate_recommendations(learner_data: dict) -> list[dict]:
    """Generate personalized course recommendations based on competency gaps."""
    gaps = learner_data.get('gaps', [])
    if not gaps:
        return []

    if settings.AI_DEMO_MODE:
        return [
            {
                'course_title': 'Fundamentals of Survey Methodology',
                'reason': 'Demo recommendation: Address your Survey Methodology gap with this foundational course.',
                'priority': 1,
            }
        ]

    prompt = f"""Generate up to 5 personalized learning recommendations for an Indian government statistical officer.

Competency gaps (highest to lowest):
{chr(10).join(f"- {g['competency']}: {g['gap']}% gap" for g in gaps[:5])}

Designation: {learner_data.get('designation', 'Statistical Officer')}
Department: {learner_data.get('department', 'Government')}

Return ONLY a JSON array:
[
  {{
    "course_title": "Suggested course name",
    "reason": "One sentence explaining why this is recommended",
    "priority": 1
  }}
]"""

    try:
        raw = _generate_with_fallback(prompt)
        raw = re.sub(r'^```(?:json)?\s*', '', raw)
        raw = re.sub(r'\s*```$', '', raw)
        return json.loads(raw)
    except Exception as e:
        logger.error(f"Recommendation error: {e}")
        return []

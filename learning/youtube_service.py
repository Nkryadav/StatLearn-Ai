"""
YouTube Playlist Course service.
Fetches playlist title, channel, thumbnail, and video lessons via YouTube's
public oEmbed and RSS/Atom playlist feeds, and maintains curated YouTube courses
mapped to India's Official Statistical System competencies.
"""
import json
import logging
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

logger = logging.getLogger(__name__)

CURATED_YOUTUBE_COURSES = [
    {
        'title': 'Statistics Fundamentals (StatQuest)',
        'description': 'Clear, visual explanations of histograms, probability distributions, normal distribution, mean/median/mode, variance, standard deviation, and mathematical modeling.',
        'level': 'beginner',
        'playlist_id': 'PLblh5JKOoLUK0FLuzwntyYI10UQFUhsY9',
        'channel_name': 'StatQuest with Josh Starmer',
        'duration_hours': 6.0,
        'competency_codes': ['STAT001', 'ANAL001'],
        'videos': [
            {'id': 'qBigTkBLU6g', 'title': 'StatQuest: Histograms, Clearly Explained'},
            {'id': 'oI3hZJqXJuc', 'title': 'The Main Ideas behind Probability Distributions'},
            {'id': 'rzFX5NWojp0', 'title': 'The Normal Distribution, Clearly Explained'},
            {'id': '-14BImgVENA', 'title': 'The Mean, the Median, and the Mode'},
            {'id': 'wtLQUjfomig', 'title': 'The Exponential Distribution'},
            {'id': 'vikkiwjQqfU', 'title': 'Population and Estimated Parameters, Clearly Explained'},
            {'id': 'SzZ6GpcfoQY', 'title': 'Calculating the Mean, Variance and Standard Deviation'},
            {'id': 'yQhTtdq_y9M', 'title': 'What is a (mathematical) model?'},
        ],
    },
    {
        'title': 'Survey Data Collection & Exploratory Statistics',
        'description': 'Foundational training on investigative statistical questions, classifying discrete and continuous variables, and summarizing categorical survey data.',
        'level': 'beginner',
        'playlist_id': 'PLMKj04Mp417E',
        'channel_name': 'Khan Academy',
        'duration_hours': 4.5,
        'competency_codes': ['SURV001', 'DATA001', 'CENS001'],
        'videos': [
            {'id': 'xQSTwehQdCc', 'title': 'Creating a relative frequency table for one categorical variable'},
            {'id': 'OnnWywg0q3Y', 'title': 'Classifying discrete and continuous variables'},
            {'id': '-xg3fpegwEo', 'title': 'Understanding the components of an investigative question'},
        ],
    },
    {
        'title': 'Probability & Sampling Distributions',
        'description': 'Master probability rules, random variables, sampling distributions, and estimation principles essential for official sample surveys.',
        'level': 'intermediate',
        'playlist_id': 'PLQ1ntsuU9pNo',
        'channel_name': 'Khan Academy',
        'duration_hours': 8.0,
        'competency_codes': ['SAMP001', 'STAT001'],
        'videos': [
            {'id': 'uzkc-qNVoOk', 'title': 'Probability & Random Variables Overview'},
        ],
    },
    {
        'title': 'Statistical Inference & Hypothesis Testing for Means',
        'description': 'Confidence intervals, t-tests, and statistical claims evaluation for quantitative survey and economic data.',
        'level': 'intermediate',
        'playlist_id': 'PLOfwxlPlyVW8',
        'channel_name': 'Khan Academy',
        'duration_hours': 7.0,
        'competency_codes': ['ANAL001', 'OFST001'],
        'videos': [
            {'id': 'kFQbz398kII', 'title': 'Justifying a claim based on a confidence interval for difference between two means'},
            {'id': '7kmfFNHak70', 'title': 'Justifying a claim based on a confidence interval for a population mean'},
        ],
    },
    {
        'title': 'Linear Regression & Modeling (AP Statistics)',
        'description': 'Regression analysis, residual diagnostics, interpolation vs extrapolation, and predictive modeling for official statistics.',
        'level': 'intermediate',
        'playlist_id': 'PLOP-slhuNx3E',
        'channel_name': 'Khan Academy',
        'duration_hours': 6.0,
        'competency_codes': ['ANAL001', 'NACT001'],
        'videos': [
            {'id': 'A1hXtdoZ_-8', 'title': 'Identifying interpolation and extrapolation'},
            {'id': 'vTSAvkRIZso', 'title': 'Using a linear regression model'},
        ],
    },
    {
        'title': 'Data Fundamentals, Collection & Cleaning',
        'description': 'End-to-end data lifecycle: data types, KPIs and metrics, file formats, systematic data collection, and data validation/cleaning.',
        'level': 'beginner',
        'playlist_id': 'PLUaB-1hjhk8FEghrGL0WO0Nc9jzG6J8s-',
        'channel_name': 'Alex The Analyst',
        'duration_hours': 5.0,
        'competency_codes': ['QUAL001', 'DATA001'],
        'videos': [
            {'id': 'PEWMgtu-1e4', 'title': 'What is Data? | Data Fundamentals for Beginners'},
            {'id': 'ItZlTixh6Bs', 'title': 'What are KPIs and Metrics?'},
            {'id': 'hXpt8zj_ajc', 'title': 'What are Data Types?'},
            {'id': 'OcG0B4ny1cE', 'title': 'What are File Types?'},
            {'id': 'cd_jj0IRmaA', 'title': 'What is Data Collection?'},
            {'id': 'WpX2F2BS3Qc', 'title': 'What is Data Cleaning?'},
        ],
    },
    {
        'title': 'Python Pandas for Statistical Data Analysis',
        'description': 'Hands-on Pandas series & DataFrames: loading survey CSVs, indexing, filtering, updating, sorting, grouping, and aggregating statistical datasets.',
        'level': 'intermediate',
        'playlist_id': 'PL-osiE80TeTsWmV9i9c58mdDCSskIFdDS',
        'channel_name': 'Corey Schafer',
        'duration_hours': 12.0,
        'competency_codes': ['PYTH001', 'ANAL001'],
        'videos': [
            {'id': 'ZyhVh-qRZPA', 'title': 'Part 1: Getting Started with Data Analysis - Installation & Loading Data'},
            {'id': 'zmdjNSmRXF4', 'title': 'Part 2: DataFrame and Series Basics - Selecting Rows & Columns'},
            {'id': 'W9XjRYFkkyw', 'title': 'Part 3: Indexes - How to Set, Reset, and Use Indexes'},
            {'id': 'Lw2rlcxScZY', 'title': 'Part 4: Filtering - Using Conditionals to Filter Rows & Columns'},
            {'id': 'DCDe29sIKcE', 'title': 'Part 5: Updating Rows and Columns'},
            {'id': 'HQ6XO9eT-fc', 'title': 'Part 6: Add/Remove Rows and Columns'},
            {'id': 'T11QYVfZoD0', 'title': 'Part 7: Sorting Data'},
            {'id': 'txMdrV1Ut64', 'title': 'Part 8: Grouping and Aggregating'},
        ],
    },
    {
        'title': 'Data Visualization with Python Matplotlib',
        'description': 'Create publication-ready bar charts, pie charts, histograms, scatter plots, and time-series statistical charts in Python.',
        'level': 'beginner',
        'playlist_id': 'PL-osiE80TeTvipOqomVEeZ1HRrcEvtZB_',
        'channel_name': 'Corey Schafer',
        'duration_hours': 8.5,
        'competency_codes': ['VIZZ001', 'PYTH001'],
        'videos': [
            {'id': 'UO98lJQ3QGI', 'title': 'Part 1: Creating and Customizing Our First Plots'},
            {'id': 'nKxLfUrkLE8', 'title': 'Part 2: Bar Charts and Analyzing Data from CSVs'},
            {'id': 'MPiz50TsyF0', 'title': 'Part 3: Pie Charts'},
            {'id': 'xN-Supd4H38', 'title': 'Part 4: Stack Plots'},
            {'id': 'x0Uguu7gqgk', 'title': 'Part 5: Filling Area on Line Plots'},
            {'id': 'XDv6T4a0RNc', 'title': 'Part 6: Histograms'},
            {'id': 'zZZ_RCwp49g', 'title': 'Part 7: Scatter Plots'},
            {'id': '_LWjaAiKaf8', 'title': 'Part 8: Plotting Time Series Data'},
        ],
    },
    {
        'title': 'SQL & Relational Database Management (MySQL)',
        'description': 'Database creation, SELECT queries, WHERE filtering, GROUP BY, HAVING, and LIMIT/aliasing for managing large statistical microdata tables.',
        'level': 'beginner',
        'playlist_id': 'PLUaB-1hjhk8Fq6RBY-3MQ5MCXB5qxb8VA',
        'channel_name': 'Alex The Analyst',
        'duration_hours': 6.0,
        'competency_codes': ['DBMS001'],
        'videos': [
            {'id': 'wgRwITQHszU', 'title': 'Installing MySQL and Creating Databases'},
            {'id': 'HYD8KjPB9F8', 'title': 'Select Statement in MySQL'},
            {'id': 'MARn_mssG4A', 'title': 'Where Clause in MySQL'},
            {'id': 'zgYqUP_PhQo', 'title': 'Group By + Order By in MySQL'},
            {'id': 'dCNjUOc1cBY', 'title': 'Having vs Where in MySQL'},
            {'id': 'ZnAydTqCtFU', 'title': 'Limit + Aliasing in MySQL'},
        ],
    },
]


def extract_playlist_id(url_or_id: str) -> str:
    """Extract a YouTube playlist ID from a URL or return raw ID."""
    val = (url_or_id or '').strip()
    if not val:
        return ''
    if re.fullmatch(r'(PL|UU|OL|RD)[A-Za-z0-9_-]{8,}', val):
        return val
    parsed = urllib.parse.urlparse(val)
    qs = urllib.parse.parse_qs(parsed.query)
    if 'list' in qs and qs['list']:
        return qs['list'][0].strip()
    return ''


def fetch_playlist_metadata(playlist_id: str) -> dict:
    """
    Fetch playlist title, channel, thumbnail, and video entries from YouTube
    public oEmbed and Atom RSS feed.
    """
    playlist_url = f'https://www.youtube.com/playlist?list={playlist_id}'
    title = ''
    channel_name = ''
    thumbnail_url = ''
    videos = []

    try:
        oembed_url = f'https://www.youtube.com/oembed?url={urllib.parse.quote(playlist_url, safe="")}&format=json'
        req = urllib.request.Request(oembed_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=8) as resp:
            meta = json.loads(resp.read().decode('utf-8'))
            title = meta.get('title', '')
            channel_name = meta.get('author_name', '')
            thumbnail_url = meta.get('thumbnail_url', '')
    except Exception as e:
        logger.warning(f"YouTube oEmbed lookup failed for {playlist_id}: {e}")

    try:
        rss_url = f'https://www.youtube.com/feeds/videos.xml?playlist_id={playlist_id}'
        req = urllib.request.Request(rss_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=8) as resp:
            root = ET.fromstring(resp.read())
        ns = {
            'atom': 'http://www.w3.org/2005/Atom',
            'yt': 'http://www.youtube.com/xml/schemas/2015',
        }
        if not title:
            title = root.findtext('atom:title', '', ns)
        if not channel_name:
            channel_name = root.findtext('atom:author/atom:name', '', ns)
        for entry in root.findall('atom:entry', ns):
            vid = entry.findtext('yt:videoId', '', ns)
            vtitle = entry.findtext('atom:title', '', ns)
            if vid and vtitle:
                videos.append({'id': vid, 'title': vtitle})
        if not thumbnail_url and videos:
            thumbnail_url = f"https://i.ytimg.com/vi/{videos[0]['id']}/hqdefault.jpg"
    except Exception as e:
        logger.warning(f"YouTube RSS lookup failed for {playlist_id}: {e}")

    return {
        'playlist_id': playlist_id,
        'playlist_url': playlist_url,
        'title': title,
        'channel_name': channel_name,
        'thumbnail_url': thumbnail_url,
        'videos': videos,
    }


def sync_curated_youtube_courses(fetch_live_rss: bool = False) -> int:
    """Create or update curated YouTube playlist courses and their video lessons."""
    from .models import Course, CourseCompetency, LearningResource
    from competencies.models import Competency

    count = 0
    for item in CURATED_YOUTUBE_COURSES:
        pid = item['playlist_id']
        playlist_url = f'https://www.youtube.com/playlist?list={pid}'
        videos = item['videos']
        if fetch_live_rss:
            meta = fetch_playlist_metadata(pid)
            if meta.get('videos'):
                videos = meta['videos']

        first_vid = videos[0]['id'] if videos else ''
        thumb = f'https://i.ytimg.com/vi/{first_vid}/hqdefault.jpg' if first_vid else ''

        course, created = Course.objects.update_or_create(
            youtube_playlist_id=pid,
            defaults={
                'title': item['title'],
                'description': item['description'],
                'level': item['level'],
                'source': Course.SOURCE_YOUTUBE,
                'external_id': pid,
                'external_url': playlist_url,
                'youtube_playlist_url': playlist_url,
                'channel_name': item['channel_name'],
                'thumbnail_url': thumb,
                'video_count': len(videos),
                'duration_hours': item['duration_hours'],
                'is_active': True,
            },
        )
        # Map competencies
        for code in item.get('competency_codes', []):
            try:
                comp = Competency.objects.get(code=code)
                CourseCompetency.objects.get_or_create(course=course, competency=comp)
            except Competency.DoesNotExist:
                pass

        # Sync video lessons
        for idx, v in enumerate(videos, start=1):
            LearningResource.objects.update_or_create(
                course=course,
                youtube_video_id=v['id'],
                defaults={
                    'title': v['title'],
                    'resource_type': LearningResource.TYPE_VIDEO,
                    'url': f"https://www.youtube.com/watch?v={v['id']}&list={pid}",
                    'order': idx,
                    'is_active': True,
                },
            )
        count += 1
    return count

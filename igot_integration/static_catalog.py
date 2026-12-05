"""
Static catalog modeled after India's iGOT Karmayogi learning platform
for Official Statistical System capacity building.
Clearly marked as static/mock data for demonstration until live iGOT API credentials are configured.
"""

STATIC_IGOT_COURSES = [
    {
        'id': 'do_113849201_STAT01',
        'title': 'Foundations of India Official Statistical System',
        'url': 'https://portal.igotkarmayogi.gov.in/app/toc/do_113849201_STAT01/overview',
        'provider': 'National Statistical Systems Training Academy (NSSTA)',
        'category': 'domain',
        'language': 'English',
        'rating': 4.8,
        'learners_enrolled': 8420,
        'duration': 8.0,
        'level': 'beginner',
        'competency_codes': ['OFST001', 'STAT001'],
        'description': (
            'Comprehensive orientation to India\'s decentralized Official Statistical System, '
            'MoSPI institutional architecture, UN Fundamental Principles of Official Statistics, '
            'and statutory data collection frameworks.'
        ),
        'modules': [
            {'title': 'Module 1: Institutional Framework of MoSPI & NSO', 'duration': '1.5 hrs'},
            {'title': 'Module 2: UN Fundamental Principles of Official Statistics', 'duration': '2.0 hrs'},
            {'title': 'Module 3: Collection of Statistics Act & Legal Mandate', 'duration': '2.0 hrs'},
            {'title': 'Module 4: Key Macro Indicators (CPI, IIP, PLFS, ASI)', 'duration': '2.5 hrs'},
        ],
    },
    {
        'id': 'do_113849202_SURV01',
        'title': 'Large-Scale Sample Survey Design & Field Execution',
        'url': 'https://portal.igotkarmayogi.gov.in/app/toc/do_113849202_SURV01/overview',
        'provider': 'National Sample Survey Office (NSSO)',
        'category': 'domain',
        'language': 'English',
        'rating': 4.7,
        'learners_enrolled': 5690,
        'duration': 14.0,
        'level': 'intermediate',
        'competency_codes': ['SURV001', 'SAMP001', 'CENS001'],
        'description': (
            'End-to-end training on NSSO multi-stage stratified survey methodology, '
            'FOD fieldwork protocols, CAPI questionnaire design, and multiplier computation.'
        ),
        'modules': [
            {'title': 'Module 1: Frame Construction & Urban/Rural Stratification', 'duration': '3.0 hrs'},
            {'title': 'Module 2: Multi-stage Sampling & PPSWR Selection', 'duration': '4.0 hrs'},
            {'title': 'Module 3: CAPI Questionnaire Workflow & Field Supervision', 'duration': '3.5 hrs'},
            {'title': 'Module 4: Survey Weights, Multipliers & Estimation', 'duration': '3.5 hrs'},
        ],
    },
    {
        'id': 'do_113849203_SAMP01',
        'title': 'Applied Sampling Techniques & Variance Estimation',
        'url': 'https://portal.igotkarmayogi.gov.in/app/toc/do_113849203_SAMP01/overview',
        'provider': 'Indian Statistical Institute / NSSTA',
        'category': 'domain',
        'language': 'English',
        'rating': 4.6,
        'learners_enrolled': 3940,
        'duration': 12.0,
        'level': 'advanced',
        'competency_codes': ['SAMP001', 'STAT001'],
        'description': (
            'Probability sampling theory, Neyman allocation, systematic & cluster designs, '
            'design effect (DEFF), and jackknife/bootstrap variance estimation for complex surveys.'
        ),
        'modules': [
            {'title': 'Module 1: Simple Random & Stratified Allocation Strategies', 'duration': '3.0 hrs'},
            {'title': 'Module 2: Probability Proportional to Size (PPS) Designs', 'duration': '3.0 hrs'},
            {'title': 'Module 3: Cluster Sampling & Design Effect Analysis', 'duration': '3.0 hrs'},
            {'title': 'Module 4: Replication Variance Estimation Methods', 'duration': '3.0 hrs'},
        ],
    },
    {
        'id': 'do_113849204_DATA01',
        'title': 'CAPI Digital Data Collection & Field Quality Protocols',
        'url': 'https://portal.igotkarmayogi.gov.in/app/toc/do_113849204_DATA01/overview',
        'provider': 'MoSPI Capacity Building Cell',
        'category': 'functional',
        'language': 'English / Hindi',
        'rating': 4.5,
        'learners_enrolled': 9150,
        'duration': 6.5,
        'level': 'beginner',
        'competency_codes': ['DATA001', 'CENS001'],
        'description': (
            'Practical guide for enumerators and supervisors on tablet-based CAPI data capture, '
            'paradata monitoring, non-response follow-up, and respondent confidentiality.'
        ),
        'modules': [
            {'title': 'Module 1: CAPI Architecture & Offline Sync Workflows', 'duration': '1.5 hrs'},
            {'title': 'Module 2: Real-Time Validation & Skip Logic Checks', 'duration': '2.0 hrs'},
            {'title': 'Module 3: Interviewer Etiquette & Reducing Non-Response', 'duration': '1.5 hrs'},
            {'title': 'Module 4: Supervisor Spot-Checks & Paradata Audits', 'duration': '1.5 hrs'},
        ],
    },
    {
        'id': 'do_113849205_QUAL01',
        'title': 'Data Validation, Editing & Statistical Quality Assurance (DQAF)',
        'url': 'https://portal.igotkarmayogi.gov.in/app/toc/do_113849205_QUAL01/overview',
        'provider': 'Quality Assurance Unit, MoSPI',
        'category': 'functional',
        'language': 'English',
        'rating': 4.7,
        'learners_enrolled': 4310,
        'duration': 10.0,
        'level': 'intermediate',
        'competency_codes': ['QUAL001', 'DATA001'],
        'description': (
            'Covers IMF Data Quality Assessment Framework (DQAF), deterministic & stochastic edit rules, '
            'outlier treatment, missing-data imputation, and metadata documentation (SDMX/DDI).'
        ),
        'modules': [
            {'title': 'Module 1: Dimensions of Statistical Data Quality (DQAF)', 'duration': '2.0 hrs'},
            {'title': 'Module 2: Designing Consistency & Range Edit Checks', 'duration': '3.0 hrs'},
            {'title': 'Module 3: Outlier Detection & Hot-Deck Imputation', 'duration': '2.5 hrs'},
            {'title': 'Module 4: DDI / SDMX Metadata & Quality Declarations', 'duration': '2.5 hrs'},
        ],
    },
    {
        'id': 'do_113849206_NACT01',
        'title': 'National Accounts Statistics: SNA 2008 & GDP Compilation',
        'url': 'https://portal.igotkarmayogi.gov.in/app/toc/do_113849206_NACT01/overview',
        'provider': 'Central Statistics Office (CSO)',
        'category': 'domain',
        'language': 'English',
        'rating': 4.9,
        'learners_enrolled': 3120,
        'duration': 18.0,
        'level': 'advanced',
        'competency_codes': ['NACT001', 'OFST001'],
        'description': (
            'In-depth methodology for India\'s GVA & GDP estimation across production, income, and '
            'expenditure approaches, base year revision, deflators, and Supply-Use Tables.'
        ),
        'modules': [
            {'title': 'Module 1: SNA 2008 Sequence of Accounts & Institutional Sectors', 'duration': '4.5 hrs'},
            {'title': 'Module 2: GVA Estimation by Industry & MCA-21 Data Integration', 'duration': '5.0 hrs'},
            {'title': 'Module 3: Constant Price Estimates, Double Deflation & Chain-Linking', 'duration': '4.5 hrs'},
            {'title': 'Module 4: Quarterly GDP & Advance Estimates Methodology', 'duration': '4.0 hrs'},
        ],
    },
    {
        'id': 'do_113849207_ANAL01',
        'title': 'Applied Statistical Inference & Econometric Modeling',
        'url': 'https://portal.igotkarmayogi.gov.in/app/toc/do_113849207_ANAL01/overview',
        'provider': 'NSSTA / Gokhale Institute',
        'category': 'domain',
        'language': 'English',
        'rating': 4.6,
        'learners_enrolled': 4850,
        'duration': 15.0,
        'level': 'intermediate',
        'competency_codes': ['ANAL001', 'STAT001'],
        'description': (
            'Hypothesis testing, ANOVA, multiple linear & logistic regression, time-series '
            'seasonal adjustment (X-13ARIMA-SEATS), and policy impact analysis.'
        ),
        'modules': [
            {'title': 'Module 1: Parametric & Non-Parametric Hypothesis Testing', 'duration': '3.5 hrs'},
            {'title': 'Module 2: Multiple Regression & Diagnostic Testing', 'duration': '4.0 hrs'},
            {'title': 'Module 3: Time Series Analysis & Seasonal Adjustment', 'duration': '4.0 hrs'},
            {'title': 'Module 4: Case Study: Analyzing PLFS & CPI Time Series', 'duration': '3.5 hrs'},
        ],
    },
    {
        'id': 'do_113849208_VIZZ01',
        'title': 'Data Visualization & Policy Storytelling for Officers',
        'url': 'https://portal.igotkarmayogi.gov.in/app/toc/do_113849208_VIZZ01/overview',
        'provider': 'NITI Aayog DMEO & Karmayogi Bharat',
        'category': 'digital',
        'language': 'English',
        'rating': 4.7,
        'learners_enrolled': 7640,
        'duration': 7.5,
        'level': 'beginner',
        'competency_codes': ['VIZZ01', 'VIZZ001'],
        'description': (
            'Design clear statistical dashboards, thematic maps, and executive briefs for decision makers '
            'while avoiding visual distortion and misleading chart scales.'
        ),
        'modules': [
            {'title': 'Module 1: Choosing the Right Chart for Official Indicators', 'duration': '2.0 hrs'},
            {'title': 'Module 2: Color Accessibility & Typography in Govt Reports', 'duration': '1.5 hrs'},
            {'title': 'Module 3: District-Level Choropleth Maps & Small Area Visuals', 'duration': '2.0 hrs'},
            {'title': 'Module 4: Building Interactive Executive Dashboards', 'duration': '2.0 hrs'},
        ],
    },
    {
        'id': 'do_113849209_PYTH01',
        'title': 'Python Programming for Official Data Analytics',
        'url': 'https://portal.igotkarmayogi.gov.in/app/toc/do_113849209_PYTH01/overview',
        'provider': 'National Informatics Centre (NIC) Academy',
        'category': 'digital',
        'language': 'English',
        'rating': 4.8,
        'learners_enrolled': 10230,
        'duration': 16.0,
        'level': 'beginner',
        'competency_codes': ['PYTH001', 'ANAL001'],
        'description': (
            'Hands-on Python for government analysts: Pandas DataFrames, survey weight aggregation, '
            'automated data cleaning pipelines, and reproducible Jupyter reporting.'
        ),
        'modules': [
            {'title': 'Module 1: Python Fundamentals & Data Structures', 'duration': '3.5 hrs'},
            {'title': 'Module 2: Data Wrangling with Pandas & NumPy', 'duration': '4.5 hrs'},
            {'title': 'Module 3: Weighted Survey Estimations in Python', 'duration': '4.0 hrs'},
            {'title': 'Module 4: Automated Charts & Report Generation', 'duration': '4.0 hrs'},
        ],
    },
    {
        'id': 'do_113849210_DBMS01',
        'title': 'Relational Databases, SQL & Microdata Warehousing',
        'url': 'https://portal.igotkarmayogi.gov.in/app/toc/do_113849210_DBMS01/overview',
        'provider': 'Computer Centre, MoSPI',
        'category': 'digital',
        'language': 'English',
        'rating': 4.5,
        'learners_enrolled': 5110,
        'duration': 12.0,
        'level': 'intermediate',
        'competency_codes': ['DBMS001', 'QUAL001'],
        'description': (
            'PostgreSQL & SQL querying for multi-million-row unit-level microdata, schema normalization, '
            'indexing for fast tabulations, and role-based data security.'
        ),
        'modules': [
            {'title': 'Module 1: Relational Schema Design for Statistical Microdata', 'duration': '3.0 hrs'},
            {'title': 'Module 2: Advanced SQL Joins, Window Functions & Aggregations', 'duration': '3.5 hrs'},
            {'title': 'Module 3: Indexing & Query Optimization on Large Surveys', 'duration': '3.0 hrs'},
            {'title': 'Module 4: Data Anonymization & Access Control Policies', 'duration': '2.5 hrs'},
        ],
    },
    {
        'id': 'do_113849211_CENS01',
        'title': 'Digital Census Operations & GIS Housenumbering',
        'url': 'https://portal.igotkarmayogi.gov.in/app/toc/do_113849211_CENS01/overview',
        'provider': 'Office of the Registrar General & Census Commissioner',
        'category': 'domain',
        'language': 'English / Hindi',
        'rating': 4.7,
        'learners_enrolled': 6380,
        'duration': 11.0,
        'level': 'intermediate',
        'competency_codes': ['CENS001', 'DATA001'],
        'description': (
            'End-to-end administration of digital census phases: Houselisting & Housing Census, '
            'Population Enumeration, GIS EA demarcation, and self-enumeration portal workflows.'
        ),
        'modules': [
            {'title': 'Module 1: Census Governance & Statutory Provisions', 'duration': '2.0 hrs'},
            {'title': 'Module 2: GIS Enumeration Block Delineation & Mapping', 'duration': '3.0 hrs'},
            {'title': 'Module 3: Houselisting & Population Enumeration Apps', 'duration': '3.0 hrs'},
            {'title': 'Module 4: Post-Enumeration Survey & Coverage Evaluation', 'duration': '3.0 hrs'},
        ],
    },
    {
        'id': 'do_113849212_OFST02',
        'title': 'Price Indices (CPI & WPI) & Index Number Construction',
        'url': 'https://portal.igotkarmayogi.gov.in/app/toc/do_113849212_OFST02/overview',
        'provider': 'Price Statistics Division, MoSPI',
        'category': 'domain',
        'language': 'English',
        'rating': 4.6,
        'learners_enrolled': 2980,
        'duration': 9.0,
        'level': 'intermediate',
        'competency_codes': ['OFST001', 'STAT001'],
        'description': (
            'Laspeyres, Paasche & Fisher index theory, basket weighting from HCES, '
            'price quotation validation, quality adjustment, and CPI Rural/Urban compilation.'
        ),
        'modules': [
            {'title': 'Module 1: Index Number Theory & Axiomatic Tests', 'duration': '2.0 hrs'},
            {'title': 'Module 2: Weighting Diagrams from Household Consumption Surveys', 'duration': '2.5 hrs'},
            {'title': 'Module 3: Market Selection, Price Collection & Substitution', 'duration': '2.5 hrs'},
            {'title': 'Module 4: Elementary Aggregates & State/All-India Compilation', 'duration': '2.0 hrs'},
        ],
    },
]

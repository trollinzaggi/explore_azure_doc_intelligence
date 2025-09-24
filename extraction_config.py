"""
Resume Extraction Configuration File
Customize these settings for your use case
"""

# Quality thresholds (adjust based on your requirements)
QUALITY_THRESHOLDS = {
    "min_completeness_score": 0.7,  # Minimum required completeness
    "min_field_accuracy": 0.8,      # Minimum accuracy for critical fields
    "min_description_quality": 0.5,  # Minimum quality for job descriptions
    "max_acceptable_issues": 5,     # Maximum issues before failing QA
    "min_skills_count": 3,           # Minimum skills to extract
    "min_experience_entries": 1      # Minimum experience entries expected
}

# Field importance weights (for calculating overall quality score)
FIELD_WEIGHTS = {
    "first_name": 1.0,
    "last_name": 1.0,
    "email": 1.0,
    "phone": 0.8,
    "experience": 1.0,
    "education": 0.9,
    "skills": 0.8,
    "summary": 0.6,
    "projects": 0.5,
    "certifications": 0.4
}

# Section header patterns (customize for your resume formats)
SECTION_PATTERNS = {
    "experience": [
        r'^(EXPERIENCE|WORK EXPERIENCE|PROFESSIONAL EXPERIENCE|EMPLOYMENT|CAREER HISTORY)',
        r'^(RELEVANT EXPERIENCE|WORK HISTORY|PROFESSIONAL BACKGROUND)'
    ],
    "education": [
        r'^(EDUCATION|ACADEMIC|QUALIFICATIONS|ACADEMIC BACKGROUND)',
        r'^(EDUCATIONAL BACKGROUND|ACADEMIC QUALIFICATIONS)'
    ],
    "skills": [
        r'^(SKILLS|TECHNICAL SKILLS|CORE COMPETENCIES|EXPERTISE)',
        r'^(TECHNICAL EXPERTISE|KEY SKILLS|COMPETENCIES|TECHNOLOGIES)'
    ],
    "projects": [
        r'^(PROJECTS|PERSONAL PROJECTS|KEY PROJECTS|PROJECT EXPERIENCE)',
        r'^(NOTABLE PROJECTS|PROJECT WORK|SELECTED PROJECTS)'
    ],
    "certifications": [
        r'^(CERTIFICATIONS|CERTIFICATES|LICENSES|CREDENTIALS)',
        r'^(PROFESSIONAL CERTIFICATIONS|TRAINING)'
    ],
    "summary": [
        r'^(SUMMARY|OBJECTIVE|PROFILE|PROFESSIONAL SUMMARY)',
        r'^(EXECUTIVE SUMMARY|CAREER OBJECTIVE|ABOUT ME|OVERVIEW)'
    ]
}

# Common date formats to recognize
DATE_FORMATS = [
    "%Y-%m",           # 2023-06
    "%m/%Y",           # 06/2023
    "%B %Y",           # June 2023
    "%b %Y",           # Jun 2023
    "%Y",              # 2023
    "%m/%d/%Y",        # 06/15/2023
    "%d/%m/%Y",        # 15/06/2023
]

# Technology keywords for skill extraction
TECH_KEYWORDS = {
    "programming_languages": [
        "Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "Ruby", "Go",
        "Rust", "Swift", "Kotlin", "PHP", "R", "MATLAB", "Scala", "Perl"
    ],
    "frameworks": [
        "React", "Angular", "Vue", "Django", "Flask", "Spring", "Express",
        "FastAPI", "Rails", "Laravel", "ASP.NET", "Next.js", "Nuxt.js"
    ],
    "databases": [
        "MySQL", "PostgreSQL", "MongoDB", "Redis", "Cassandra", "Oracle",
        "SQL Server", "DynamoDB", "Elasticsearch", "Neo4j", "SQLite"
    ],
    "cloud": [
        "AWS", "Azure", "GCP", "Docker", "Kubernetes", "Terraform",
        "CloudFormation", "Jenkins", "CI/CD", "DevOps"
    ],
    "data_science": [
        "Machine Learning", "Deep Learning", "TensorFlow", "PyTorch",
        "Scikit-learn", "Pandas", "NumPy", "Spark", "Hadoop", "Tableau"
    ]
}

# GPT model settings
GPT_SETTINGS = {
    "model": "gpt-4o",                # GPT-4o for better performance and cost efficiency
    "temperature": 0.1,               # Low for consistency
    "max_tokens": 4000,               # Adjust based on resume length
    "retry_attempts": 3,              # Number of retries on failure
    "retry_delay": 2                  # Seconds between retries
}

# Azure Document Intelligence settings
AZURE_SETTINGS = {
    "model": "prebuilt-layout",      # Best for structured text extraction
    "features": [                     # Additional features to enable
        "keyValuePairs",
        "languages",
        "barcodes"
    ],
    "reading_order": "natural",       # How to order extracted text
    "pages": None                     # None for all pages, or specify range
}

# Output settings
OUTPUT_SETTINGS = {
    "save_raw_extraction": True,      # Save Azure's raw extraction
    "save_gpt_response": True,        # Save GPT's raw response
    "save_quality_report": True,      # Save quality test results
    "output_format": "json",          # json or yaml
    "pretty_print": True              # Format JSON nicely
}

# Validation rules (customize for your requirements)
VALIDATION_RULES = {
    "email": {
        "required": True,
        "pattern": r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    },
    "phone": {
        "required": False,
        "pattern": r'^[\+]?[(]?[0-9]{3}[)]?[-\s\.]?[0-9]{3}[-\s\.]?[0-9]{4,6}$'
    },
    "linkedin": {
        "required": False,
        "pattern": r'^https?://(?:www\.)?linkedin\.com/in/[\w-]+/?$'
    },
    "github": {
        "required": False,
        "pattern": r'^https?://(?:www\.)?github\.com/[\w-]+/?$'
    }
}

# Error messages for better debugging
ERROR_MESSAGES = {
    "missing_required": "Required field '{field}' is missing",
    "invalid_format": "Field '{field}' has invalid format: {value}",
    "date_inconsistency": "Start date after end date in {section}",
    "duplicate_entry": "Duplicate entry found in {section}",
    "extraction_failed": "Failed to extract {section} section",
    "validation_failed": "Schema validation failed: {error}"
}

# Batch processing settings
BATCH_SETTINGS = {
    "parallel_processing": False,     # Process multiple files in parallel
    "max_workers": 4,                 # Number of parallel workers
    "batch_size": 10,                 # Files to process per batch
    "continue_on_error": True,        # Continue if one file fails
    "save_checkpoints": True          # Save progress periodically
}

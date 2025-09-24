"""
Configuration settings for the resume extraction service
"""

import os
from typing import Dict, List, Any

# Environment
ENV = os.getenv("ENV", "development")
DEBUG = os.getenv("DEBUG", "false").lower() == "true"

# Azure Document Intelligence Settings
AZURE_SETTINGS = {
    "endpoint": os.getenv("AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT"),
    "api_key": os.getenv("AZURE_DOCUMENT_INTELLIGENCE_API_KEY"),
    "model": "prebuilt-layout",  # Model to use for extraction
    "features": ["keyValuePairs"],  # Additional features to enable
    "reading_order": "natural",
    "timeout": 60  # Timeout in seconds
}

# OpenAI Settings
OPENAI_SETTINGS = {
    "api_key": os.getenv("OPENAI_API_KEY"),
    "model": "gpt-4o",  # GPT-4o for optimal performance
    "temperature": 0.1,  # Low temperature for consistency
    "max_tokens": 4000,
    "retry_attempts": 3,
    "retry_delay": 2,  # Seconds between retries
    "request_timeout": 30
}

# Quality Validation Settings
QUALITY_SETTINGS = {
    "min_completeness_score": 0.7,
    "min_consistency_score": 0.8,
    "min_accuracy_score": 0.7,
    "max_acceptable_issues": 10,
    "required_fields": ["personal_info", "experiences", "education"],
    "min_experience_entries": 1,
    "min_education_entries": 1,
    "min_skills": 3
}

# Processing Settings
PROCESSING_SETTINGS = {
    "max_pages": 10,  # Maximum pages to process
    "max_file_size": 10 * 1024 * 1024,  # 10MB
    "supported_formats": [".pdf"],
    "batch_size": 10,
    "parallel_processing": False,  # Set to True for parallel batch processing
    "max_workers": 4
}

# Logging Settings
LOGGING_SETTINGS = {
    "level": os.getenv("LOG_LEVEL", "INFO"),
    "format": "json",  # json or text
    "file": "extraction.log",
    "console": True,
    "max_bytes": 10 * 1024 * 1024,  # 10MB
    "backup_count": 5
}

# Section Detection Patterns
SECTION_PATTERNS = {
    "experience": [
        r'^(EXPERIENCE|WORK EXPERIENCE|PROFESSIONAL EXPERIENCE)',
        r'^(EMPLOYMENT|CAREER HISTORY|WORK HISTORY)',
        r'^(RELEVANT EXPERIENCE|PROFESSIONAL BACKGROUND)'
    ],
    "education": [
        r'^(EDUCATION|ACADEMIC|QUALIFICATIONS)',
        r'^(ACADEMIC BACKGROUND|EDUCATIONAL BACKGROUND)',
        r'^(STUDIES|TRAINING)'
    ],
    "skills": [
        r'^(SKILLS|TECHNICAL SKILLS|COMPETENCIES)',
        r'^(EXPERTISE|CORE COMPETENCIES|KEY SKILLS)',
        r'^(TECHNOLOGIES|TECHNICAL EXPERTISE)'
    ],
    "projects": [
        r'^(PROJECTS|PERSONAL PROJECTS|KEY PROJECTS)',
        r'^(PROJECT EXPERIENCE|SELECTED PROJECTS)',
        r'^(PORTFOLIO|WORK SAMPLES)'
    ],
    "certifications": [
        r'^(CERTIFICATIONS|CERTIFICATES|LICENSES)',
        r'^(PROFESSIONAL CERTIFICATIONS|CREDENTIALS)',
        r'^(QUALIFICATIONS|ACCREDITATIONS)'
    ],
    "summary": [
        r'^(SUMMARY|OBJECTIVE|PROFILE)',
        r'^(PROFESSIONAL SUMMARY|EXECUTIVE SUMMARY)',
        r'^(ABOUT|ABOUT ME|OVERVIEW)'
    ]
}

# Date Format Patterns
DATE_FORMATS = [
    "%Y-%m",        # 2023-06
    "%Y/%m",        # 2023/06
    "%m/%Y",        # 06/2023
    "%B %Y",        # June 2023
    "%b %Y",        # Jun 2023
    "%Y",           # 2023
    "%m/%d/%Y",     # 06/15/2023
    "%d/%m/%Y",     # 15/06/2023
    "%B, %Y",       # June, 2023
    "%b. %Y"        # Jun. 2023
]

# Technology Keywords for Skill Extraction
TECH_KEYWORDS = {
    "programming_languages": [
        "Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "Ruby", "Go",
        "Rust", "Swift", "Kotlin", "PHP", "R", "MATLAB", "Scala", "Perl", "Haskell",
        "Julia", "Dart", "Lua", "Objective-C", "Shell", "Bash", "PowerShell"
    ],
    "frameworks": [
        "React", "Angular", "Vue", "Django", "Flask", "Spring", "Express",
        "FastAPI", "Rails", "Laravel", "ASP.NET", "Next.js", "Nuxt.js",
        "Gatsby", "Svelte", "jQuery", "Bootstrap", "Tailwind", "Material-UI"
    ],
    "databases": [
        "MySQL", "PostgreSQL", "MongoDB", "Redis", "Cassandra", "Oracle",
        "SQL Server", "DynamoDB", "Elasticsearch", "Neo4j", "SQLite",
        "MariaDB", "CouchDB", "Firebase", "Supabase"
    ],
    "cloud_platforms": [
        "AWS", "Azure", "GCP", "Google Cloud", "Heroku", "DigitalOcean",
        "Linode", "Vercel", "Netlify", "Cloudflare"
    ],
    "devops": [
        "Docker", "Kubernetes", "Jenkins", "GitLab CI", "GitHub Actions",
        "CircleCI", "Travis CI", "Terraform", "Ansible", "Puppet",
        "Chef", "Vagrant", "CI/CD"
    ],
    "data_science": [
        "Machine Learning", "Deep Learning", "TensorFlow", "PyTorch",
        "Scikit-learn", "Pandas", "NumPy", "Spark", "Hadoop", "Tableau",
        "Power BI", "Jupyter", "SAS", "SPSS"
    ],
    "mobile": [
        "React Native", "Flutter", "Xamarin", "Ionic", "Swift", "SwiftUI",
        "Kotlin", "Android", "iOS", "Cordova"
    ],
    "tools": [
        "Git", "GitHub", "GitLab", "Bitbucket", "Jira", "Confluence",
        "Slack", "VS Code", "IntelliJ", "Eclipse", "Postman", "Swagger",
        "Figma", "Sketch", "Adobe XD"
    ]
}

# Output Settings
OUTPUT_SETTINGS = {
    "save_raw_extraction": True,  # Save Azure extraction results
    "save_llm_response": True,    # Save raw LLM response
    "save_quality_report": True,  # Save quality validation report
    "output_format": "json",      # json or yaml
    "pretty_print": True,         # Format JSON/YAML nicely
    "output_dir": "output"        # Directory for output files
}

# Error Messages
ERROR_MESSAGES = {
    "missing_credentials": "API credentials not configured",
    "invalid_file": "Invalid or unsupported file format",
    "extraction_failed": "Failed to extract text from document",
    "llm_failed": "Failed to process with language model",
    "validation_failed": "Data validation failed",
    "file_too_large": "File size exceeds maximum limit",
    "rate_limit": "API rate limit exceeded, please try again later",
    "network_error": "Network error occurred, please check connection"
}

def get_config() -> Dict[str, Any]:
    """Get complete configuration dictionary"""
    return {
        "env": ENV,
        "debug": DEBUG,
        "azure": AZURE_SETTINGS,
        "openai": OPENAI_SETTINGS,
        "quality": QUALITY_SETTINGS,
        "processing": PROCESSING_SETTINGS,
        "logging": LOGGING_SETTINGS,
        "section_patterns": SECTION_PATTERNS,
        "date_formats": DATE_FORMATS,
        "tech_keywords": TECH_KEYWORDS,
        "output": OUTPUT_SETTINGS,
        "errors": ERROR_MESSAGES
    }
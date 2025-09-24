"""
Pydantic models for resume data structure.
CUSTOMIZE THESE MODELS TO MATCH YOUR REQUIREMENTS.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, validator, EmailStr
import re


class PersonalInfo(BaseModel):
    """Personal information of the candidate"""
    
    full_name: str = Field(..., description="Full name of the candidate")
    first_name: Optional[str] = Field(None, description="First name")
    last_name: Optional[str] = Field(None, description="Last name")
    email: Optional[EmailStr] = Field(None, description="Email address")
    phone: Optional[str] = Field(None, description="Phone number")
    linkedin_url: Optional[str] = Field(None, description="LinkedIn profile URL")
    github_url: Optional[str] = Field(None, description="GitHub profile URL")
    portfolio_url: Optional[str] = Field(None, description="Portfolio website URL")
    location: Optional[str] = Field(None, description="City, State/Country")
    current_title: Optional[str] = Field(None, description="Current job title or desired position")
    
    @validator('phone')
    def validate_phone(cls, v):
        if v and not re.match(r'^[\+\d\s\-\(\)]+$', v):
            raise ValueError('Invalid phone format')
        return v
    
    @validator('linkedin_url', 'github_url', 'portfolio_url')
    def validate_url(cls, v):
        if v and not v.startswith(('http://', 'https://')):
            v = f'https://{v}'
        return v


class Experience(BaseModel):
    """Work experience entry"""
    
    company_name: str = Field(..., description="Name of the company")
    job_title: str = Field(..., description="Job title/position")
    location: Optional[str] = Field(None, description="Job location")
    start_date: Optional[str] = Field(None, description="Start date (YYYY-MM format)")
    end_date: Optional[str] = Field(None, description="End date (YYYY-MM format) or 'Present'")
    duration: Optional[str] = Field(None, description="Duration in the role")
    description: Optional[str] = Field(None, description="Job description paragraph")
    responsibilities: List[str] = Field(default_factory=list, description="List of responsibilities/achievements")
    technologies_used: List[str] = Field(default_factory=list, description="Technologies/tools used")
    is_current: bool = Field(False, description="Whether this is the current position")
    
    @validator('start_date', 'end_date')
    def validate_date_format(cls, v, field):
        if v and v != 'Present' and v != 'Current':
            # Allow formats: YYYY, YYYY-MM, YYYY/MM, or Month YYYY
            patterns = [
                r'^\d{4}$',  # YYYY
                r'^\d{4}[-/]\d{1,2}$',  # YYYY-MM or YYYY/MM
                r'^(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{4}$'  # Month YYYY
            ]
            if not any(re.match(pattern, v, re.IGNORECASE) for pattern in patterns):
                raise ValueError(f'Invalid date format: {v}')
        return v
    
    @validator('is_current', always=True)
    def set_is_current(cls, v, values):
        end_date = values.get('end_date', '')
        return end_date in ['Present', 'Current', '']


class Education(BaseModel):
    """Education entry"""
    
    institution_name: str = Field(..., description="Name of the institution")
    degree: Optional[str] = Field(None, description="Degree obtained or pursuing")
    field_of_study: Optional[str] = Field(None, description="Major/Field of study")
    location: Optional[str] = Field(None, description="Institution location")
    start_date: Optional[str] = Field(None, description="Start date")
    end_date: Optional[str] = Field(None, description="End date or expected graduation")
    gpa: Optional[float] = Field(None, description="GPA if mentioned")
    honors: List[str] = Field(default_factory=list, description="Honors, awards, achievements")
    relevant_coursework: List[str] = Field(default_factory=list, description="Relevant courses")
    
    @validator('gpa')
    def validate_gpa(cls, v):
        if v is not None and (v < 0 or v > 5.0):
            raise ValueError('GPA must be between 0 and 5.0')
        return v


class Skill(BaseModel):
    """Skill category"""
    
    category: str = Field(..., description="Skill category (e.g., Programming Languages, Frameworks)")
    skills: List[str] = Field(default_factory=list, description="List of skills in this category")
    proficiency_level: Optional[str] = Field(None, description="Proficiency level if mentioned")


class Project(BaseModel):
    """Project entry"""
    
    name: str = Field(..., description="Project name")
    description: Optional[str] = Field(None, description="Project description")
    role: Optional[str] = Field(None, description="Role in the project")
    technologies: List[str] = Field(default_factory=list, description="Technologies used")
    url: Optional[str] = Field(None, description="Project URL or repository")
    date: Optional[str] = Field(None, description="Project date or duration")
    highlights: List[str] = Field(default_factory=list, description="Key achievements or highlights")


class Certification(BaseModel):
    """Certification entry"""
    
    name: str = Field(..., description="Certification name")
    issuer: Optional[str] = Field(None, description="Issuing organization")
    date_obtained: Optional[str] = Field(None, description="Date obtained")
    expiry_date: Optional[str] = Field(None, description="Expiry date if applicable")
    credential_id: Optional[str] = Field(None, description="Credential ID or number")
    url: Optional[str] = Field(None, description="Verification URL")


class Language(BaseModel):
    """Language proficiency"""
    
    language: str = Field(..., description="Language name")
    proficiency: Optional[str] = Field(None, description="Proficiency level (e.g., Native, Fluent, Professional)")


class Publication(BaseModel):
    """Publication entry"""
    
    title: str = Field(..., description="Publication title")
    authors: List[str] = Field(default_factory=list, description="List of authors")
    publication_venue: Optional[str] = Field(None, description="Journal, conference, or venue")
    date: Optional[str] = Field(None, description="Publication date")
    url: Optional[str] = Field(None, description="Publication URL or DOI")


class Reference(BaseModel):
    """Professional reference"""
    
    name: str = Field(..., description="Reference name")
    title: Optional[str] = Field(None, description="Reference's job title")
    company: Optional[str] = Field(None, description="Reference's company")
    relationship: Optional[str] = Field(None, description="Relationship to candidate")
    email: Optional[EmailStr] = Field(None, description="Reference email")
    phone: Optional[str] = Field(None, description="Reference phone")


class ResumeData(BaseModel):
    """Complete resume data structure"""
    
    # Core sections
    personal_info: PersonalInfo
    professional_summary: Optional[str] = Field(None, description="Professional summary or objective")
    experiences: List[Experience] = Field(default_factory=list, description="Work experience entries")
    education: List[Education] = Field(default_factory=list, description="Education entries")
    skills: List[Skill] = Field(default_factory=list, description="Skills by category")
    
    # Additional sections
    projects: List[Project] = Field(default_factory=list, description="Personal or professional projects")
    certifications: List[Certification] = Field(default_factory=list, description="Certifications")
    languages: List[Language] = Field(default_factory=list, description="Language proficiencies")
    publications: List[Publication] = Field(default_factory=list, description="Publications")
    references: List[Reference] = Field(default_factory=list, description="Professional references")
    
    # Other information
    interests: List[str] = Field(default_factory=list, description="Hobbies or interests")
    volunteer_work: List[Dict[str, Any]] = Field(default_factory=list, description="Volunteer experiences")
    awards: List[str] = Field(default_factory=list, description="Awards and honors")
    additional_sections: Dict[str, Any] = Field(default_factory=dict, description="Any additional custom sections")
    
    # Metadata
    extraction_confidence: Optional[float] = Field(None, description="Extraction confidence score (0-1)")
    extraction_timestamp: Optional[datetime] = Field(None, description="When the extraction was performed")
    source_file: Optional[str] = Field(None, description="Source file name")
    total_pages: Optional[int] = Field(None, description="Total pages in the resume")
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }
        schema_extra = {
            "example": {
                "personal_info": {
                    "full_name": "John Doe",
                    "email": "john.doe@example.com",
                    "phone": "+1-234-567-8900",
                    "location": "San Francisco, CA"
                },
                "professional_summary": "Experienced software engineer with 5+ years...",
                "experiences": [
                    {
                        "company_name": "Tech Corp",
                        "job_title": "Senior Software Engineer",
                        "start_date": "2020-01",
                        "end_date": "Present",
                        "responsibilities": [
                            "Led development of microservices architecture",
                            "Mentored junior developers"
                        ]
                    }
                ],
                "education": [
                    {
                        "institution_name": "University of Technology",
                        "degree": "Bachelor of Science",
                        "field_of_study": "Computer Science",
                        "end_date": "2018"
                    }
                ]
            }
        }


class ExtractionResult(BaseModel):
    """Result of resume extraction"""
    
    success: bool = Field(..., description="Whether extraction was successful")
    data: Optional[ResumeData] = Field(None, description="Extracted resume data")
    quality_score: float = Field(0.0, description="Quality score of extraction (0-1)")
    issues: List[str] = Field(default_factory=list, description="List of issues found during extraction")
    error: Optional[str] = Field(None, description="Error message if extraction failed")
    processing_time: Optional[float] = Field(None, description="Processing time in seconds")
    tokens_used: Optional[int] = Field(None, description="Number of tokens used in LLM call")
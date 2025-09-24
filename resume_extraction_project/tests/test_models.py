"""
Tests for Pydantic models
"""

import pytest
from datetime import datetime
from pydantic import ValidationError

from src.models import (
    PersonalInfo,
    Experience,
    Education,
    Skill,
    Project,
    Certification,
    ResumeData,
    ExtractionResult
)


class TestPersonalInfo:
    """Test PersonalInfo model"""
    
    def test_valid_personal_info(self):
        """Test creating valid PersonalInfo"""
        data = {
            "full_name": "John Doe",
            "email": "john.doe@example.com",
            "phone": "+1-234-567-8900",
            "linkedin_url": "https://linkedin.com/in/johndoe",
            "location": "San Francisco, CA"
        }
        
        personal_info = PersonalInfo(**data)
        assert personal_info.full_name == "John Doe"
        assert personal_info.email == "john.doe@example.com"
        assert personal_info.phone == "+1-234-567-8900"
    
    def test_invalid_email(self):
        """Test invalid email validation"""
        data = {
            "full_name": "John Doe",
            "email": "invalid-email"
        }
        
        with pytest.raises(ValidationError) as exc_info:
            PersonalInfo(**data)
        
        assert "email" in str(exc_info.value)
    
    def test_url_normalization(self):
        """Test URL normalization"""
        data = {
            "full_name": "John Doe",
            "linkedin_url": "linkedin.com/in/johndoe"  # Missing https://
        }
        
        personal_info = PersonalInfo(**data)
        assert personal_info.linkedin_url == "https://linkedin.com/in/johndoe"


class TestExperience:
    """Test Experience model"""
    
    def test_valid_experience(self):
        """Test creating valid Experience"""
        data = {
            "company_name": "Tech Corp",
            "job_title": "Senior Software Engineer",
            "start_date": "2020-01",
            "end_date": "Present",
            "responsibilities": [
                "Led development team",
                "Implemented microservices"
            ],
            "technologies_used": ["Python", "AWS", "Docker"]
        }
        
        exp = Experience(**data)
        assert exp.company_name == "Tech Corp"
        assert exp.is_current is True
        assert len(exp.responsibilities) == 2
    
    def test_date_validation(self):
        """Test date format validation"""
        data = {
            "company_name": "Tech Corp",
            "job_title": "Engineer",
            "start_date": "2020",  # Valid: YYYY format
            "end_date": "2023-06"  # Valid: YYYY-MM format
        }
        
        exp = Experience(**data)
        assert exp.start_date == "2020"
        assert exp.end_date == "2023-06"
        assert exp.is_current is False
    
    def test_invalid_date_format(self):
        """Test invalid date format"""
        data = {
            "company_name": "Tech Corp",
            "job_title": "Engineer",
            "start_date": "20/01/2020"  # Invalid format
        }
        
        with pytest.raises(ValidationError) as exc_info:
            Experience(**data)
        
        assert "Invalid date format" in str(exc_info.value)


class TestEducation:
    """Test Education model"""
    
    def test_valid_education(self):
        """Test creating valid Education"""
        data = {
            "institution_name": "MIT",
            "degree": "Bachelor of Science",
            "field_of_study": "Computer Science",
            "end_date": "2018",
            "gpa": 3.8,
            "honors": ["Dean's List", "Summa Cum Laude"]
        }
        
        edu = Education(**data)
        assert edu.institution_name == "MIT"
        assert edu.gpa == 3.8
        assert len(edu.honors) == 2
    
    def test_invalid_gpa(self):
        """Test GPA validation"""
        data = {
            "institution_name": "MIT",
            "gpa": 6.0  # Invalid GPA
        }
        
        with pytest.raises(ValidationError) as exc_info:
            Education(**data)
        
        assert "GPA must be between 0 and 5.0" in str(exc_info.value)


class TestResumeData:
    """Test complete ResumeData model"""
    
    def test_minimal_resume_data(self):
        """Test creating ResumeData with minimal required fields"""
        data = {
            "personal_info": {
                "full_name": "Jane Smith"
            },
            "experiences": [],
            "education": []
        }
        
        resume = ResumeData(**data)
        assert resume.personal_info.full_name == "Jane Smith"
        assert len(resume.experiences) == 0
        assert len(resume.education) == 0
    
    def test_complete_resume_data(self):
        """Test creating complete ResumeData"""
        data = {
            "personal_info": {
                "full_name": "Jane Smith",
                "email": "jane@example.com",
                "phone": "+1-234-567-8900",
                "location": "New York, NY"
            },
            "professional_summary": "Experienced software engineer...",
            "experiences": [
                {
                    "company_name": "Tech Corp",
                    "job_title": "Senior Engineer",
                    "start_date": "2020-01",
                    "end_date": "Present",
                    "responsibilities": ["Led team", "Built systems"]
                }
            ],
            "education": [
                {
                    "institution_name": "MIT",
                    "degree": "BS",
                    "field_of_study": "Computer Science",
                    "end_date": "2018"
                }
            ],
            "skills": [
                {
                    "category": "Programming",
                    "skills": ["Python", "Java", "JavaScript"]
                }
            ],
            "extraction_confidence": 0.95,
            "total_pages": 2
        }
        
        resume = ResumeData(**data)
        assert resume.personal_info.email == "jane@example.com"
        assert len(resume.experiences) == 1
        assert resume.experiences[0].is_current is True
        assert len(resume.skills) == 1
        assert len(resume.skills[0].skills) == 3
        assert resume.extraction_confidence == 0.95
    
    def test_json_serialization(self):
        """Test JSON serialization of ResumeData"""
        data = {
            "personal_info": {
                "full_name": "Test User"
            },
            "extraction_timestamp": datetime.now()
        }
        
        resume = ResumeData(**data)
        json_data = resume.dict()
        
        assert json_data["personal_info"]["full_name"] == "Test User"
        assert "extraction_timestamp" in json_data


class TestExtractionResult:
    """Test ExtractionResult model"""
    
    def test_successful_extraction(self):
        """Test successful extraction result"""
        resume_data = ResumeData(
            personal_info=PersonalInfo(full_name="John Doe")
        )
        
        result = ExtractionResult(
            success=True,
            data=resume_data,
            quality_score=0.85,
            issues=["Minor formatting issue"],
            processing_time=3.5,
            tokens_used=2500
        )
        
        assert result.success is True
        assert result.quality_score == 0.85
        assert len(result.issues) == 1
        assert result.tokens_used == 2500
    
    def test_failed_extraction(self):
        """Test failed extraction result"""
        result = ExtractionResult(
            success=False,
            error="PDF parsing failed",
            quality_score=0.0,
            processing_time=1.2
        )
        
        assert result.success is False
        assert result.error == "PDF parsing failed"
        assert result.data is None
        assert result.quality_score == 0.0
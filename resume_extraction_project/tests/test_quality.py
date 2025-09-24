"""
Tests for quality validation
"""

import pytest
from src.quality_validator import QualityValidator
from src.models import ResumeData, PersonalInfo, Experience, Education, Skill


class TestQualityValidator:
    """Test QualityValidator class"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.validator = QualityValidator()
        
        # Create sample resume data
        self.sample_resume = ResumeData(
            personal_info=PersonalInfo(
                full_name="John Doe",
                email="john.doe@example.com",
                phone="+1-234-567-8900"
            ),
            experiences=[
                Experience(
                    company_name="Tech Corp",
                    job_title="Senior Engineer",
                    start_date="2020-01",
                    end_date="2023-06",
                    responsibilities=["Led team", "Built systems"]
                )
            ],
            education=[
                Education(
                    institution_name="MIT",
                    degree="BS Computer Science",
                    end_date="2018",
                    gpa=3.8
                )
            ],
            skills=[
                Skill(
                    category="Programming",
                    skills=["Python", "Java", "JavaScript"]
                )
            ]
        )
        
        self.sample_text = """
        John Doe
        Senior Software Engineer
        john.doe@example.com
        +1-234-567-8900
        
        EXPERIENCE
        Tech Corp - Senior Engineer
        January 2020 - June 2023
        - Led team
        - Built systems
        
        EDUCATION
        MIT
        BS Computer Science
        GPA: 3.8
        
        SKILLS
        Programming: Python, Java, JavaScript
        """
    
    def test_completeness_check_passing(self):
        """Test completeness check with complete data"""
        result = self.validator._check_completeness(
            self.sample_resume,
            self.sample_text
        )
        
        assert result["passed"] is True
        assert result["score"] >= 0.7
        assert len(result["issues"]) == 0
    
    def test_completeness_check_missing_email(self):
        """Test completeness check when email is missing"""
        # Create resume without email
        resume = ResumeData(
            personal_info=PersonalInfo(
                full_name="John Doe"
            )
        )
        
        # Text contains email
        text_with_email = "john.doe@example.com"
        
        result = self.validator._check_completeness(resume, text_with_email)
        
        assert "Email found in text but not extracted" in result["issues"]
        assert result["score"] < 1.0
    
    def test_consistency_check_valid(self):
        """Test consistency check with valid data"""
        result = self.validator._check_consistency(self.sample_resume)
        
        assert result["passed"] is True
        assert result["score"] >= 0.8
        assert len(result["issues"]) == 0
    
    def test_consistency_check_invalid_dates(self):
        """Test consistency check with invalid date order"""
        # Create resume with invalid dates
        resume = ResumeData(
            personal_info=PersonalInfo(full_name="Test User"),
            experiences=[
                Experience(
                    company_name="Company",
                    job_title="Role",
                    start_date="2023-01",
                    end_date="2020-01"  # End before start
                )
            ]
        )
        
        result = self.validator._check_consistency(resume)
        
        assert "Start date after end date" in str(result["issues"])
        assert result["score"] < 1.0
    
    def test_consistency_check_invalid_gpa(self):
        """Test consistency check with invalid GPA"""
        resume = ResumeData(
            personal_info=PersonalInfo(full_name="Test User"),
            education=[
                Education(
                    institution_name="University",
                    gpa=5.5  # Invalid GPA
                )
            ]
        )
        
        result = self.validator._check_consistency(resume)
        
        assert "Invalid GPA value" in str(result["issues"])
        assert result["passed"] is False
    
    def test_accuracy_check(self):
        """Test accuracy check against original text"""
        result = self.validator._check_accuracy(
            self.sample_resume,
            self.sample_text
        )
        
        # Name should be found in text
        assert result["score"] > 0.7
        assert result["passed"] is True
    
    def test_accuracy_check_name_not_in_text(self):
        """Test accuracy when extracted name not in original text"""
        resume = ResumeData(
            personal_info=PersonalInfo(
                full_name="Jane Smith"  # Not in text
            )
        )
        
        result = self.validator._check_accuracy(resume, self.sample_text)
        
        assert "Extracted name not found in original text" in result["issues"]
        assert result["score"] < 1.0
    
    def test_formatting_check(self):
        """Test formatting quality check"""
        result = self.validator._check_formatting(self.sample_resume)
        
        assert result["passed"] is True
        assert result["score"] >= 0.8
    
    def test_formatting_check_empty_descriptions(self):
        """Test formatting with empty descriptions"""
        resume = ResumeData(
            personal_info=PersonalInfo(full_name="Test User"),
            experiences=[
                Experience(
                    company_name="Company",
                    job_title="Role",
                    responsibilities=[]  # Empty responsibilities
                )
            ]
        )
        
        result = self.validator._check_formatting(resume)
        
        assert "No responsibilities/descriptions extracted" in str(result["issues"])
        assert result["score"] < 1.0
    
    def test_complete_validation(self):
        """Test complete validation pipeline"""
        report = self.validator.validate(
            self.sample_resume,
            self.sample_text
        )
        
        assert "passed" in report
        assert "overall_score" in report
        assert "total_issues" in report
        assert "checks" in report
        assert "timestamp" in report
        
        # Should have all check categories
        assert "completeness" in report["checks"]
        assert "consistency" in report["checks"]
        assert "accuracy" in report["checks"]
        assert "formatting" in report["checks"]
    
    def test_improvement_suggestions(self):
        """Test generation of improvement suggestions"""
        # Create report with issues
        report = {
            "all_issues": [
                "Email found in text but not extracted",
                "Phone number found but not extracted",
                "Invalid date format in experience",
                "Company name 'ABC Corp' not found in original text"
            ]
        }
        
        suggestions = self.validator.get_improvement_suggestions(report)
        
        assert len(suggestions) > 0
        assert any("email" in s.lower() for s in suggestions)
        assert any("phone" in s.lower() for s in suggestions)
        assert any("date" in s.lower() for s in suggestions)
"""
Quality validator for extracted resume data
"""

import re
from typing import Dict, List, Optional, Any
from datetime import datetime
import structlog
from .models import ResumeData

logger = structlog.get_logger()


class QualityValidator:
    """Validates the quality of extracted resume data"""
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize the quality validator.
        
        Args:
            config: Configuration for quality thresholds
        """
        self.config = config or self._get_default_config()
        logger.info("Quality validator initialized")
    
    def _get_default_config(self) -> Dict:
        """Get default quality configuration"""
        return {
            "min_completeness_score": 0.7,
            "min_consistency_score": 0.8,
            "required_fields": ["personal_info", "experiences", "education"],
            "min_experience_entries": 1,
            "min_education_entries": 1,
            "min_skills": 3
        }
    
    def validate(self, data: ResumeData, original_text: str) -> Dict[str, Any]:
        """
        Run complete quality validation on extracted data.
        
        Args:
            data: Extracted resume data
            original_text: Original document text
            
        Returns:
            Validation report with scores and issues
        """
        logger.info("Starting quality validation")
        
        # Run all validation checks
        completeness = self._check_completeness(data, original_text)
        consistency = self._check_consistency(data)
        accuracy = self._check_accuracy(data, original_text)
        formatting = self._check_formatting(data)
        
        # Calculate overall score
        scores = [
            completeness["score"],
            consistency["score"],
            accuracy["score"],
            formatting["score"]
        ]
        overall_score = sum(scores) / len(scores)
        
        # Compile all issues
        all_issues = (
            completeness["issues"] +
            consistency["issues"] +
            accuracy["issues"] +
            formatting["issues"]
        )
        
        # Determine if validation passed
        passed = (
            overall_score >= self.config["min_completeness_score"] and
            len(all_issues) < 10  # Threshold for acceptable issues
        )
        
        report = {
            "passed": passed,
            "overall_score": overall_score,
            "total_issues": len(all_issues),
            "checks": {
                "completeness": completeness,
                "consistency": consistency,
                "accuracy": accuracy,
                "formatting": formatting
            },
            "all_issues": all_issues,
            "timestamp": datetime.now().isoformat()
        }
        
        logger.info(
            "Validation completed",
            passed=passed,
            score=overall_score,
            issues=len(all_issues)
        )
        
        return report
    
    def _check_completeness(self, data: ResumeData, original_text: str) -> Dict[str, Any]:
        """
        Check if all expected fields are extracted.
        
        Args:
            data: Extracted data
            original_text: Original text
            
        Returns:
            Completeness check results
        """
        issues = []
        score = 1.0
        
        # Check required fields
        if not data.personal_info.full_name:
            issues.append("Missing candidate name")
            score -= 0.2
        
        if not data.personal_info.email:
            # Check if email exists in original text
            if re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', original_text):
                issues.append("Email found in text but not extracted")
                score -= 0.1
        
        if not data.personal_info.phone:
            # Check if phone exists in original text
            if re.search(r'[\+]?[(]?[0-9]{3}[)]?[-\s\.]?[0-9]{3}[-\s\.]?[0-9]{4,6}', original_text):
                issues.append("Phone number found in text but not extracted")
                score -= 0.1
        
        # Check experience section
        if len(data.experiences) < self.config["min_experience_entries"]:
            if any(word in original_text.upper() for word in ['EXPERIENCE', 'EMPLOYMENT', 'WORK']):
                issues.append(f"Insufficient experience entries extracted (found: {len(data.experiences)})")
                score -= 0.15
        
        # Check education section
        if len(data.education) < self.config["min_education_entries"]:
            if 'EDUCATION' in original_text.upper():
                issues.append(f"Insufficient education entries extracted (found: {len(data.education)})")
                score -= 0.15
        
        # Check skills
        total_skills = sum(len(skill.skills) for skill in data.skills)
        if total_skills < self.config["min_skills"]:
            if 'SKILLS' in original_text.upper() or 'TECHNICAL' in original_text.upper():
                issues.append(f"Insufficient skills extracted (found: {total_skills})")
                score -= 0.1
        
        # Check for summary/objective
        if not data.professional_summary:
            if any(word in original_text.upper() for word in ['SUMMARY', 'OBJECTIVE', 'PROFILE']):
                issues.append("Summary/objective section found but not extracted")
                score -= 0.05
        
        return {
            "score": max(0, score),
            "issues": issues,
            "passed": score >= self.config["min_completeness_score"]
        }
    
    def _check_consistency(self, data: ResumeData) -> Dict[str, Any]:
        """
        Check internal consistency of extracted data.
        
        Args:
            data: Extracted data
            
        Returns:
            Consistency check results
        """
        issues = []
        score = 1.0
        
        # Check date consistency in experiences
        for i, exp in enumerate(data.experiences):
            if exp.start_date and exp.end_date and exp.end_date not in ['Present', 'Current']:
                try:
                    # Simple date comparison (would need proper date parsing in production)
                    if exp.start_date > exp.end_date:
                        issues.append(f"Experience {i+1}: Start date after end date")
                        score -= 0.1
                except:
                    pass
        
        # Check for duplicate experiences
        exp_keys = [(exp.company_name, exp.job_title) for exp in data.experiences]
        if len(exp_keys) != len(set(exp_keys)):
            issues.append("Duplicate experience entries detected")
            score -= 0.1
        
        # Check education dates
        for i, edu in enumerate(data.education):
            if edu.gpa and (edu.gpa < 0 or edu.gpa > 5.0):
                issues.append(f"Education {i+1}: Invalid GPA value ({edu.gpa})")
                score -= 0.05
        
        # Check email format
        if data.personal_info.email:
            if not re.match(r'^[^@]+@[^@]+\.[^@]+$', data.personal_info.email):
                issues.append("Invalid email format")
                score -= 0.1
        
        # Check URL formats
        for url_field in [data.personal_info.linkedin_url, data.personal_info.github_url]:
            if url_field and not url_field.startswith(('http://', 'https://')):
                issues.append(f"Invalid URL format: {url_field}")
                score -= 0.05
        
        return {
            "score": max(0, score),
            "issues": issues,
            "passed": score >= self.config["min_consistency_score"]
        }
    
    def _check_accuracy(self, data: ResumeData, original_text: str) -> Dict[str, Any]:
        """
        Check accuracy of extraction against original text.
        
        Args:
            data: Extracted data
            original_text: Original text
            
        Returns:
            Accuracy check results
        """
        issues = []
        score = 1.0
        
        # Check if extracted name appears in original text
        if data.personal_info.full_name:
            if data.personal_info.full_name.lower() not in original_text.lower():
                # Check if parts of the name appear
                name_parts = data.personal_info.full_name.split()
                if not all(part.lower() in original_text.lower() for part in name_parts):
                    issues.append("Extracted name not found in original text")
                    score -= 0.2
        
        # Check if company names appear in text
        for exp in data.experiences:
            if exp.company_name and exp.company_name.lower() not in original_text.lower():
                issues.append(f"Company name '{exp.company_name}' not found in original text")
                score -= 0.05
        
        # Check if education institutions appear in text
        for edu in data.education:
            if edu.institution_name and edu.institution_name.lower() not in original_text.lower():
                # Allow for common abbreviations
                if not any(word.lower() in original_text.lower() for word in edu.institution_name.split()[:2]):
                    issues.append(f"Institution '{edu.institution_name}' not found in original text")
                    score -= 0.05
        
        return {
            "score": max(0, score),
            "issues": issues,
            "passed": score >= 0.7
        }
    
    def _check_formatting(self, data: ResumeData) -> Dict[str, Any]:
        """
        Check formatting and data quality.
        
        Args:
            data: Extracted data
            
        Returns:
            Formatting check results
        """
        issues = []
        score = 1.0
        
        # Check for empty or minimal descriptions
        for i, exp in enumerate(data.experiences):
            if exp.responsibilities and len(exp.responsibilities) == 0:
                issues.append(f"Experience {i+1}: No responsibilities/descriptions extracted")
                score -= 0.05
            elif exp.description and len(exp.description) < 20:
                issues.append(f"Experience {i+1}: Very short description")
                score -= 0.03
        
        # Check date formats
        date_pattern = re.compile(r'^\d{4}(-\d{2})?$|^(Present|Current)$', re.IGNORECASE)
        
        for exp in data.experiences:
            if exp.start_date and not date_pattern.match(exp.start_date):
                issues.append(f"Invalid date format in experience: {exp.start_date}")
                score -= 0.02
        
        # Check for reasonable field lengths
        if data.professional_summary and len(data.professional_summary) > 2000:
            issues.append("Professional summary unusually long")
            score -= 0.02
        
        if data.personal_info.full_name and len(data.personal_info.full_name) > 100:
            issues.append("Name field unusually long")
            score -= 0.05
        
        return {
            "score": max(0, score),
            "issues": issues,
            "passed": score >= 0.8
        }
    
    def get_improvement_suggestions(self, validation_report: Dict[str, Any]) -> List[str]:
        """
        Generate suggestions for improving extraction quality.
        
        Args:
            validation_report: Validation report from validate()
            
        Returns:
            List of improvement suggestions
        """
        suggestions = []
        
        # Analyze issues and provide targeted suggestions
        issues_text = " ".join(validation_report["all_issues"])
        
        if "email" in issues_text.lower():
            suggestions.append("Review email extraction patterns - consider handling various email formats")
        
        if "phone" in issues_text.lower():
            suggestions.append("Improve phone number detection - support international formats")
        
        if "date" in issues_text.lower():
            suggestions.append("Standardize date parsing - handle various date formats consistently")
        
        if "not found in original text" in issues_text:
            suggestions.append("Check for hallucination - ensure LLM only extracts existing information")
        
        if validation_report["checks"]["completeness"]["score"] < 0.7:
            suggestions.append("Improve section detection - may need to adjust section header patterns")
        
        if validation_report["checks"]["consistency"]["score"] < 0.8:
            suggestions.append("Add validation rules in the LLM prompt for better consistency")
        
        return suggestions
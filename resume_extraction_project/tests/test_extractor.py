"""
Tests for the extraction pipeline
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import json
from datetime import datetime

from src.extractor import ResumeExtractor, BatchProcessor
from src.models import ResumeData, ExtractionResult, PersonalInfo


class TestResumeExtractor:
    """Test ResumeExtractor class"""
    
    @patch('src.extractor.DocumentProcessor')
    @patch('src.extractor.LLMProcessor')
    @patch('src.extractor.QualityValidator')
    def test_successful_extraction(self, mock_validator, mock_llm, mock_doc):
        """Test successful extraction flow"""
        # Setup mocks
        mock_doc_instance = Mock()
        mock_doc.return_value = mock_doc_instance
        mock_doc_instance.extract_text_from_pdf.return_value = {
            "raw_text": "John Doe\nSoftware Engineer\njohn@example.com",
            "pages": [{"page_number": 1, "lines": []}],
            "sections": [],
            "tables": []
        }
        
        mock_llm_instance = Mock()
        mock_llm.return_value = mock_llm_instance
        mock_llm_instance.extract_structured_data.return_value = {
            "data": {
                "personal_info": {
                    "full_name": "John Doe",
                    "email": "john@example.com"
                },
                "experiences": [],
                "education": []
            },
            "tokens_used": 1500
        }
        
        mock_validator_instance = Mock()
        mock_validator.return_value = mock_validator_instance
        mock_validator_instance.validate.return_value = {
            "overall_score": 0.85,
            "all_issues": ["Minor issue"],
            "passed": True
        }
        
        # Test extraction
        extractor = ResumeExtractor()
        result = extractor.extract("test.pdf")
        
        # Verify result
        assert result.success is True
        assert result.data.personal_info.full_name == "John Doe"
        assert result.quality_score == 0.85
        assert len(result.issues) == 1
        assert result.tokens_used == 1500
        
        # Verify method calls
        mock_doc_instance.extract_text_from_pdf.assert_called_once_with("test.pdf")
        mock_llm_instance.extract_structured_data.assert_called_once()
        mock_validator_instance.validate.assert_called_once()
    
    @patch('src.extractor.DocumentProcessor')
    @patch('src.extractor.LLMProcessor')
    def test_extraction_with_validation_error(self, mock_llm, mock_doc):
        """Test extraction with validation error"""
        # Setup mocks
        mock_doc_instance = Mock()
        mock_doc.return_value = mock_doc_instance
        mock_doc_instance.extract_text_from_pdf.return_value = {
            "raw_text": "Invalid data",
            "pages": [],
            "sections": [],
            "tables": []
        }
        
        mock_llm_instance = Mock()
        mock_llm.return_value = mock_llm_instance
        mock_llm_instance.extract_structured_data.return_value = {
            "data": {
                "personal_info": {
                    # Missing required field "full_name"
                    "email": "test@example.com"
                }
            },
            "tokens_used": 500
        }
        
        # Test extraction
        extractor = ResumeExtractor()
        result = extractor.extract("test.pdf")
        
        # Verify result
        assert result.success is False
        assert result.data is None
        assert "validation failed" in result.error.lower()
        assert result.tokens_used == 500
    
    @patch('src.extractor.DocumentProcessor')
    def test_extraction_with_document_error(self, mock_doc):
        """Test extraction when document processing fails"""
        # Setup mock to raise exception
        mock_doc_instance = Mock()
        mock_doc.return_value = mock_doc_instance
        mock_doc_instance.extract_text_from_pdf.side_effect = Exception("PDF corrupt")
        
        # Test extraction
        extractor = ResumeExtractor()
        result = extractor.extract("corrupt.pdf")
        
        # Verify result
        assert result.success is False
        assert result.data is None
        assert "PDF corrupt" in result.error
        assert result.quality_score == 0.0


class TestBatchProcessor:
    """Test BatchProcessor class"""
    
    @patch('src.extractor.ResumeExtractor')
    def test_batch_processing(self, mock_extractor_class):
        """Test batch processing of multiple files"""
        # Setup mock extractor
        mock_extractor = Mock()
        mock_extractor_class.return_value = mock_extractor
        
        # Create mock results
        successful_result = Mock()
        successful_result.success = True
        successful_result.quality_score = 0.9
        successful_result.issues = []
        successful_result.processing_time = 3.0
        successful_result.tokens_used = 2000
        successful_result.error = None
        successful_result.data = Mock()
        successful_result.data.dict.return_value = {"personal_info": {"full_name": "John"}}
        
        failed_result = Mock()
        failed_result.success = False
        failed_result.quality_score = 0.0
        failed_result.issues = []
        failed_result.processing_time = 1.0
        failed_result.tokens_used = 0
        failed_result.error = "Failed to process"
        failed_result.data = None
        
        # Mock extract to return different results
        mock_extractor.extract.side_effect = [successful_result, failed_result]
        
        # Create temp directory with files
        import tempfile
        import os
        
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create test PDF files
            pdf1 = os.path.join(tmpdir, "resume1.pdf")
            pdf2 = os.path.join(tmpdir, "resume2.pdf")
            
            # Create dummy files
            open(pdf1, 'w').close()
            open(pdf2, 'w').close()
            
            # Test batch processing
            processor = BatchProcessor(mock_extractor)
            results = processor.process_directory(tmpdir)
            
            # Verify results
            assert len(results) == 2
            assert results[0]["success"] is True
            assert results[0]["quality_score"] == 0.9
            assert results[1]["success"] is False
            assert results[1]["error"] == "Failed to process"
    
    def test_generate_report(self):
        """Test report generation from batch results"""
        # Create test results
        results = [
            {
                "file": "resume1.pdf",
                "success": True,
                "quality_score": 0.9,
                "issues_count": 1,
                "processing_time": 3.0,
                "tokens_used": 2000,
                "data": {"test": "data"},
                "error": None
            },
            {
                "file": "resume2.pdf",
                "success": True,
                "quality_score": 0.7,
                "issues_count": 3,
                "processing_time": 2.5,
                "tokens_used": 1800,
                "data": {"test": "data2"},
                "error": None
            },
            {
                "file": "resume3.pdf",
                "success": False,
                "error": "Processing failed"
            }
        ]
        
        # Generate report
        processor = BatchProcessor()
        report = processor.generate_report(results)
        
        # Verify report
        assert report["summary"]["total_files"] == 3
        assert report["summary"]["successful"] == 2
        assert report["summary"]["failed"] == 1
        assert report["summary"]["success_rate"] == 2/3
        assert report["summary"]["average_quality_score"] == 0.8  # (0.9 + 0.7) / 2
        assert report["summary"]["average_processing_time"] == 2.75  # (3.0 + 2.5) / 2
        assert report["summary"]["total_tokens_used"] == 3800
        
        # Check quality distribution
        assert report["quality_distribution"]["excellent"] == 1  # score >= 0.9
        assert report["quality_distribution"]["good"] == 1  # 0.7 <= score < 0.9
        
        # Check failed files
        assert len(report["failed_files"]) == 1
        assert report["failed_files"][0]["file"] == "resume3.pdf"
"""
Main extractor module that orchestrates the extraction pipeline
"""

import os
import time
from typing import Optional, List, Dict, Any, Type
from pathlib import Path
import structlog
from pydantic import BaseModel, ValidationError

from .document_processor import DocumentProcessor
from .llm_processor import LLMProcessor
from .quality_validator import QualityValidator
from .models import ResumeData, ExtractionResult

logger = structlog.get_logger()


class ResumeExtractor:
    """Main class for extracting structured data from resume PDFs"""
    
    def __init__(
        self,
        azure_endpoint: Optional[str] = None,
        azure_key: Optional[str] = None,
        openai_key: Optional[str] = None,
        model: str = "gpt-4o"
    ):
        """
        Initialize the resume extractor.
        
        Args:
            azure_endpoint: Azure Document Intelligence endpoint
            azure_key: Azure API key
            openai_key: OpenAI API key
            model: LLM model to use (default: gpt-4o)
        """
        self.document_processor = DocumentProcessor(azure_endpoint, azure_key)
        self.llm_processor = LLMProcessor(openai_key, model)
        self.quality_validator = QualityValidator()
        self.schema = ResumeData
        
        logger.info("Resume extractor initialized", model=model)
    
    def extract(self, file_path: str) -> ExtractionResult:
        """
        Extract structured data from a resume PDF.
        
        Args:
            file_path: Path to the PDF file
            
        Returns:
            ExtractionResult with extracted data and quality metrics
        """
        start_time = time.time()
        logger.info("Starting extraction", file=file_path)
        
        try:
            # Step 1: Extract text using Azure Document Intelligence
            document_text = self.document_processor.extract_text_from_pdf(file_path)
            
            # Step 2: Extract structured data using LLM
            llm_result = self.llm_processor.extract_structured_data(
                document_text,
                self.schema
            )
            
            # Step 3: Validate the extracted data
            extracted_data = llm_result["data"]
            
            # Try to create a validated model instance
            try:
                validated_data = self.schema(**extracted_data)
                
                # Add metadata
                validated_data.extraction_timestamp = time.time()
                validated_data.source_file = os.path.basename(file_path)
                validated_data.total_pages = len(document_text.get("pages", []))
                
                # Step 4: Run quality validation
                validation_report = self.quality_validator.validate(
                    validated_data,
                    document_text["raw_text"]
                )
                
                # Calculate processing time
                processing_time = time.time() - start_time
                
                # Create successful result
                result = ExtractionResult(
                    success=True,
                    data=validated_data,
                    quality_score=validation_report["overall_score"],
                    issues=validation_report["all_issues"],
                    processing_time=processing_time,
                    tokens_used=llm_result.get("tokens_used")
                )
                
                logger.info(
                    "Extraction successful",
                    quality_score=result.quality_score,
                    processing_time=processing_time,
                    issues_count=len(result.issues)
                )
                
                return result
                
            except ValidationError as e:
                # Handle validation errors
                issues = [f"{err['loc']}: {err['msg']}" for err in e.errors()]
                
                logger.warning("Validation failed", errors=issues)
                
                return ExtractionResult(
                    success=False,
                    data=None,
                    quality_score=0.0,
                    issues=issues,
                    error="Data validation failed",
                    processing_time=time.time() - start_time,
                    tokens_used=llm_result.get("tokens_used")
                )
                
        except Exception as e:
            # Handle extraction errors
            logger.error("Extraction failed", error=str(e))
            
            return ExtractionResult(
                success=False,
                data=None,
                quality_score=0.0,
                issues=[],
                error=str(e),
                processing_time=time.time() - start_time
            )
    
    def extract_from_bytes(self, pdf_bytes: bytes, filename: str = "resume.pdf") -> ExtractionResult:
        """
        Extract structured data from PDF bytes.
        
        Args:
            pdf_bytes: PDF file as bytes
            filename: Original filename for metadata
            
        Returns:
            ExtractionResult with extracted data and quality metrics
        """
        start_time = time.time()
        logger.info("Starting extraction from bytes", filename=filename)
        
        try:
            # Extract text from bytes
            document_text = self.document_processor.extract_text_from_bytes(pdf_bytes)
            
            # Continue with normal extraction pipeline
            llm_result = self.llm_processor.extract_structured_data(
                document_text,
                self.schema
            )
            
            extracted_data = llm_result["data"]
            validated_data = self.schema(**extracted_data)
            
            validated_data.extraction_timestamp = time.time()
            validated_data.source_file = filename
            validated_data.total_pages = len(document_text.get("pages", []))
            
            validation_report = self.quality_validator.validate(
                validated_data,
                document_text["raw_text"]
            )
            
            processing_time = time.time() - start_time
            
            return ExtractionResult(
                success=True,
                data=validated_data,
                quality_score=validation_report["overall_score"],
                issues=validation_report["all_issues"],
                processing_time=processing_time,
                tokens_used=llm_result.get("tokens_used")
            )
            
        except Exception as e:
            logger.error("Extraction from bytes failed", error=str(e))
            
            return ExtractionResult(
                success=False,
                data=None,
                quality_score=0.0,
                issues=[],
                error=str(e),
                processing_time=time.time() - start_time
            )
    
    def set_schema(self, schema: Type[BaseModel]):
        """
        Set a custom schema for extraction.
        
        Args:
            schema: Pydantic model class for the extraction schema
        """
        self.schema = schema
        logger.info("Schema updated", schema=schema.__name__)


class BatchProcessor:
    """Process multiple resumes in batch"""
    
    def __init__(self, extractor: Optional[ResumeExtractor] = None):
        """
        Initialize batch processor.
        
        Args:
            extractor: ResumeExtractor instance (creates new if not provided)
        """
        self.extractor = extractor or ResumeExtractor()
        logger.info("Batch processor initialized")
    
    def process_directory(
        self,
        directory: str,
        pattern: str = "*.pdf",
        max_files: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Process all PDF files in a directory.
        
        Args:
            directory: Directory path containing PDFs
            pattern: File pattern to match (default: *.pdf)
            max_files: Maximum number of files to process
            
        Returns:
            List of extraction results
        """
        directory_path = Path(directory)
        
        if not directory_path.exists():
            raise ValueError(f"Directory not found: {directory}")
        
        # Find all matching files
        pdf_files = list(directory_path.glob(pattern))
        
        if max_files:
            pdf_files = pdf_files[:max_files]
        
        logger.info(f"Found {len(pdf_files)} files to process")
        
        results = []
        
        for i, pdf_file in enumerate(pdf_files, 1):
            logger.info(f"Processing file {i}/{len(pdf_files)}: {pdf_file.name}")
            
            try:
                result = self.extractor.extract(str(pdf_file))
                
                results.append({
                    "file": pdf_file.name,
                    "path": str(pdf_file),
                    "success": result.success,
                    "quality_score": result.quality_score,
                    "issues_count": len(result.issues),
                    "processing_time": result.processing_time,
                    "tokens_used": result.tokens_used,
                    "data": result.data.dict() if result.data else None,
                    "error": result.error
                })
                
            except Exception as e:
                logger.error(f"Failed to process {pdf_file.name}", error=str(e))
                
                results.append({
                    "file": pdf_file.name,
                    "path": str(pdf_file),
                    "success": False,
                    "error": str(e)
                })
        
        return results
    
    def generate_report(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate a summary report from batch processing results.
        
        Args:
            results: List of processing results
            
        Returns:
            Summary report dictionary
        """
        total_files = len(results)
        successful = sum(1 for r in results if r.get("success"))
        failed = total_files - successful
        
        quality_scores = [r["quality_score"] for r in results if r.get("quality_score")]
        avg_quality = sum(quality_scores) / len(quality_scores) if quality_scores else 0
        
        processing_times = [r["processing_time"] for r in results if r.get("processing_time")]
        avg_time = sum(processing_times) / len(processing_times) if processing_times else 0
        
        total_tokens = sum(r.get("tokens_used", 0) for r in results if r.get("tokens_used"))
        
        # Collect all issues
        all_issues = []
        for r in results:
            if r.get("data") and r.get("issues_count"):
                all_issues.extend(r.get("issues", []))
        
        # Find common issues
        issue_frequency = {}
        for issue in all_issues:
            issue_type = issue.split(":")[0] if ":" in issue else issue
            issue_frequency[issue_type] = issue_frequency.get(issue_type, 0) + 1
        
        report = {
            "summary": {
                "total_files": total_files,
                "successful": successful,
                "failed": failed,
                "success_rate": successful / total_files if total_files > 0 else 0,
                "average_quality_score": avg_quality,
                "average_processing_time": avg_time,
                "total_tokens_used": total_tokens
            },
            "quality_distribution": {
                "excellent": sum(1 for s in quality_scores if s >= 0.9),
                "good": sum(1 for s in quality_scores if 0.7 <= s < 0.9),
                "fair": sum(1 for s in quality_scores if 0.5 <= s < 0.7),
                "poor": sum(1 for s in quality_scores if s < 0.5)
            },
            "common_issues": dict(sorted(
                issue_frequency.items(),
                key=lambda x: x[1],
                reverse=True
            )[:10]),
            "failed_files": [
                {"file": r["file"], "error": r.get("error")}
                for r in results if not r.get("success")
            ],
            "detailed_results": results
        }
        
        logger.info(
            "Batch processing report generated",
            success_rate=report["summary"]["success_rate"],
            avg_quality=avg_quality
        )
        
        return report
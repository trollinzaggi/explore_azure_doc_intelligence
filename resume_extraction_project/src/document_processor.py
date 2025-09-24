"""
Document processor using Azure Document Intelligence
"""

import os
from typing import Dict, List, Optional, Any
from azure.ai.formrecognizer import DocumentAnalysisClient
from azure.core.credentials import AzureKeyCredential
from azure.core.exceptions import HttpResponseError
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

logger = structlog.get_logger()


class DocumentProcessor:
    """Handles document processing with Azure Document Intelligence"""
    
    def __init__(self, endpoint: Optional[str] = None, api_key: Optional[str] = None):
        """
        Initialize the document processor.
        
        Args:
            endpoint: Azure endpoint (uses env var if not provided)
            api_key: Azure API key (uses env var if not provided)
        """
        self.endpoint = endpoint or os.getenv("AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT")
        self.api_key = api_key or os.getenv("AZURE_DOCUMENT_INTELLIGENCE_API_KEY")
        
        if not self.endpoint or not self.api_key:
            raise ValueError("Azure Document Intelligence credentials not provided")
        
        self.client = DocumentAnalysisClient(
            endpoint=self.endpoint,
            credential=AzureKeyCredential(self.api_key)
        )
        logger.info("Document processor initialized", endpoint=self.endpoint)
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    def extract_text_from_pdf(self, pdf_path: str) -> Dict[str, Any]:
        """
        Extract text and structure from PDF using Azure Document Intelligence.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary containing extracted text and structure
        """
        logger.info("Extracting text from PDF", pdf_path=pdf_path)
        
        try:
            with open(pdf_path, "rb") as f:
                poller = self.client.begin_analyze_document(
                    "prebuilt-layout",
                    document=f
                )
            
            result = poller.result()
            
            # Process the extraction results
            extracted_data = self._process_extraction_result(result)
            
            logger.info(
                "Text extraction completed",
                pages=len(extracted_data["pages"]),
                sections=len(extracted_data["sections"]),
                tables=len(extracted_data["tables"])
            )
            
            return extracted_data
            
        except HttpResponseError as e:
            logger.error("Azure API error", error=str(e), status_code=e.status_code)
            raise
        except Exception as e:
            logger.error("Failed to extract text from PDF", error=str(e))
            raise
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    def extract_text_from_bytes(self, pdf_bytes: bytes) -> Dict[str, Any]:
        """
        Extract text from PDF bytes.
        
        Args:
            pdf_bytes: PDF file as bytes
            
        Returns:
            Dictionary containing extracted text and structure
        """
        logger.info("Extracting text from PDF bytes")
        
        try:
            poller = self.client.begin_analyze_document(
                "prebuilt-layout",
                document=pdf_bytes
            )
            
            result = poller.result()
            extracted_data = self._process_extraction_result(result)
            
            logger.info("Text extraction from bytes completed")
            return extracted_data
            
        except Exception as e:
            logger.error("Failed to extract text from bytes", error=str(e))
            raise
    
    def _process_extraction_result(self, result) -> Dict[str, Any]:
        """
        Process the raw extraction result from Azure.
        
        Args:
            result: Azure Document Intelligence result object
            
        Returns:
            Structured extraction data
        """
        extracted_data = {
            "raw_text": result.content,
            "pages": [],
            "sections": [],
            "tables": [],
            "key_value_pairs": [],
            "metadata": {
                "page_count": len(result.pages),
                "has_tables": bool(result.tables),
                "language": self._get_detected_language(result)
            }
        }
        
        # Process pages and identify sections
        current_section = None
        section_content = []
        
        for page in result.pages:
            page_data = {
                "page_number": page.page_number,
                "width": page.width,
                "height": page.height,
                "lines": [],
                "words": []
            }
            
            # Extract lines
            for line in page.lines:
                line_text = line.content
                page_data["lines"].append({
                    "text": line_text,
                    "bounding_box": line.polygon if hasattr(line, 'polygon') else None
                })
                
                # Detect section headers
                if self._is_section_header(line_text):
                    # Save previous section
                    if current_section:
                        extracted_data["sections"].append({
                            "title": current_section,
                            "content": "\n".join(section_content),
                            "page": page.page_number
                        })
                    
                    current_section = line_text.strip()
                    section_content = []
                elif current_section:
                    section_content.append(line_text)
            
            # Extract words for detailed analysis if needed
            for word in page.words:
                page_data["words"].append({
                    "text": word.content,
                    "confidence": word.confidence if hasattr(word, 'confidence') else None
                })
            
            extracted_data["pages"].append(page_data)
        
        # Save last section
        if current_section:
            extracted_data["sections"].append({
                "title": current_section,
                "content": "\n".join(section_content),
                "page": extracted_data["pages"][-1]["page_number"] if extracted_data["pages"] else 1
            })
        
        # Process tables
        for table in result.tables:
            table_data = self._process_table(table)
            extracted_data["tables"].append(table_data)
        
        # Process key-value pairs if available
        if hasattr(result, 'key_value_pairs') and result.key_value_pairs:
            for kv_pair in result.key_value_pairs:
                if kv_pair.key and kv_pair.value:
                    extracted_data["key_value_pairs"].append({
                        "key": kv_pair.key.content,
                        "value": kv_pair.value.content,
                        "confidence": kv_pair.confidence
                    })
        
        return extracted_data
    
    def _is_section_header(self, text: str) -> bool:
        """
        Determine if a line of text is likely a section header.
        
        Args:
            text: Line of text to check
            
        Returns:
            True if likely a section header
        """
        # Common resume section headers
        section_patterns = [
            'EXPERIENCE', 'WORK EXPERIENCE', 'PROFESSIONAL EXPERIENCE', 'EMPLOYMENT',
            'EDUCATION', 'ACADEMIC', 'QUALIFICATIONS',
            'SKILLS', 'TECHNICAL SKILLS', 'COMPETENCIES', 'EXPERTISE',
            'PROJECTS', 'PERSONAL PROJECTS', 'PORTFOLIO',
            'CERTIFICATIONS', 'CERTIFICATES', 'LICENSES',
            'SUMMARY', 'OBJECTIVE', 'PROFILE', 'ABOUT',
            'PUBLICATIONS', 'RESEARCH', 'PAPERS',
            'AWARDS', 'HONORS', 'ACHIEVEMENTS',
            'LANGUAGES', 'REFERENCES', 'INTERESTS', 'HOBBIES'
        ]
        
        text_upper = text.strip().upper()
        
        # Check if text matches common patterns
        for pattern in section_patterns:
            if text_upper.startswith(pattern):
                return True
        
        # Check for other indicators (all caps, short length, ends with colon)
        if len(text.strip()) < 30 and text.isupper():
            return True
        
        if text.strip().endswith(':') and len(text.strip()) < 30:
            return True
        
        return False
    
    def _process_table(self, table) -> Dict[str, Any]:
        """
        Process a table from the extraction result.
        
        Args:
            table: Table object from Azure result
            
        Returns:
            Structured table data
        """
        table_data = {
            "row_count": table.row_count,
            "column_count": table.column_count,
            "cells": [],
            "data": []
        }
        
        # Create a 2D array for the table
        rows = []
        for _ in range(table.row_count):
            rows.append([''] * table.column_count)
        
        # Fill the table
        for cell in table.cells:
            rows[cell.row_index][cell.column_index] = cell.content
            table_data["cells"].append({
                "row": cell.row_index,
                "column": cell.column_index,
                "content": cell.content,
                "is_header": cell.kind == "columnHeader" if hasattr(cell, 'kind') else False
            })
        
        table_data["data"] = rows
        return table_data
    
    def _get_detected_language(self, result) -> Optional[str]:
        """
        Get detected language from the result.
        
        Args:
            result: Azure extraction result
            
        Returns:
            Detected language code or None
        """
        if hasattr(result, 'languages') and result.languages:
            return result.languages[0].locale
        return None
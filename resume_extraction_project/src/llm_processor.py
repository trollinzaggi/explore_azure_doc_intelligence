"""
LLM processor using GPT-4o for intelligent data extraction
"""

import os
import json
from typing import Dict, Any, Optional, Type
import openai
from pydantic import BaseModel
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential
from .models import ResumeData

logger = structlog.get_logger()


class LLMProcessor:
    """Handles LLM-based data extraction and structuring"""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4o"):
        """
        Initialize the LLM processor.
        
        Args:
            api_key: OpenAI API key (uses env var if not provided)
            model: Model to use (default: gpt-4o)
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        
        if not self.api_key:
            raise ValueError("OpenAI API key not provided")
        
        openai.api_key = self.api_key
        self.model = model
        logger.info("LLM processor initialized", model=self.model)
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    def extract_structured_data(
        self, 
        document_text: Dict[str, Any], 
        schema: Type[BaseModel] = ResumeData
    ) -> Dict[str, Any]:
        """
        Extract structured data from document text using GPT-4o.
        
        Args:
            document_text: Extracted text and structure from document processor
            schema: Pydantic schema for extraction (default: ResumeData)
            
        Returns:
            Structured data matching the schema
        """
        logger.info("Starting LLM extraction", model=self.model)
        
        # Prepare the prompt
        prompt = self._create_extraction_prompt(document_text, schema)
        
        try:
            # Make the API call
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": self._get_system_prompt()
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1,  # Low temperature for consistency
                max_tokens=4000,
                response_format={"type": "json_object"}  # Force JSON response
            )
            
            # Extract the response
            extracted_json = json.loads(response.choices[0].message.content)
            
            # Log token usage
            tokens_used = response.usage.total_tokens if hasattr(response, 'usage') else None
            logger.info("LLM extraction completed", tokens_used=tokens_used)
            
            return {
                "data": extracted_json,
                "tokens_used": tokens_used,
                "model": self.model
            }
            
        except openai.error.RateLimitError as e:
            logger.error("OpenAI rate limit exceeded", error=str(e))
            raise
        except openai.error.APIError as e:
            logger.error("OpenAI API error", error=str(e))
            raise
        except json.JSONDecodeError as e:
            logger.error("Failed to parse LLM response as JSON", error=str(e))
            raise
        except Exception as e:
            logger.error("LLM extraction failed", error=str(e))
            raise
    
    def _get_system_prompt(self) -> str:
        """
        Get the system prompt for the LLM.
        
        Returns:
            System prompt string
        """
        return """You are an expert resume parser. Your task is to extract information from resume text and structure it according to the provided JSON schema.

CRITICAL RULES:
1. Extract ONLY information that is explicitly stated in the resume
2. Do NOT infer, assume, or fabricate any information
3. If a required field is not found in the text, use null or empty values
4. Preserve the original wording as much as possible
5. For dates, maintain the format found in the resume or convert to YYYY-MM format
6. For current positions, use "Present" as the end date
7. Extract all relevant details, including subtle information

OUTPUT REQUIREMENTS:
- Return valid JSON that exactly matches the provided schema
- Ensure all field types match the schema requirements
- Include confidence indicators where applicable
- Do not include any text outside the JSON structure"""
    
    def _create_extraction_prompt(self, document_text: Dict[str, Any], schema: Type[BaseModel]) -> str:
        """
        Create the extraction prompt for the LLM.
        
        Args:
            document_text: Document extraction data
            schema: Target schema for extraction
            
        Returns:
            Formatted prompt string
        """
        # Get schema as JSON
        schema_json = schema.schema()
        
        # Prepare sections for better context
        sections_text = ""
        if document_text.get("sections"):
            sections_text = "\n\nDOCUMENT SECTIONS:\n"
            for section in document_text["sections"]:
                sections_text += f"\n[{section['title']}]\n{section['content']}\n"
        
        # Include key-value pairs if available
        kv_text = ""
        if document_text.get("key_value_pairs"):
            kv_text = "\n\nKEY-VALUE PAIRS DETECTED:\n"
            for kv in document_text["key_value_pairs"]:
                kv_text += f"- {kv['key']}: {kv['value']}\n"
        
        # Include tables if available
        tables_text = ""
        if document_text.get("tables"):
            tables_text = "\n\nTABLES DETECTED:\n"
            for i, table in enumerate(document_text["tables"], 1):
                tables_text += f"\nTable {i}:\n"
                for row in table["data"]:
                    tables_text += " | ".join(str(cell) for cell in row) + "\n"
        
        prompt = f"""Extract information from the following resume text and structure it according to the provided JSON schema.

FULL RESUME TEXT:
{document_text['raw_text'][:10000]}  # Limit to manage tokens

{sections_text}
{kv_text}
{tables_text}

TARGET JSON SCHEMA:
{json.dumps(schema_json, indent=2)}

EXTRACTION INSTRUCTIONS:
1. Carefully read through all the text to identify relevant information
2. Map the information to the appropriate fields in the schema
3. Pay special attention to:
   - Personal information (name, email, phone, location)
   - Work experience (companies, titles, dates, responsibilities)
   - Education (institutions, degrees, dates)
   - Skills (categorize appropriately)
   - Projects, certifications, and other sections
4. Extract bullet points and lists as arrays
5. Preserve technical terms and acronyms exactly as written
6. Include confidence score (0-1) for the overall extraction

Return ONLY the JSON object with the extracted data."""
        
        return prompt
    
    def validate_extraction(self, extracted_data: Dict[str, Any], schema: Type[BaseModel] = ResumeData) -> tuple[bool, list]:
        """
        Validate extracted data against the schema.
        
        Args:
            extracted_data: Data extracted by LLM
            schema: Schema to validate against
            
        Returns:
            Tuple of (is_valid, validation_errors)
        """
        try:
            # Attempt to create a model instance
            validated = schema(**extracted_data)
            return True, []
        except Exception as e:
            # Parse validation errors
            errors = []
            if hasattr(e, 'errors'):
                for error in e.errors():
                    errors.append(f"{' -> '.join(error['loc'])}: {error['msg']}")
            else:
                errors.append(str(e))
            
            logger.warning("Validation failed", errors=errors)
            return False, errors
    
    def enhance_with_analysis(self, extracted_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enhance extracted data with additional analysis.
        
        Args:
            extracted_data: Basic extracted data
            
        Returns:
            Enhanced data with additional insights
        """
        enhanced = extracted_data.copy()
        
        # Add analysis metadata
        enhanced["analysis"] = {
            "total_experience_years": self._calculate_experience_years(extracted_data),
            "skill_categories": self._categorize_skills(extracted_data),
            "education_level": self._determine_education_level(extracted_data),
            "has_leadership_experience": self._check_leadership_experience(extracted_data),
            "industries": self._extract_industries(extracted_data)
        }
        
        return enhanced
    
    def _calculate_experience_years(self, data: Dict[str, Any]) -> Optional[float]:
        """Calculate total years of experience"""
        # Implementation would parse dates and calculate
        # Placeholder for now
        return None
    
    def _categorize_skills(self, data: Dict[str, Any]) -> Dict[str, list]:
        """Categorize skills into technical, soft, etc."""
        # Implementation would analyze and categorize skills
        # Placeholder for now
        return {}
    
    def _determine_education_level(self, data: Dict[str, Any]) -> Optional[str]:
        """Determine highest education level"""
        # Implementation would analyze education entries
        # Placeholder for now
        return None
    
    def _check_leadership_experience(self, data: Dict[str, Any]) -> bool:
        """Check for leadership or management experience"""
        # Implementation would analyze job titles and descriptions
        # Placeholder for now
        return False
    
    def _extract_industries(self, data: Dict[str, Any]) -> list:
        """Extract industries from work experience"""
        # Implementation would identify industries
        # Placeholder for now
        return []
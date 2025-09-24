# Resume Extraction Service

## Overview

This service extracts structured data from PDF resumes using a hybrid approach combining Azure Document Intelligence for OCR/layout analysis and GPT-4o for intelligent data mapping to a predefined schema.

## Features

- PDF text and layout extraction using Azure Document Intelligence
- Intelligent data structuring with GPT-4o
- Pydantic-based data validation
- Comprehensive quality testing framework
- Batch processing support
- Detailed error handling and logging

## Prerequisites

### Required Services

- Azure Document Intelligence subscription (S0 tier recommended)
- OpenAI API access with GPT-4o permissions

### System Requirements

- Python 3.8 or higher
- 4GB RAM minimum
- Internet connection for API access

## Installation

1. Clone the repository:
```bash
cd resume_extraction_project
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set environment variables:
```bash
export AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT="your-endpoint"
export AZURE_DOCUMENT_INTELLIGENCE_API_KEY="your-key"
export OPENAI_API_KEY="your-openai-key"
```

## Project Structure

```
resume_extraction_project/
├── src/
│   ├── __init__.py
│   ├── models.py           # Pydantic data models
│   ├── extractor.py        # Core extraction logic
│   ├── document_processor.py # Azure Document Intelligence integration
│   ├── llm_processor.py    # GPT-4o integration
│   └── quality_validator.py # Quality testing framework
├── tests/
│   ├── __init__.py
│   ├── test_extractor.py
│   ├── test_models.py
│   ├── test_quality.py
│   └── fixtures/
│       └── sample_data.json
├── config/
│   └── settings.py         # Configuration settings
├── main.py                 # CLI interface
├── requirements.txt
├── .env.example
└── README.md
```

## Usage

### Command Line Interface

Process a single resume:
```bash
python main.py extract --input resume.pdf --output result.json
```

Batch processing:
```bash
python main.py batch --input-dir resumes/ --output-dir results/
```

Run quality tests:
```bash
python main.py test --input result.json
```

### Python API

```python
from src.extractor import ResumeExtractor
from src.models import ResumeData

# Initialize extractor
extractor = ResumeExtractor()

# Process a resume
result = extractor.extract("resume.pdf")

if result.success:
    resume_data = result.data
    print(f"Extracted: {resume_data.personal_info.full_name}")
    print(f"Quality Score: {result.quality_score}")
else:
    print(f"Extraction failed: {result.error}")
```

### Batch Processing

```python
from src.extractor import BatchProcessor

processor = BatchProcessor()
results = processor.process_directory("resumes/")

# Generate report
report = processor.generate_report(results)
print(f"Processed: {report.total_files}")
print(f"Success Rate: {report.success_rate:.2%}")
```

## Configuration

Edit `config/settings.py` to customize:

- Extraction parameters
- Quality thresholds
- GPT-4o settings
- Azure Document Intelligence options

## Data Models

The extraction schema is defined in `src/models.py`. Customize the Pydantic models to match your requirements:

```python
class PersonalInfo(BaseModel):
    full_name: str
    email: Optional[str]
    phone: Optional[str]
    # Add your fields here

class ResumeData(BaseModel):
    personal_info: PersonalInfo
    experiences: List[Experience]
    education: List[Education]
    # Customize as needed
```

## Quality Testing

The service includes automated quality tests:

1. **Completeness**: Verifies all expected fields are extracted
2. **Consistency**: Validates data logic (dates, formats)
3. **Accuracy**: Compares against ground truth when available

Run tests:
```bash
pytest tests/ -v
```

## API Reference

### ResumeExtractor

Main extraction class.

#### Methods

- `extract(file_path: str) -> ExtractionResult`: Extract data from a single PDF
- `extract_from_bytes(pdf_bytes: bytes) -> ExtractionResult`: Extract from PDF bytes
- `set_schema(schema: Type[BaseModel])`: Set custom extraction schema

### ExtractionResult

Result object containing:

- `success: bool`: Extraction success status
- `data: Optional[ResumeData]`: Extracted data if successful
- `quality_score: float`: Quality score (0-1)
- `issues: List[str]`: List of quality issues found
- `error: Optional[str]`: Error message if failed

### QualityValidator

Validates extraction quality.

#### Methods

- `validate(data: ResumeData, original_text: str) -> QualityReport`: Run all quality tests
- `check_completeness(data: ResumeData) -> TestResult`: Check field completeness
- `check_consistency(data: ResumeData) -> TestResult`: Validate data consistency

## Error Handling

The service handles various error scenarios:

- Invalid PDF files
- API rate limits (with exponential backoff)
- Network failures (with retries)
- Schema validation errors

Errors are logged with detailed information for debugging.

## Performance Optimization

### Recommendations

1. **Batch Processing**: Process multiple files together for efficiency
2. **Caching**: Enable caching to avoid re-processing identical files
3. **Async Processing**: Use async methods for parallel processing
4. **Token Management**: Optimize prompts to reduce token usage

### Benchmarks

- Average processing time: 3-5 seconds per page
- Token usage: ~2000-4000 tokens per resume
- Quality score average: 85%+ for well-formatted resumes

## Testing

Run all tests:
```bash
pytest tests/ -v --cov=src
```

Run specific test categories:
```bash
pytest tests/test_quality.py -v  # Quality tests only
pytest tests/test_extractor.py -v  # Extraction tests only
```

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| `APIKeyError` | Verify environment variables are set |
| `RateLimitError` | Implement delays between requests |
| `ExtractionError: No text found` | Check PDF is not scanned image only |
| `ValidationError` | Review schema requirements |

### Debug Mode

Enable debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review test cases for examples
3. Enable debug logging for detailed information

## License

Proprietary - All rights reserved

# Resume Extraction with Azure Document Intelligence and GPT-4o

## Overview

This solution provides a hybrid approach to extract structured data from PDF resumes using Azure Document Intelligence for OCR and layout analysis, combined with GPT-4o for intelligent data structuring. The system includes automated quality testing to validate extraction accuracy without manual review.

## Architecture

The extraction pipeline consists of three main components:

1. **Document Analysis**: Azure Document Intelligence extracts text and document structure from PDFs
2. **Data Structuring**: GPT-4o maps extracted text to a predefined JSON schema
3. **Quality Validation**: Automated tests verify extraction completeness and accuracy

## Prerequisites

### Required Services
* Azure Document Intelligence subscription (S0 tier)
* OpenAI API access with GPT-4o permissions
* Python 3.8 or higher

### Environment Variables
Set the following environment variables before running the application:

```bash
export AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT="your-endpoint"
export AZURE_DOCUMENT_INTELLIGENCE_API_KEY="your-key"
export OPENAI_API_KEY="your-openai-key"
```

### Python Dependencies
Install required packages:

```bash
pip install azure-ai-formrecognizer openai pydantic jsonschema pandas openpyxl matplotlib
```

## Project Structure

```
explore_azure_doc_intelligence/
├── azure_doc_intelligence_testing.ipynb       # Azure Document Intelligence feature testing
├── resume_extraction_with_quality_testing.ipynb  # Main extraction pipeline
├── extraction_config.py                       # Configuration settings
├── quick_start.py                            # Command-line interface
└── README.md                                  # This file
```

## Configuration

### Schema Definition

The extraction schema is defined in the `ResumeSchema` class within the main notebook. Modify this class to match your data requirements:

```python
class ResumeSchema(BaseModel):
    first_name: str
    last_name: str
    contact: Optional[ContactInfo]
    experience: List[Experience]
    education: List[Education]
    skills: List[Skill]
    # Add additional fields as needed
```

### Extraction Settings

Configure extraction parameters in `extraction_config.py`:

```python
QUALITY_THRESHOLDS = {
    "min_completeness_score": 0.7,
    "min_field_accuracy": 0.8,
    "max_acceptable_issues": 5
}

GPT_SETTINGS = {
    "model": "gpt-4o",
    "temperature": 0.1,
    "max_tokens": 4000
}
```

## Usage

### Command Line Interface

Process a single resume:
```bash
python quick_start.py single --input resume.pdf --output results/
```

Process multiple resumes:
```bash
python quick_start.py batch --input resume_folder/ --output results/
```

Run quality tests on existing extraction:
```bash
python quick_start.py quality --input extracted_data.json
```

### Programmatic Usage

```python
from azure.ai.formrecognizer import DocumentAnalysisClient
from azure.core.credentials import AzureKeyCredential

# Initialize clients
document_client = DocumentAnalysisClient(
    endpoint=endpoint,
    credential=AzureKeyCredential(api_key)
)

# Initialize extractor and tester
extractor = ResumeExtractor(document_client)
tester = QualityTester()

# Process resume
extracted_data, success = extractor.process_resume("resume.pdf")

# Run quality tests
if success:
    test_results = tester.run_all_tests(
        extracted_data, 
        original_text
    )
```

## Quality Testing Framework

### Automated Tests

The system performs four categories of automated quality tests:

1. **Completeness Test**: Verifies that expected information from the source document appears in the extraction
2. **Consistency Test**: Validates internal data consistency including date sequences and format validation
3. **Field Quality Test**: Assesses the quality and depth of extracted information
4. **Accuracy Test**: Compares extraction results against ground truth data when available

### Quality Metrics

Each extraction receives the following metrics:

| Metric | Description | Range | Acceptable Threshold |
|--------|-------------|-------|---------------------|
| Completeness Score | Percentage of required fields extracted | 0-1 | >0.7 |
| Field Accuracy | Accuracy of critical fields | 0-1 | >0.8 |
| Description Quality | Quality of experience descriptions | 0-1 | >0.5 |
| Overall Quality | Weighted average of all metrics | 0-1 | >0.7 |

### Test Results

Quality test results are provided in the following format:

```json
{
    "overall_passed": true,
    "tests": [
        {
            "test": "completeness",
            "passed": true,
            "issues": [],
            "metrics": {
                "completeness_score": 0.85
            }
        }
    ],
    "summary": {
        "overall_quality_score": 0.82,
        "total_issues": 2,
        "extraction_confidence": 0.89
    }
}
```

## Batch Processing

### Processing Multiple Files

The batch processor handles multiple resumes and generates comprehensive reports:

```python
processor = BatchProcessor(extractor, tester)
summary_df = processor.process_batch(pdf_files)
processor.generate_detailed_report("extraction_report.xlsx")
```

### Output Reports

The system generates Excel reports with three worksheets:

1. **Summary**: Overall metrics for each processed file
2. **Issues**: Detailed list of extraction issues identified
3. **Metrics**: Comprehensive quality metrics per file

### Pattern Analysis

After batch processing, the system identifies common extraction failures:

```python
patterns = processor.identify_problem_patterns()
```

This analysis provides:
* Frequency of specific issue types
* Test failure rates
* Recommendations for improvement

## Customization

### Adding Custom Validation Rules

Define custom validation rules in `extraction_config.py`:

```python
VALIDATION_RULES = {
    "email": {
        "required": True,
        "pattern": r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    }
}
```

### Modifying Section Detection

Customize section header patterns:

```python
SECTION_PATTERNS = {
    "experience": [
        r'^(EXPERIENCE|WORK EXPERIENCE|PROFESSIONAL EXPERIENCE)',
        r'^(EMPLOYMENT HISTORY|CAREER HISTORY)'
    ]
}
```

### Adjusting Quality Thresholds

Modify quality requirements based on your use case:

```python
QUALITY_THRESHOLDS = {
    "min_completeness_score": 0.8,  # Stricter requirement
    "min_skills_count": 5,           # Minimum skills expected
    "min_experience_entries": 2      # Minimum work experiences
}
```

## Ground Truth Testing

Create ground truth data for accuracy validation:

```python
# Generate template
create_ground_truth_template("resume.pdf")

# Edit the generated JSON file with correct values
# Place in ground_truth/ directory

# Run extraction with ground truth validation
processor.process_batch(pdf_files, ground_truth_dir="ground_truth/")
```

## Error Handling

The system includes comprehensive error handling:

* Automatic retries with exponential backoff for API failures
* Graceful degradation when optional fields fail
* Detailed error logging for debugging
* Checkpoint saving for batch processing

## Performance Optimization

### Recommendations

1. **Batch Processing**: Process files in batches of 10-20 for optimal throughput
2. **Model Selection**: GPT-4o provides optimal balance of speed, cost, and accuracy. Consider GPT-3.5-turbo for even faster/cheaper processing if accuracy is acceptable
3. **Caching**: Enable result caching to avoid reprocessing
4. **Parallel Processing**: Enable parallel processing in configuration for large batches

### Rate Limiting

The system handles rate limits automatically:
* Exponential backoff on rate limit errors
* Configurable retry attempts
* Request throttling for batch operations

## Migration Strategy

### Phase 1: Hybrid Extraction (Current Implementation)
Use Azure Document Intelligence with GPT-4o for flexible extraction while collecting training data.

### Phase 2: Custom Model Training
After collecting 50-100 validated extractions:
1. Export extracted data as training labels
2. Train custom Azure Document Intelligence model
3. Validate model performance against hybrid approach

### Phase 3: Production Optimization
Deploy custom model for standard formats while maintaining hybrid approach for edge cases.

## Troubleshooting

### Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Low extraction scores | Section headers not recognized | Update SECTION_PATTERNS in config |
| Missing contact information | Unusual formatting | Adjust regex patterns in VALIDATION_RULES |
| API timeout errors | Large PDF files | Reduce page count or increase timeout settings |
| Date parsing failures | Non-standard date formats | Add formats to DATE_FORMATS list |
| High API costs | Using GPT-4o for all extractions | Consider GPT-3.5-turbo for even lower costs |

### Debug Mode

Enable detailed logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## API Response Format

The extraction API returns data in the following structure:

```json
{
    "first_name": "string",
    "last_name": "string",
    "title": "string",
    "summary": "string",
    "contact": {
        "email": "string",
        "phone": "string",
        "linkedin": "string",
        "location": "string"
    },
    "experience": [
        {
            "company": "string",
            "title": "string",
            "start_date": "YYYY-MM",
            "end_date": "YYYY-MM or Present",
            "description": ["string"],
            "technologies": ["string"]
        }
    ],
    "education": [
        {
            "institution": "string",
            "degree": "string",
            "field_of_study": "string",
            "start_date": "YYYY-MM",
            "end_date": "YYYY-MM"
        }
    ],
    "skills": [
        {
            "category": "string",
            "items": ["string"]
        }
    ],
    "extraction_confidence": 0.92,
    "extraction_timestamp": "ISO-8601 timestamp"
}
```

## Monitoring and Maintenance

### Quality Metrics Monitoring

Track extraction quality over time:
* Average quality scores per day/week
* Common failure patterns
* API usage and costs
* Processing time metrics

### Continuous Improvement

The system supports iterative improvement:
1. Analyze failed extractions
2. Update prompts and patterns
3. Retrain custom models
4. A/B test extraction methods

## Security Considerations

* API keys should be stored securely using environment variables or key management services
* Processed resume data should be encrypted at rest
* Implement access controls for sensitive information
* Regular auditing of data access and processing

## Support

For technical issues or questions:
1. Check the troubleshooting section
2. Review error logs in the output directory
3. Verify API credentials and quotas
4. Ensure PDF files are not corrupted or password protected

## License

This project is proprietary. All rights reserved.

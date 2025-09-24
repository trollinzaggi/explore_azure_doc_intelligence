# Resume Extraction Streamlit Application

## Overview

A professional web application for extracting structured data from PDF resumes using Azure Document Intelligence and GPT-4o. The application provides a clean, minimal interface for uploading resumes and viewing extracted data with quality metrics.

## Features

### Core Functionality
- PDF resume upload and processing
- Real-time extraction with progress indicators
- Structured data display organized by sections
- Quality score and validation metrics
- Export results as JSON
- Extraction history tracking

### User Interface
- Clean, professional design with black text on white background
- Minimal styling with clear visual hierarchy
- Organized tabbed interface for different data sections
- Responsive layout that works on different screen sizes

### Data Sections
- Personal Information (name, contact, location)
- Professional Summary
- Work Experience with responsibilities and technologies
- Education with degrees and honors
- Skills organized by category
- Projects and Certifications
- Quality Analysis Report

## Installation

### Prerequisites
- Python 3.8 or higher
- Azure Document Intelligence subscription
- OpenAI API access with GPT-4o

### Setup Steps

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set environment variables:
```bash
export AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT="your-endpoint"
export AZURE_DOCUMENT_INTELLIGENCE_API_KEY="your-key"
export OPENAI_API_KEY="your-openai-key"
```

3. Run the application:
```bash
streamlit run streamlit_app.py
```

The application will open in your default browser at `http://localhost:8501`

## Usage

### Uploading a Resume

1. Open the application in your browser
2. Verify API credentials are configured (check sidebar)
3. Click "Browse files" or drag and drop a PDF resume
4. Click "Extract Resume Data" to begin processing
5. Wait for extraction to complete (typically 5-10 seconds)

### Viewing Results

The extracted data is displayed in organized tabs:

- **Overview**: Personal information and professional summary
- **Experience**: Work history with roles, companies, and responsibilities
- **Education**: Academic background with degrees and institutions
- **Skills**: Technical and professional skills by category
- **Quality Report**: Extraction quality metrics and validation issues
- **Raw Data**: Complete JSON structure of extracted data

### Exporting Data

Two export options are available:

1. **Download as JSON**: Complete extracted resume data
2. **Download Quality Report**: Quality metrics and validation issues

### Quality Metrics

The application evaluates extraction quality based on:

- **Completeness**: Whether all expected fields were extracted
- **Consistency**: Internal data consistency (dates, formats)
- **Accuracy**: Alignment with original document text
- **Format Quality**: Proper formatting of dates, emails, phones

Quality scores are categorized as:
- Excellent: 85% or higher
- Good: 70-84%
- Fair: 50-69%
- Poor: Below 50%

## Configuration Options

### Sidebar Settings

- **Show Raw JSON**: Display raw JSON data in the interface
- **Show Quality Details**: Display detailed quality analysis
- **Auto-download Results**: Automatically download after extraction
- **Clear History**: Reset extraction history

### Customization

To customize the extraction schema, modify `src/models.py`:

```python
class PersonalInfo(BaseModel):
    full_name: str
    email: Optional[str]
    # Add custom fields here
```

To adjust quality thresholds, edit `config/settings.py`:

```python
QUALITY_SETTINGS = {
    "min_completeness_score": 0.7,
    "min_consistency_score": 0.8
}
```

## Architecture

The Streamlit application integrates with the extraction pipeline:

```
User Interface (Streamlit)
    ↓
Resume Upload
    ↓
Document Processor (Azure Document Intelligence)
    ↓
LLM Processor (GPT-4o)
    ↓
Quality Validator
    ↓
Display Results
```

## Performance

Typical extraction times:
- 1-page resume: 3-5 seconds
- 2-page resume: 5-8 seconds
- 3+ page resume: 8-12 seconds

Token usage:
- Average: 2,000-4,000 tokens per resume
- Complex resumes: Up to 6,000 tokens

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| "API credentials not configured" | Set environment variables before running |
| "Extraction failed" | Check PDF is readable and not corrupted |
| "Quality score low" | Review validation issues in Quality Report |
| "Timeout error" | Large PDF may exceed processing limits |

### Debug Mode

Enable debug output by setting:
```bash
export STREAMLIT_LOG_LEVEL=debug
```

## Security Considerations

- API keys are read from environment variables only
- Uploaded files are processed in memory and immediately deleted
- No data is permanently stored unless explicitly exported
- All processing happens server-side

## Browser Compatibility

Tested and supported on:
- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Deployment

### Local Deployment

Run directly on your machine:
```bash
streamlit run streamlit_app.py --server.port 8501
```

### Server Deployment

For production deployment:

1. Use a process manager like PM2:
```bash
pm2 start streamlit_app.py --interpreter python3 -- run streamlit_app.py
```

2. Configure reverse proxy (nginx example):
```nginx
location /resume-extraction {
    proxy_pass http://localhost:8501;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
}
```

### Docker Deployment

Create a Dockerfile:
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
EXPOSE 8501
CMD ["streamlit", "run", "streamlit_app.py"]
```

Build and run:
```bash
docker build -t resume-extraction .
docker run -p 8501:8501 --env-file .env resume-extraction
```

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review extraction logs in the terminal
3. Verify API credentials and quotas
4. Ensure PDF files are standard format (not scanned images)
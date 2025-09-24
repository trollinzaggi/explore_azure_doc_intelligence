#!/usr/bin/env python3
"""
Quick Start Script for Resume Extraction Pipeline
Run this to test the extraction on sample resumes
"""

import os
import sys
import json
import argparse
from pathlib import Path
from typing import Dict, List
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def check_environment():
    """Check if all required environment variables are set"""
    required_vars = [
        "AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT",
        "AZURE_DOCUMENT_INTELLIGENCE_API_KEY",
        "OPENAI_API_KEY"
    ]
    
    missing = []
    for var in required_vars:
        if not os.getenv(var):
            missing.append(var)
    
    if missing:
        logger.error(f"Missing environment variables: {', '.join(missing)}")
        logger.info("Please set them using:")
        for var in missing:
            logger.info(f"  export {var}='your-value-here'")
        return False
    
    logger.info("✅ All environment variables are set")
    return True

def create_sample_resumes():
    """Create sample resume PDFs for testing (requires additional libraries)"""
    logger.info("Creating sample resumes for testing...")
    
    # This would require reportlab or similar library
    # For now, we'll create a list of public sample resume URLs
    
    sample_urls = [
        # Add public sample resume URLs here
        # These are placeholders - replace with actual URLs
    ]
    
    samples_file = "sample_resumes.json"
    with open(samples_file, 'w') as f:
        json.dump({
            "urls": sample_urls,
            "note": "Replace these with actual resume URLs or local file paths"
        }, f, indent=2)
    
    logger.info(f"Sample URLs saved to {samples_file}")
    return samples_file

def run_single_extraction(pdf_path: str, output_dir: str = "output"):
    """Run extraction on a single PDF"""
    logger.info(f"Processing: {pdf_path}")
    
    # Create output directory
    Path(output_dir).mkdir(exist_ok=True)
    
    # Import extraction modules
    try:
        from azure.ai.formrecognizer import DocumentAnalysisClient
        from azure.core.credentials import AzureKeyCredential
        import openai
    except ImportError as e:
        logger.error(f"Missing dependency: {e}")
        logger.info("Please install required packages:")
        logger.info("  pip install azure-ai-formrecognizer openai pydantic pandas")
        return None
    
    # Setup clients
    endpoint = os.getenv("AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT")
    api_key = os.getenv("AZURE_DOCUMENT_INTELLIGENCE_API_KEY")
    openai.api_key = os.getenv("OPENAI_API_KEY")
    
    document_client = DocumentAnalysisClient(
        endpoint=endpoint,
        credential=AzureKeyCredential(api_key)
    )
    
    # Simple extraction (simplified version)
    try:
        with open(pdf_path, "rb") as f:
            poller = document_client.begin_analyze_document(
                "prebuilt-layout",
                document=f
            )
        result = poller.result()
        
        # Extract text
        text_content = result.content
        
        # Use GPT to structure (simplified)
        prompt = f"""
        Extract the following information from this resume:
        - First Name
        - Last Name
        - Email
        - Phone
        - Current/Recent Job Title
        - Current/Recent Company
        - Years of Experience
        - Top 5 Skills
        
        Resume text:
        {text_content[:3000]}
        
        Return as JSON.
        """
        
        response = openai.ChatCompletion.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "You are a resume parser. Extract only factual information."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1
        )
        
        extracted_data = json.loads(response.choices[0].message.content)
        
        # Save results
        output_file = Path(output_dir) / f"{Path(pdf_path).stem}_extracted.json"
        with open(output_file, 'w') as f:
            json.dump(extracted_data, f, indent=2)
        
        logger.info(f"✅ Extraction completed: {output_file}")
        return extracted_data
        
    except Exception as e:
        logger.error(f"Extraction failed: {e}")
        return None

def run_quality_test(extracted_data: Dict, original_pdf: str):
    """Run basic quality tests on extracted data"""
    logger.info("Running quality tests...")
    
    issues = []
    
    # Check required fields
    required_fields = ['First Name', 'Last Name', 'Email']
    for field in required_fields:
        if not extracted_data.get(field):
            issues.append(f"Missing required field: {field}")
    
    # Validate email format
    import re
    email = extracted_data.get('Email', '')
    if email and not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
        issues.append(f"Invalid email format: {email}")
    
    # Check phone format
    phone = extracted_data.get('Phone', '')
    if phone and not re.match(r'[\d\s\-\(\)\+]+', phone):
        issues.append(f"Invalid phone format: {phone}")
    
    # Report results
    if issues:
        logger.warning(f"Quality issues found: {len(issues)}")
        for issue in issues:
            logger.warning(f"  - {issue}")
    else:
        logger.info("✅ All quality checks passed")
    
    return {
        "passed": len(issues) == 0,
        "issues": issues,
        "score": 1.0 - (len(issues) / 10)  # Simple scoring
    }

def generate_report(results: List[Dict], output_file: str = "extraction_report.json"):
    """Generate a summary report"""
    logger.info("Generating report...")
    
    summary = {
        "total_processed": len(results),
        "successful": sum(1 for r in results if r.get('success')),
        "failed": sum(1 for r in results if not r.get('success')),
        "average_quality_score": sum(r.get('quality_score', 0) for r in results) / len(results) if results else 0,
        "common_issues": {},
        "results": results
    }
    
    # Count common issues
    all_issues = []
    for r in results:
        if 'quality_test' in r:
            all_issues.extend(r['quality_test'].get('issues', []))
    
    for issue in all_issues:
        issue_type = issue.split(':')[0]
        summary['common_issues'][issue_type] = summary['common_issues'].get(issue_type, 0) + 1
    
    # Save report
    with open(output_file, 'w') as f:
        json.dump(summary, f, indent=2)
    
    logger.info(f"📊 Report saved to: {output_file}")
    
    # Print summary
    logger.info("\n" + "="*50)
    logger.info("EXTRACTION SUMMARY")
    logger.info("="*50)
    logger.info(f"Total Processed: {summary['total_processed']}")
    logger.info(f"Successful: {summary['successful']}")
    logger.info(f"Failed: {summary['failed']}")
    logger.info(f"Average Quality Score: {summary['average_quality_score']:.2%}")
    
    if summary['common_issues']:
        logger.info("\nCommon Issues:")
        for issue, count in summary['common_issues'].items():
            logger.info(f"  - {issue}: {count} occurrences")

def main():
    parser = argparse.ArgumentParser(description='Resume Extraction Pipeline')
    parser.add_argument('action', choices=['test', 'single', 'batch', 'quality'],
                       help='Action to perform')
    parser.add_argument('--input', '-i', help='Input PDF file or directory')
    parser.add_argument('--output', '-o', default='output', help='Output directory')
    parser.add_argument('--config', '-c', help='Config file path')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Check environment
    if not check_environment():
        sys.exit(1)
    
    if args.action == 'test':
        # Run a simple test
        logger.info("Running test extraction...")
        
        # Create a test PDF or use a sample
        test_pdf = args.input or "test_resume.pdf"
        
        if not os.path.exists(test_pdf):
            logger.warning(f"Test file {test_pdf} not found")
            logger.info("Please provide a PDF file using --input flag")
            sys.exit(1)
        
        # Run extraction
        extracted = run_single_extraction(test_pdf, args.output)
        
        if extracted:
            # Run quality test
            quality = run_quality_test(extracted, test_pdf)
            
            # Generate report
            generate_report([{
                "file": test_pdf,
                "success": True,
                "extracted_data": extracted,
                "quality_test": quality,
                "quality_score": quality['score']
            }])
        
    elif args.action == 'single':
        if not args.input:
            logger.error("Please provide input file using --input flag")
            sys.exit(1)
        
        extracted = run_single_extraction(args.input, args.output)
        if extracted:
            logger.info("Extraction completed successfully")
            print(json.dumps(extracted, indent=2))
    
    elif args.action == 'batch':
        if not args.input or not os.path.isdir(args.input):
            logger.error("Please provide input directory using --input flag")
            sys.exit(1)
        
        # Get all PDF files
        pdf_files = list(Path(args.input).glob("*.pdf"))
        logger.info(f"Found {len(pdf_files)} PDF files")
        
        results = []
        for pdf_file in pdf_files:
            extracted = run_single_extraction(str(pdf_file), args.output)
            quality = run_quality_test(extracted, str(pdf_file)) if extracted else None
            
            results.append({
                "file": str(pdf_file),
                "success": extracted is not None,
                "extracted_data": extracted,
                "quality_test": quality,
                "quality_score": quality['score'] if quality else 0
            })
        
        generate_report(results)
    
    elif args.action == 'quality':
        # Run quality tests on existing extractions
        if not args.input:
            logger.error("Please provide extracted JSON file using --input flag")
            sys.exit(1)
        
        with open(args.input, 'r') as f:
            extracted = json.load(f)
        
        quality = run_quality_test(extracted, "")
        logger.info(f"Quality Score: {quality['score']:.2%}")
        
        if quality['issues']:
            logger.info("\nIssues found:")
            for issue in quality['issues']:
                logger.info(f"  - {issue}")

if __name__ == "__main__":
    main()

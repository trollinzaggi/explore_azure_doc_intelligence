#!/usr/bin/env python3
"""
CLI interface for the resume extraction service
"""

import os
import sys
import json
import argparse
import logging
from pathlib import Path
from typing import Optional

# Add src to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src import ResumeExtractor, BatchProcessor
from config.settings import get_config
import structlog

# Configure logging
def setup_logging(level: str = "INFO"):
    """Setup structured logging"""
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.dev.ConsoleRenderer()
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )
    
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, level.upper())
    )

logger = structlog.get_logger()


def extract_single(args):
    """Extract data from a single resume"""
    if not os.path.exists(args.input):
        logger.error("Input file not found", file=args.input)
        return 1
    
    logger.info("Extracting resume", file=args.input)
    
    try:
        # Initialize extractor
        extractor = ResumeExtractor()
        
        # Extract data
        result = extractor.extract(args.input)
        
        if result.success:
            logger.info(
                "Extraction successful",
                quality_score=f"{result.quality_score:.2%}",
                issues=len(result.issues),
                processing_time=f"{result.processing_time:.2f}s"
            )
            
            # Save output
            if args.output:
                output_path = Path(args.output)
                output_path.parent.mkdir(parents=True, exist_ok=True)
                
                with open(output_path, "w") as f:
                    json.dump(result.data.dict(), f, indent=2, default=str)
                
                logger.info("Output saved", file=args.output)
            else:
                # Print to console
                print(json.dumps(result.data.dict(), indent=2, default=str))
            
            # Print quality report if requested
            if args.quality:
                print("\nQuality Report:")
                print(f"  Score: {result.quality_score:.2%}")
                print(f"  Issues: {len(result.issues)}")
                
                if result.issues:
                    print("\n  Issues Found:")
                    for issue in result.issues[:10]:
                        print(f"    - {issue}")
            
            return 0
        
        else:
            logger.error("Extraction failed", error=result.error)
            return 1
            
    except Exception as e:
        logger.error("Unexpected error", error=str(e))
        return 1


def batch_process(args):
    """Process multiple resumes in batch"""
    if not os.path.exists(args.input_dir):
        logger.error("Input directory not found", directory=args.input_dir)
        return 1
    
    logger.info("Starting batch processing", directory=args.input_dir)
    
    try:
        # Initialize processor
        processor = BatchProcessor()
        
        # Process directory
        results = processor.process_directory(
            args.input_dir,
            pattern=args.pattern,
            max_files=args.max_files
        )
        
        # Generate report
        report = processor.generate_report(results)
        
        # Print summary
        print("\nBatch Processing Summary:")
        print(f"  Total Files: {report['summary']['total_files']}")
        print(f"  Successful: {report['summary']['successful']}")
        print(f"  Failed: {report['summary']['failed']}")
        print(f"  Success Rate: {report['summary']['success_rate']:.2%}")
        print(f"  Average Quality: {report['summary']['average_quality_score']:.2%}")
        print(f"  Total Tokens: {report['summary']['total_tokens_used']}")
        
        # Quality distribution
        print("\nQuality Distribution:")
        for level, count in report['quality_distribution'].items():
            print(f"  {level.capitalize()}: {count}")
        
        # Common issues
        if report['common_issues']:
            print("\nMost Common Issues:")
            for issue, count in list(report['common_issues'].items())[:5]:
                print(f"  - {issue}: {count} occurrences")
        
        # Failed files
        if report['failed_files']:
            print("\nFailed Files:")
            for failed in report['failed_files']:
                print(f"  - {failed['file']}: {failed['error']}")
        
        # Save output
        if args.output_dir:
            output_path = Path(args.output_dir)
            output_path.mkdir(parents=True, exist_ok=True)
            
            # Save detailed report
            report_file = output_path / "batch_report.json"
            with open(report_file, "w") as f:
                json.dump(report, f, indent=2, default=str)
            
            logger.info("Report saved", file=str(report_file))
            
            # Save individual results
            for result in results:
                if result.get("success") and result.get("data"):
                    result_file = output_path / f"{Path(result['file']).stem}_extracted.json"
                    with open(result_file, "w") as f:
                        json.dump(result["data"], f, indent=2, default=str)
        
        return 0
        
    except Exception as e:
        logger.error("Batch processing failed", error=str(e))
        return 1


def test_quality(args):
    """Test extraction quality on a result file"""
    if not os.path.exists(args.input):
        logger.error("Input file not found", file=args.input)
        return 1
    
    logger.info("Testing extraction quality", file=args.input)
    
    try:
        # Load extracted data
        with open(args.input, "r") as f:
            data = json.load(f)
        
        # Initialize validator
        from src.quality_validator import QualityValidator
        from src.models import ResumeData
        
        validator = QualityValidator()
        
        # Validate data
        resume_data = ResumeData(**data)
        
        # Need original text for full validation
        # For now, do basic validation
        report = {
            "completeness": validator._check_completeness(resume_data, ""),
            "consistency": validator._check_consistency(resume_data),
            "formatting": validator._check_formatting(resume_data)
        }
        
        # Print report
        print("\nQuality Test Report:")
        
        for check_name, check_result in report.items():
            print(f"\n{check_name.upper()}:")
            print(f"  Score: {check_result['score']:.2%}")
            print(f"  Passed: {check_result['passed']}")
            
            if check_result['issues']:
                print("  Issues:")
                for issue in check_result['issues']:
                    print(f"    - {issue}")
        
        # Get suggestions
        suggestions = validator.get_improvement_suggestions(
            {"all_issues": sum([r['issues'] for r in report.values()], [])}
        )
        
        if suggestions:
            print("\nImprovement Suggestions:")
            for suggestion in suggestions:
                print(f"  - {suggestion}")
        
        return 0
        
    except Exception as e:
        logger.error("Quality testing failed", error=str(e))
        return 1


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Resume Extraction Service - Extract structured data from PDF resumes"
    )
    
    # Global arguments
    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Logging level"
    )
    
    # Subcommands
    subparsers = parser.add_subparsers(dest="command", help="Command to run")
    
    # Extract command
    extract_parser = subparsers.add_parser(
        "extract",
        help="Extract data from a single resume"
    )
    extract_parser.add_argument(
        "--input", "-i",
        required=True,
        help="Input PDF file"
    )
    extract_parser.add_argument(
        "--output", "-o",
        help="Output JSON file (prints to console if not specified)"
    )
    extract_parser.add_argument(
        "--quality", "-q",
        action="store_true",
        help="Show quality report"
    )
    
    # Batch command
    batch_parser = subparsers.add_parser(
        "batch",
        help="Process multiple resumes in batch"
    )
    batch_parser.add_argument(
        "--input-dir", "-i",
        required=True,
        help="Input directory containing PDFs"
    )
    batch_parser.add_argument(
        "--output-dir", "-o",
        help="Output directory for results"
    )
    batch_parser.add_argument(
        "--pattern", "-p",
        default="*.pdf",
        help="File pattern to match (default: *.pdf)"
    )
    batch_parser.add_argument(
        "--max-files", "-m",
        type=int,
        help="Maximum number of files to process"
    )
    
    # Test command
    test_parser = subparsers.add_parser(
        "test",
        help="Test extraction quality"
    )
    test_parser.add_argument(
        "--input", "-i",
        required=True,
        help="Input JSON file with extracted data"
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.log_level)
    
    # Execute command
    if args.command == "extract":
        return extract_single(args)
    elif args.command == "batch":
        return batch_process(args)
    elif args.command == "test":
        return test_quality(args)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
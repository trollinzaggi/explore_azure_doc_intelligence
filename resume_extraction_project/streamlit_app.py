"""
Streamlit application for resume extraction service
"""

import streamlit as st
import os
import sys
import json
import time
from pathlib import Path
import pandas as pd
from datetime import datetime
import tempfile

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import extraction components
from src import ResumeExtractor, ExtractionResult
from src.models import ResumeData
from config.settings import get_config

# Page configuration
st.set_page_config(
    page_title="Resume Extraction Service",
    page_layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
    <style>
    /* Main container */
    .main {
        background-color: #ffffff;
        padding: 2rem;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #000000;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
        font-weight: 500;
    }
    
    /* Text */
    p, div, span, label {
        color: #000000;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
    }
    
    /* Buttons */
    .stButton > button {
        background-color: #ffffff;
        color: #000000;
        border: 1px solid #000000;
        border-radius: 4px;
        padding: 0.5rem 1rem;
        font-weight: 400;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        background-color: #f8f8f8;
        border-color: #333333;
    }
    
    /* Download button */
    .stDownloadButton > button {
        background-color: #ffffff;
        color: #000000;
        border: 1px solid #000000;
        border-radius: 4px;
        padding: 0.5rem 1rem;
        font-weight: 400;
    }
    
    .stDownloadButton > button:hover {
        background-color: #f8f8f8;
        border-color: #333333;
    }
    
    /* File uploader */
    .stFileUpload {
        border: 1px solid #e0e0e0;
        border-radius: 4px;
        padding: 1rem;
        background-color: #fafafa;
    }
    
    /* Sidebar */
    .css-1d391kg {
        background-color: #f8f8f8;
    }
    
    /* Metrics */
    [data-testid="metric-container"] {
        background-color: #ffffff;
        border: 1px solid #e0e0e0;
        padding: 1rem;
        border-radius: 4px;
        margin: 0.5rem 0;
    }
    
    /* Success/Error messages */
    .stSuccess {
        background-color: #f0f8f0;
        color: #000000;
        border: 1px solid #4caf50;
        border-radius: 4px;
        padding: 1rem;
    }
    
    .stError {
        background-color: #fff0f0;
        color: #000000;
        border: 1px solid #f44336;
        border-radius: 4px;
        padding: 1rem;
    }
    
    .stWarning {
        background-color: #fff8f0;
        color: #000000;
        border: 1px solid #ff9800;
        border-radius: 4px;
        padding: 1rem;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background-color: #f8f8f8;
        color: #000000;
        border: 1px solid #e0e0e0;
        border-radius: 4px;
    }
    
    /* Tables */
    .dataframe {
        border: 1px solid #e0e0e0;
        background-color: #ffffff;
    }
    
    /* Remove Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background-color: #f8f8f8;
        border-bottom: 1px solid #e0e0e0;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: transparent;
        color: #000000;
        border: none;
        font-weight: 400;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: #ffffff;
        border-bottom: 2px solid #000000;
    }
    
    /* Code blocks */
    code {
        background-color: #f5f5f5;
        color: #000000;
        padding: 0.2rem 0.4rem;
        border-radius: 3px;
        font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
    }
    
    /* JSON viewer */
    .json-container {
        background-color: #f8f8f8;
        border: 1px solid #e0e0e0;
        border-radius: 4px;
        padding: 1rem;
        font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
        font-size: 0.9rem;
        max-height: 500px;
        overflow-y: auto;
    }
    </style>
    """, unsafe_allow_html=True)


# Initialize session state
if 'extraction_result' not in st.session_state:
    st.session_state.extraction_result = None
if 'extraction_history' not in st.session_state:
    st.session_state.extraction_history = []
if 'extractor' not in st.session_state:
    st.session_state.extractor = None


def initialize_extractor():
    """Initialize the resume extractor with credentials"""
    try:
        if st.session_state.extractor is None:
            st.session_state.extractor = ResumeExtractor()
        return True
    except Exception as e:
        st.error(f"Failed to initialize extractor: {str(e)}")
        return False


def format_quality_score(score):
    """Format quality score with appropriate styling"""
    percentage = score * 100
    if percentage >= 85:
        status = "Excellent"
    elif percentage >= 70:
        status = "Good"
    elif percentage >= 50:
        status = "Fair"
    else:
        status = "Poor"
    
    return f"{percentage:.1f}% ({status})"


def display_personal_info(data):
    """Display personal information section"""
    if data.personal_info:
        st.subheader("Personal Information")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.text(f"Name: {data.personal_info.full_name or 'Not extracted'}")
            st.text(f"Email: {data.personal_info.email or 'Not extracted'}")
            st.text(f"Phone: {data.personal_info.phone or 'Not extracted'}")
            st.text(f"Location: {data.personal_info.location or 'Not extracted'}")
        
        with col2:
            st.text(f"Current Title: {data.personal_info.current_title or 'Not extracted'}")
            if data.personal_info.linkedin_url:
                st.text(f"LinkedIn: {data.personal_info.linkedin_url}")
            if data.personal_info.github_url:
                st.text(f"GitHub: {data.personal_info.github_url}")
            if data.personal_info.portfolio_url:
                st.text(f"Portfolio: {data.personal_info.portfolio_url}")


def display_experience(data):
    """Display work experience section"""
    if data.experiences:
        st.subheader(f"Work Experience ({len(data.experiences)} entries)")
        
        for i, exp in enumerate(data.experiences, 1):
            with st.expander(f"{exp.job_title} at {exp.company_name}", expanded=(i==1)):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.text(f"Period: {exp.start_date or 'N/A'} - {exp.end_date or 'N/A'}")
                    st.text(f"Location: {exp.location or 'Not specified'}")
                
                with col2:
                    if exp.is_current:
                        st.text("Status: Current Position")
                
                if exp.responsibilities:
                    st.markdown("**Responsibilities:**")
                    for resp in exp.responsibilities:
                        st.text(f"  • {resp}")
                
                if exp.technologies_used:
                    st.markdown("**Technologies:**")
                    st.text(", ".join(exp.technologies_used))


def display_education(data):
    """Display education section"""
    if data.education:
        st.subheader(f"Education ({len(data.education)} entries)")
        
        for edu in data.education:
            with st.expander(f"{edu.degree or 'Degree'} - {edu.institution_name}", expanded=True):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.text(f"Field of Study: {edu.field_of_study or 'Not specified'}")
                    st.text(f"Period: {edu.start_date or 'N/A'} - {edu.end_date or 'N/A'}")
                
                with col2:
                    if edu.gpa:
                        st.text(f"GPA: {edu.gpa}")
                    if edu.location:
                        st.text(f"Location: {edu.location}")
                
                if edu.honors:
                    st.markdown("**Honors & Awards:**")
                    for honor in edu.honors:
                        st.text(f"  • {honor}")


def display_skills(data):
    """Display skills section"""
    if data.skills:
        st.subheader("Skills")
        
        for skill_group in data.skills:
            st.markdown(f"**{skill_group.category}:**")
            st.text(", ".join(skill_group.skills))
            st.text("")


def display_quality_report(result):
    """Display quality validation report"""
    st.subheader("Quality Analysis")
    
    # Quality metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Overall Quality", format_quality_score(result.quality_score))
    
    with col2:
        st.metric("Issues Found", len(result.issues))
    
    with col3:
        st.metric("Processing Time", f"{result.processing_time:.2f}s")
    
    with col4:
        if result.tokens_used:
            st.metric("Tokens Used", f"{result.tokens_used:,}")
    
    # Display issues if any
    if result.issues:
        st.markdown("**Quality Issues Detected:**")
        for issue in result.issues[:10]:  # Show first 10 issues
            st.text(f"  • {issue}")
        
        if len(result.issues) > 10:
            st.text(f"  ... and {len(result.issues) - 10} more issues")


# Main application
def main():
    st.title("Resume Extraction Service")
    st.markdown("Extract structured data from PDF resumes using Azure Document Intelligence and GPT-4o")
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("Configuration")
        
        # Check API credentials
        st.subheader("API Status")
        
        azure_configured = bool(os.getenv("AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT") and 
                               os.getenv("AZURE_DOCUMENT_INTELLIGENCE_API_KEY"))
        openai_configured = bool(os.getenv("OPENAI_API_KEY"))
        
        if azure_configured:
            st.success("Azure Document Intelligence: Configured")
        else:
            st.error("Azure Document Intelligence: Not configured")
            with st.expander("Setup Instructions"):
                st.code("""
export AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT="your-endpoint"
export AZURE_DOCUMENT_INTELLIGENCE_API_KEY="your-key"
                """)
        
        if openai_configured:
            st.success("OpenAI API: Configured")
        else:
            st.error("OpenAI API: Not configured")
            with st.expander("Setup Instructions"):
                st.code("""
export OPENAI_API_KEY="your-key"
                """)
        
        st.markdown("---")
        
        # Extraction options
        st.subheader("Extraction Options")
        
        show_raw_json = st.checkbox("Show Raw JSON", value=False)
        show_quality_details = st.checkbox("Show Quality Details", value=True)
        auto_download = st.checkbox("Auto-download Results", value=False)
        
        st.markdown("---")
        
        # History
        if st.session_state.extraction_history:
            st.subheader("Extraction History")
            st.text(f"Total extractions: {len(st.session_state.extraction_history)}")
            
            if st.button("Clear History"):
                st.session_state.extraction_history = []
                st.rerun()
    
    # Main content area
    if not (azure_configured and openai_configured):
        st.warning("Please configure API credentials to use the extraction service. Check the sidebar for setup instructions.")
        return
    
    # Initialize extractor
    if not initialize_extractor():
        st.error("Failed to initialize extraction service. Please check your API credentials.")
        return
    
    # File upload section
    st.header("Upload Resume")
    
    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type="pdf",
        help="Upload a resume in PDF format for extraction"
    )
    
    if uploaded_file is not None:
        # Display file info
        col1, col2, col3 = st.columns(3)
        with col1:
            st.text(f"Filename: {uploaded_file.name}")
        with col2:
            st.text(f"Size: {uploaded_file.size:,} bytes")
        with col3:
            st.text(f"Type: {uploaded_file.type}")
        
        # Extract button
        if st.button("Extract Resume Data", type="primary"):
            # Save uploaded file to temp directory
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                tmp_path = tmp_file.name
            
            # Show processing spinner
            with st.spinner("Processing resume... This may take a few moments."):
                try:
                    # Perform extraction
                    result = st.session_state.extractor.extract(tmp_path)
                    
                    # Store result
                    st.session_state.extraction_result = result
                    
                    # Add to history
                    st.session_state.extraction_history.append({
                        "filename": uploaded_file.name,
                        "timestamp": datetime.now().isoformat(),
                        "success": result.success,
                        "quality_score": result.quality_score if result.success else 0
                    })
                    
                    # Clean up temp file
                    os.unlink(tmp_path)
                    
                    if result.success:
                        st.success(f"Extraction completed successfully! Quality Score: {format_quality_score(result.quality_score)}")
                    else:
                        st.error(f"Extraction failed: {result.error}")
                
                except Exception as e:
                    st.error(f"An error occurred during extraction: {str(e)}")
                    if os.path.exists(tmp_path):
                        os.unlink(tmp_path)
    
    # Display results
    if st.session_state.extraction_result:
        result = st.session_state.extraction_result
        
        if result.success and result.data:
            st.header("Extraction Results")
            
            # Create tabs for different sections
            tabs = st.tabs([
                "Overview",
                "Experience",
                "Education",
                "Skills",
                "Quality Report",
                "Raw Data"
            ])
            
            with tabs[0]:  # Overview
                display_personal_info(result.data)
                
                if result.data.professional_summary:
                    st.subheader("Professional Summary")
                    st.text(result.data.professional_summary)
            
            with tabs[1]:  # Experience
                display_experience(result.data)
            
            with tabs[2]:  # Education
                display_education(result.data)
            
            with tabs[3]:  # Skills
                display_skills(result.data)
                
                # Also show projects and certifications if available
                if result.data.projects:
                    st.subheader(f"Projects ({len(result.data.projects)})")
                    for project in result.data.projects:
                        with st.expander(project.name):
                            st.text(f"Description: {project.description or 'N/A'}")
                            if project.technologies:
                                st.text(f"Technologies: {', '.join(project.technologies)}")
                            if project.url:
                                st.text(f"URL: {project.url}")
                
                if result.data.certifications:
                    st.subheader(f"Certifications ({len(result.data.certifications)})")
                    for cert in result.data.certifications:
                        st.text(f"• {cert.name} - {cert.issuer or 'N/A'} ({cert.date_obtained or 'N/A'})")
            
            with tabs[4]:  # Quality Report
                if show_quality_details:
                    display_quality_report(result)
            
            with tabs[5]:  # Raw Data
                if show_raw_json:
                    st.subheader("Raw JSON Data")
                    json_data = result.data.dict()
                    st.json(json_data)
            
            # Download section
            st.header("Export Results")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Download as JSON
                json_str = json.dumps(result.data.dict(), indent=2, default=str)
                st.download_button(
                    label="Download as JSON",
                    data=json_str,
                    file_name=f"resume_extracted_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
            
            with col2:
                # Download quality report
                if show_quality_details:
                    quality_report = {
                        "quality_score": result.quality_score,
                        "issues": result.issues,
                        "processing_time": result.processing_time,
                        "tokens_used": result.tokens_used,
                        "timestamp": datetime.now().isoformat()
                    }
                    quality_json = json.dumps(quality_report, indent=2, default=str)
                    st.download_button(
                        label="Download Quality Report",
                        data=quality_json,
                        file_name=f"quality_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )


if __name__ == "__main__":
    main()
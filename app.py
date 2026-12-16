"""
Resume Quality Assessment System - Streamlit Web Application
Main application interface for analyzing resume quality
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.scoring.score_calculator import ScoreCalculator
from src.extractors.text_extractor import TextExtractor

# Page configuration
st.set_page_config(
    page_title="Resume Quality Assessment",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .score-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        text-align: center;
        color: white;
        margin: 1rem 0;
    }
    .score-value {
        font-size: 4rem;
        font-weight: bold;
        margin: 0;
    }
    .score-grade {
        font-size: 1.5rem;
        margin-top: 0.5rem;
    }
    .dimension-card {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 8px;
        margin: 1rem 0;
        border-left: 4px solid #1f77b4;
    }
    .strength-item {
        background: #d4edda;
        padding: 0.8rem;
        border-radius: 5px;
        margin: 0.5rem 0;
        border-left: 4px solid #28a745;
    }
    .weakness-item {
        background: #f8d7da;
        padding: 0.8rem;
        border-radius: 5px;
        margin: 0.5rem 0;
        border-left: 4px solid #dc3545;
    }
    .recommendation-item {
        background: #fff3cd;
        padding: 0.8rem;
        border-radius: 5px;
        margin: 0.5rem 0;
        border-left: 4px solid #ffc107;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
</style>
""", unsafe_allow_html=True)


def create_score_gauge(score, title="Overall Score"):
    """Create a gauge chart for score visualization"""
    
    # Determine color based on score
    if score >= 80:
        color = "#28a745"  # Green
    elif score >= 60:
        color = "#ffc107"  # Yellow
    else:
        color = "#dc3545"  # Red
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': title, 'font': {'size': 24}},
        gauge={
            'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "darkblue"},
            'bar': {'color': color},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, 60], 'color': '#ffebee'},
                {'range': [60, 80], 'color': '#fff9c4'},
                {'range': [80, 100], 'color': '#e8f5e9'}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    
    fig.update_layout(
        height=300,
        margin=dict(l=20, r=20, t=60, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        font={'size': 16}
    )
    
    return fig


def create_dimension_chart(dimension_scores, weights):
    """Create a bar chart for dimension scores"""
    
    dimensions = list(dimension_scores.keys())
    scores = list(dimension_scores.values())
    
    # Format dimension names
    formatted_dims = [d.replace('_', ' ').title() for d in dimensions]
    
    # Create color coding
    colors = ['#28a745' if s >= 80 else '#ffc107' if s >= 60 else '#dc3545' for s in scores]
    
    fig = go.Figure(data=[
        go.Bar(
            x=formatted_dims,
            y=scores,
            text=[f"{s:.1f}" for s in scores],
            textposition='outside',
            marker_color=colors,
            hovertemplate='<b>%{x}</b><br>Score: %{y:.1f}/100<extra></extra>'
        )
    ])
    
    fig.update_layout(
        title="Dimension Scores",
        yaxis_title="Score (out of 100)",
        yaxis=dict(range=[0, 105]),
        height=400,
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )
    
    return fig


def create_radar_chart(dimension_scores):
    """Create a radar chart for dimension comparison"""
    
    dimensions = list(dimension_scores.keys())
    scores = list(dimension_scores.values())
    
    # Format dimension names
    formatted_dims = [d.replace('_', ' ').title() for d in dimensions]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=scores,
        theta=formatted_dims,
        fill='toself',
        name='Your Resume',
        line_color='#1f77b4'
    ))
    
    # Add ideal benchmark
    fig.add_trace(go.Scatterpolar(
        r=[85, 85, 85, 85],
        theta=formatted_dims,
        fill='toself',
        name='Target (85)',
        line_color='#28a745',
        line_dash='dash',
        opacity=0.3
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100]
            )
        ),
        showlegend=True,
        height=500,
        title="Dimension Comparison"
    )
    
    return fig


def display_results(result):
    """Display analysis results in a beautiful format"""
    
    # Main score display
    st.markdown("<div class='score-card'>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown(f"<p class='score-value'>{result['final_score']}/100</p>", unsafe_allow_html=True)
        st.markdown(f"<p class='score-grade'>Grade: {result['grade']}</p>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "📈 Detailed Analysis", "💡 Recommendations", "📄 Raw Data"])
    
    with tab1:
        st.markdown("### Performance Overview")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Gauge chart
            fig_gauge = create_score_gauge(result['final_score'])
            st.plotly_chart(fig_gauge, use_container_width=True)
            
            # Quick stats
            st.markdown("#### Quick Stats")
            stats_col1, stats_col2 = st.columns(2)
            with stats_col1:
                st.metric("Word Count", result['metadata']['word_count'])
                st.metric("Sections Found", result['metadata']['total_sections'])
            with stats_col2:
                st.metric("Strengths", len(result['strengths']))
                st.metric("Improvements", len(result['weaknesses']))
        
        with col2:
            # Dimension bar chart
            fig_bar = create_dimension_chart(
                result['dimension_scores'],
                {'completeness': 0.25, 'content_quality': 0.35, 'relevance': 0.25, 'professionalism': 0.15}
            )
            st.plotly_chart(fig_bar, use_container_width=True)
        
        # Radar chart
        st.markdown("### Comprehensive View")
        fig_radar = create_radar_chart(result['dimension_scores'])
        st.plotly_chart(fig_radar, use_container_width=True)
        
        # Strengths and Weaknesses
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 💪 Strengths")
            if result['strengths']:
                for strength in result['strengths']:
                    st.markdown(f"<div class='strength-item'>{strength}</div>", unsafe_allow_html=True)
            else:
                st.info("No specific strengths identified yet. Keep improving!")
        
        with col2:
            st.markdown("### ⚠️ Areas for Improvement")
            if result['weaknesses']:
                for weakness in result['weaknesses']:
                    st.markdown(f"<div class='weakness-item'>{weakness}</div>", unsafe_allow_html=True)
            else:
                st.success("No major weaknesses found! Great job!")
    
    with tab2:
        st.markdown("### Detailed Dimension Analysis")
        
        # Completeness
        with st.expander("📋 Completeness Analysis", expanded=True):
            completeness = result['detailed_analysis']['completeness']
            
            col1, col2, col3 = st.columns(3)
            col1.metric("Overall Score", f"{completeness['overall_score']:.1f}/100")
            col2.metric("Essential Sections", f"{completeness['essential_sections_score']:.1f}/100")
            col3.metric("Contact Info", f"{completeness['contact_info_score']:.1f}/100")
            
            st.markdown("**Sections Present:**")
            st.write(", ".join(completeness['present_sections']))
            
            if completeness['missing_sections']:
                st.warning(f"**Missing Sections:** {', '.join(completeness['missing_sections'])}")
        
        # Content Quality
        with st.expander("✍️ Content Quality Analysis"):
            content = result['detailed_analysis']['content_quality']
            
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Overall", f"{content['overall_score']:.1f}/100")
            col2.metric("Action Verbs", f"{content['action_verbs_score']:.1f}/100")
            col3.metric("Achievements", f"{content['achievements_score']:.1f}/100")
            col4.metric("Grammar", f"{content['grammar_score']:.1f}/100")
            
            # Show details
            if 'action_verbs' in content['details']:
                av = content['details']['action_verbs']
                st.markdown(f"**Action Verbs Found:** {av['total_found']} (Examples: {', '.join(av['examples'][:5])})")
            
            if 'achievements' in content['details']:
                ach = content['details']['achievements']
                st.markdown(f"**Quantifiable Achievements:** {ach['total_numbers']}")
        
        # Relevance
        with st.expander("🎯 Relevance Analysis"):
            relevance = result['detailed_analysis']['relevance']
            
            col1, col2, col3 = st.columns(3)
            col1.metric("Overall", f"{relevance['overall_score']:.1f}/100")
            col2.metric("Skills Coverage", f"{relevance['skills_coverage_score']:.1f}/100")
            col3.metric("Technical Depth", f"{relevance['technical_depth_score']:.1f}/100")
            
            if 'skills' in relevance['details']:
                skills = relevance['details']['skills']
                st.markdown(f"**Total Skills Found:** {skills['total_skills']}")
                
                # Show skills by category
                st.markdown("**Skills by Category:**")
                for category, data in skills['skills_by_category'].items():
                    if data['count'] > 0:
                        cat_name = category.replace('_', ' ').title()
                        st.markdown(f"- **{cat_name}:** {', '.join(data['skills'][:5])}")
        
        # Professionalism
        with st.expander("👔 Professionalism Analysis"):
            prof = result['detailed_analysis']['professionalism']
            
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Overall", f"{prof['overall_score']:.1f}/100")
            col2.metric("Formatting", f"{prof['formatting_score']:.1f}/100")
            col3.metric("Language", f"{prof['language_quality_score']:.1f}/100")
            col4.metric("Consistency", f"{prof['consistency_score']:.1f}/100")
    
    with tab3:
        st.markdown("### 💡 Top Recommendations")
        st.info("Here are the most impactful improvements you can make:")
        
        for i, rec in enumerate(result['top_recommendations'], 1):
            st.markdown(f"<div class='recommendation-item'><b>{i}.</b> {rec}</div>", unsafe_allow_html=True)
        
        # Recommendations by dimension
        st.markdown("### 📋 Recommendations by Dimension")
        
        for dimension, recs in result['all_recommendations'].items():
            if recs:
                with st.expander(f"{dimension.replace('_', ' ').title()} Recommendations"):
                    for rec in recs:
                        st.markdown(f"• {rec}")
    
    with tab4:
        st.markdown("### Raw Analysis Data")
        st.json(result)


def main():
    """Main application"""
    
    # Header
    st.markdown("<h1 class='main-header'>📄 Resume Quality Assessment System</h1>", unsafe_allow_html=True)
    st.markdown("<p class='sub-header'>AI-Powered NLP Analysis for Professional Resumes</p>", unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("## About")
        st.info(
            "This system uses Natural Language Processing to analyze your resume across "
            "four key dimensions:\n\n"
            "• **Completeness** (25%)\n"
            "• **Content Quality** (35%)\n"
            "• **Relevance** (25%)\n"
            "• **Professionalism** (15%)"
        )
        
        st.markdown("## How It Works")
        st.markdown(
            "1. Upload your resume (PDF, DOCX, or TXT)\n"
            "2. AI analyzes content, structure, and quality\n"
            "3. Receive detailed feedback and recommendations\n"
            "4. Improve and re-upload for better scores!"
        )
        
        st.markdown("## Supported Formats")
        st.markdown("• PDF (.pdf)\n• Word Document (.docx)\n• Plain Text (.txt)")
        
        st.markdown("---")
        st.markdown("**Note:** Your resume is analyzed locally and not stored.")
    
    # Main content
    st.markdown("### Upload Your Resume")
    
    uploaded_file = st.file_uploader(
        "Choose a resume file",
        type=['pdf', 'docx', 'txt'],
        help="Upload your resume in PDF, DOCX, or TXT format"
    )
    
    if uploaded_file is not None:
        # Show file details
        col1, col2, col3 = st.columns(3)
        col1.metric("File Name", uploaded_file.name)
        col2.metric("File Type", uploaded_file.type)
        col3.metric("File Size", f"{uploaded_file.size / 1024:.2f} KB")
        
        # Analyze button
        if st.button("🔍 Analyze Resume", type="primary", use_container_width=True):
            with st.spinner("Analyzing your resume... This may take 30-60 seconds..."):
                try:
                    # Initialize calculator
                    calculator = ScoreCalculator()
                    extractor = TextExtractor()
                    
                    # Extract text from uploaded file
                    extraction_result = extractor.extract_from_uploaded_file(uploaded_file)
                    
                    if not extraction_result['success']:
                        st.error(f"❌ Error extracting text: {extraction_result['error']}")
                        return
                    
                    # Calculate score
                    result = calculator.calculate_from_text(
                        extraction_result['text'],
                        source=uploaded_file.name
                    )
                    
                    if result['success']:
                        st.success("✅ Analysis Complete!")
                        
                        # Display results
                        display_results(result)
                        
                        # Download report option
                        st.markdown("---")
                        col1, col2, col3 = st.columns([1, 2, 1])
                        with col2:
                            if st.button("📥 Download Detailed Report", use_container_width=True):
                                # Create report text
                                report = f"""
RESUME QUALITY ASSESSMENT REPORT
================================
File: {uploaded_file.name}
Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

FINAL SCORE: {result['final_score']}/100
GRADE: {result['grade']}

DIMENSION SCORES:
{'-' * 50}
"""
                                for dim, score in result['dimension_scores'].items():
                                    report += f"{dim.replace('_', ' ').title():<25} {score:>5.1f}/100\n"
                                
                                report += f"\nSTRENGTHS:\n"
                                for s in result['strengths']:
                                    report += f"  • {s}\n"
                                
                                report += f"\nAREAS FOR IMPROVEMENT:\n"
                                for w in result['weaknesses']:
                                    report += f"  • {w}\n"
                                
                                report += f"\nTOP RECOMMENDATIONS:\n"
                                for i, r in enumerate(result['top_recommendations'], 1):
                                    report += f"  {i}. {r}\n"
                                
                                st.download_button(
                                    label="Download Report",
                                    data=report,
                                    file_name=f"resume_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                                    mime="text/plain"
                                )
                    else:
                        st.error(f"❌ Analysis failed: {result.get('error', 'Unknown error')}")
                
                except Exception as e:
                    st.error(f"❌ An error occurred: {str(e)}")
                    st.exception(e)
    else:
        # Show sample/demo
        st.info("👆 Upload a resume file to get started!")
        
        # Example output
        with st.expander("📌 See Example Analysis"):
            st.markdown("""
            **What you'll get:**
            
            ✅ **Overall Quality Score** (0-100) with letter grade
            
            📊 **Four Dimension Scores:**
            - Completeness: All essential sections present
            - Content Quality: Strong action verbs and achievements
            - Relevance: Technical skills and keywords
            - Professionalism: Formatting and presentation
            
            💡 **Actionable Recommendations:**
            - Specific improvements to make
            - Missing sections to add
            - Grammar/spelling corrections
            - Skills to highlight
            
            📈 **Visual Analytics:**
            - Score gauge and charts
            - Dimension comparison radar
            - Strengths and weaknesses breakdown
            """)


if __name__ == "__main__":
    main()
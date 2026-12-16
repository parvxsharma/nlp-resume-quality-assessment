"""
Score Calculator Module
Combines all analyzers to calculate final resume quality score
"""

import sys
import os
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import Dict, List
from extractors.text_extractor import TextExtractor
from extractors.section_parser import SectionParser
from analyzers.completeness_analyzer import CompletenessAnalyzer
from analyzers.content_analyzer import ContentAnalyzer
from analyzers.relevance_analyzer import RelevanceAnalyzer
from analyzers.professionalism_analyzer import ProfessionalismAnalyzer


class ScoreCalculator:
    """
    Main scoring engine that combines all analyzers
    """
    
    def __init__(self):
        # Initialize all components
        self.text_extractor = TextExtractor()
        self.section_parser = SectionParser()
        self.completeness_analyzer = CompletenessAnalyzer()
        self.content_analyzer = ContentAnalyzer()
        self.relevance_analyzer = RelevanceAnalyzer()
        self.professionalism_analyzer = ProfessionalismAnalyzer()
        
        # Define weights for each dimension
        self.weights = {
            'completeness': 0.25,      # 25%
            'content_quality': 0.35,   # 35%
            'relevance': 0.25,         # 25%
            'professionalism': 0.15    # 15%
        }
    
    def calculate_from_file(self, file_path: str) -> Dict[str, any]:
        """
        Calculate score from resume file
        
        Args:
            file_path: Path to resume file (PDF, DOCX, TXT)
            
        Returns:
            Complete analysis results
        """
        print(f"\n{'='*60}")
        print(f"RESUME QUALITY ASSESSMENT")
        print(f"{'='*60}\n")
        
        # Step 1: Extract text
        print("📄 Step 1: Extracting text from resume...")
        extraction_result = self.text_extractor.extract(file_path)
        
        if not extraction_result['success']:
            return {
                'success': False,
                'error': extraction_result['error'],
                'final_score': 0
            }
        
        text = extraction_result['text']
        print(f"   ✓ Extracted {extraction_result['word_count']} words\n")
        
        # Calculate score from text
        return self.calculate_from_text(text, file_path)
    
    def calculate_from_text(self, text: str, source: str = "uploaded_file") -> Dict[str, any]:
        """
        Calculate score from resume text
        
        Args:
            text: Resume text
            source: Source identifier
            
        Returns:
            Complete analysis results
        """
        result = {
            'success': True,
            'source': source,
            'timestamp': datetime.now().isoformat(),
            'final_score': 0,
            'grade': '',
            'dimension_scores': {},
            'detailed_analysis': {},
            'top_recommendations': [],
            'all_recommendations': {},
            'strengths': [],
            'weaknesses': [],
            'metadata': {}
        }
        
        # Step 2: Parse sections
        print("📋 Step 2: Identifying resume sections...")
        section_data = self.section_parser.parse(text)
        section_content = section_data.get('section_content', {})
        print(f"   ✓ Found {section_data['total_sections']} sections\n")
        
        # Step 3: Run all analyzers
        print("🔍 Step 3: Running quality analysis...")
        
        # Completeness Analysis
        print("   → Analyzing completeness...")
        completeness_result = self.completeness_analyzer.analyze(text, section_data)
        result['dimension_scores']['completeness'] = completeness_result['overall_score']
        result['detailed_analysis']['completeness'] = completeness_result
        result['all_recommendations']['completeness'] = completeness_result['recommendations']
        
        # Content Quality Analysis
        print("   → Analyzing content quality...")
        content_result = self.content_analyzer.analyze(text, section_content)
        result['dimension_scores']['content_quality'] = content_result['overall_score']
        result['detailed_analysis']['content_quality'] = content_result
        result['all_recommendations']['content_quality'] = content_result['recommendations']
        
        # Relevance Analysis
        print("   → Analyzing relevance...")
        relevance_result = self.relevance_analyzer.analyze(text, section_content)
        result['dimension_scores']['relevance'] = relevance_result['overall_score']
        result['detailed_analysis']['relevance'] = relevance_result
        result['all_recommendations']['relevance'] = relevance_result['recommendations']
        
        # Professionalism Analysis
        print("   → Analyzing professionalism...")
        professionalism_result = self.professionalism_analyzer.analyze(text, section_data)
        result['dimension_scores']['professionalism'] = professionalism_result['overall_score']
        result['detailed_analysis']['professionalism'] = professionalism_result
        result['all_recommendations']['professionalism'] = professionalism_result['recommendations']
        
        print("   ✓ Analysis complete\n")
        
        # Step 4: Calculate final weighted score
        print("📊 Step 4: Calculating final score...")
        final_score = self._calculate_final_score(result['dimension_scores'])
        result['final_score'] = final_score
        result['grade'] = self._get_grade(final_score)
        
        # Step 5: Generate insights
        print("💡 Step 5: Generating insights...\n")
        result['strengths'] = self._identify_strengths(result['dimension_scores'], result['detailed_analysis'])
        result['weaknesses'] = self._identify_weaknesses(result['dimension_scores'], result['detailed_analysis'])
        result['top_recommendations'] = self._prioritize_recommendations(result['all_recommendations'], result['dimension_scores'])
        
        # Add metadata
        result['metadata'] = {
            'word_count': len(text.split()),
            'sections_found': section_data.get('sections_found', []),
            'total_sections': section_data.get('total_sections', 0)
        }
        
        return result
    
    def _calculate_final_score(self, dimension_scores: Dict[str, float]) -> float:
        """
        Calculate weighted final score
        
        Args:
            dimension_scores: Scores for each dimension
            
        Returns:
            Final weighted score (0-100)
        """
        final_score = 0
        
        for dimension, weight in self.weights.items():
            score = dimension_scores.get(dimension, 0)
            final_score += score * weight
        
        return round(final_score, 1)
    
    def _get_grade(self, score: float) -> str:
        """
        Convert score to letter grade
        
        Args:
            score: Numerical score (0-100)
            
        Returns:
            Letter grade with description
        """
        if score >= 90:
            return "A (Excellent)"
        elif score >= 80:
            return "B (Good)"
        elif score >= 70:
            return "C (Average)"
        elif score >= 60:
            return "D (Below Average)"
        else:
            return "F (Needs Improvement)"
    
    def _identify_strengths(self, dimension_scores: Dict[str, float], 
                          detailed_analysis: Dict) -> List[str]:
        """
        Identify resume strengths (scores >= 80)
        
        Returns:
            List of strength descriptions
        """
        strengths = []
        
        # Check each dimension
        if dimension_scores.get('completeness', 0) >= 80:
            strengths.append("✓ Well-structured with all essential sections present")
        
        if dimension_scores.get('content_quality', 0) >= 80:
            content_details = detailed_analysis.get('content_quality', {}).get('details', {})
            
            if content_details.get('action_verbs', {}).get('score', 0) >= 80:
                strengths.append("✓ Strong use of action verbs throughout")
            
            if content_details.get('achievements', {}).get('score', 0) >= 80:
                strengths.append("✓ Excellent quantifiable achievements with metrics")
            
            if content_details.get('grammar', {}).get('score', 0) >= 90:
                strengths.append("✓ Professional writing with minimal grammar errors")
        
        if dimension_scores.get('relevance', 0) >= 80:
            relevance_details = detailed_analysis.get('relevance', {}).get('details', {})
            
            if relevance_details.get('skills', {}).get('total_skills', 0) >= 10:
                strengths.append("✓ Comprehensive technical skill set")
            
            if relevance_details.get('technical_depth', {}).get('score', 0) >= 80:
                strengths.append("✓ Demonstrates strong technical depth")
        
        if dimension_scores.get('professionalism', 0) >= 80:
            strengths.append("✓ Professional presentation and formatting")
        
        # If no specific strengths, add general one
        if not strengths and max(dimension_scores.values()) >= 70:
            strengths.append("✓ Solid foundation with room for enhancement")
        
        return strengths
    
    def _identify_weaknesses(self, dimension_scores: Dict[str, float],
                           detailed_analysis: Dict) -> List[str]:
        """
        Identify resume weaknesses (scores < 70)
        
        Returns:
            List of weakness descriptions
        """
        weaknesses = []
        
        # Check each dimension
        if dimension_scores.get('completeness', 0) < 70:
            completeness_details = detailed_analysis.get('completeness', {})
            missing = completeness_details.get('missing_sections', [])
            if missing:
                weaknesses.append(f"✗ Missing essential sections: {', '.join(missing)}")
            else:
                weaknesses.append("✗ Sections need more detailed content")
        
        if dimension_scores.get('content_quality', 0) < 70:
            content_details = detailed_analysis.get('content_quality', {}).get('details', {})
            
            if content_details.get('action_verbs', {}).get('score', 0) < 70:
                weaknesses.append("✗ Limited use of strong action verbs")
            
            if content_details.get('achievements', {}).get('score', 0) < 70:
                weaknesses.append("✗ Lacks quantifiable achievements and metrics")
            
            if content_details.get('grammar', {}).get('score', 0) < 80:
                weaknesses.append("✗ Contains grammar or spelling errors")
        
        if dimension_scores.get('relevance', 0) < 70:
            relevance_details = detailed_analysis.get('relevance', {}).get('details', {})
            
            if relevance_details.get('skills', {}).get('total_skills', 0) < 8:
                weaknesses.append("✗ Limited technical skills mentioned")
            
            if relevance_details.get('technical_depth', {}).get('score', 0) < 70:
                weaknesses.append("✗ Lacks depth in technical expertise")
        
        if dimension_scores.get('professionalism', 0) < 70:
            weaknesses.append("✗ Formatting and presentation need improvement")
        
        return weaknesses
    
    def _prioritize_recommendations(self, all_recommendations: Dict[str, List[str]], 
                                   dimension_scores: Dict[str, float]) -> List[str]:
        """
        Prioritize top recommendations based on dimension scores
        
        Returns:
            List of top 5-8 prioritized recommendations
        """
        prioritized = []
        
        # Sort dimensions by score (lowest first = highest priority)
        sorted_dimensions = sorted(dimension_scores.items(), key=lambda x: x[1])
        
        # Add recommendations from weakest dimensions first
        for dimension, score in sorted_dimensions:
            if score < 85:  # Only include if needs improvement
                dimension_recs = all_recommendations.get(dimension, [])
                for rec in dimension_recs[:3]:  # Top 3 from each dimension
                    if rec not in prioritized and len(prioritized) < 8:
                        prioritized.append(rec)
        
        # If we have less than 3 recommendations, it means resume is very good
        if len(prioritized) < 3:
            prioritized.append("✓ Resume quality is excellent! Minor refinements suggested above.")
        
        return prioritized
    
    def print_summary(self, result: Dict):
        """
        Print a formatted summary of the analysis
        
        Args:
            result: Analysis result dictionary
        """
        if not result['success']:
            print(f"\n❌ Error: {result.get('error', 'Unknown error')}\n")
            return
        
        print(f"\n{'='*60}")
        print(f"RESUME QUALITY ASSESSMENT RESULTS")
        print(f"{'='*60}\n")
        
        # Final Score
        print(f"🎯 FINAL SCORE: {result['final_score']}/100")
        print(f"   Grade: {result['grade']}\n")
        
        # Dimension Breakdown
        print(f"📊 DIMENSION BREAKDOWN:")
        print(f"   {'Dimension':<25} {'Score':<10} {'Weight':<10}")
        print(f"   {'-'*50}")
        
        for dimension, weight in self.weights.items():
            score = result['dimension_scores'].get(dimension, 0)
            dimension_name = dimension.replace('_', ' ').title()
            print(f"   {dimension_name:<25} {score:>5.1f}/100   {weight*100:>5.0f}%")
        
        # Strengths
        if result['strengths']:
            print(f"\n💪 STRENGTHS:")
            for strength in result['strengths']:
                print(f"   {strength}")
        
        # Weaknesses
        if result['weaknesses']:
            print(f"\n⚠️  AREAS FOR IMPROVEMENT:")
            for weakness in result['weaknesses']:
                print(f"   {weakness}")
        
        # Top Recommendations
        print(f"\n💡 TOP RECOMMENDATIONS:")
        for i, rec in enumerate(result['top_recommendations'], 1):
            print(f"   {i}. {rec}")
        
        # Metadata
        print(f"\n📈 RESUME STATS:")
        print(f"   • Word Count: {result['metadata']['word_count']}")
        print(f"   • Sections Found: {result['metadata']['total_sections']}")
        print(f"   • Sections: {', '.join(result['metadata']['sections_found'])}")
        
        print(f"\n{'='*60}\n")


# Test function
def test_score_calculator():
    """Test the complete scoring system"""
    calculator = ScoreCalculator()
    
    # Sample resume
    sample_resume = """
    JOHN DOE
    Senior Software Engineer
    john.doe@email.com | (123) 456-7890 | linkedin.com/in/johndoe | github.com/johndoe
    
    PROFESSIONAL SUMMARY
    Experienced software engineer with 5+ years in backend development, cloud architecture,
    and team leadership. Proven track record of delivering scalable solutions.
    
    WORK EXPERIENCE
    
    Senior Software Engineer - TechCorp Inc., San Francisco, CA
    January 2020 - Present
    • Led development of microservices architecture serving 1M+ daily users
    • Improved system performance by 40% through optimization and refactoring
    • Managed and mentored team of 5 junior developers
    • Implemented CI/CD pipelines reducing deployment time by 60%
    • Architected data processing system handling 10TB+ daily throughput
    
    Software Engineer - StartupXYZ, Remote
    June 2018 - December 2020
    • Developed REST APIs using Python Django and PostgreSQL
    • Built data analytics dashboard increasing user engagement by 35%
    • Reduced infrastructure costs by $100K annually through optimization
    • Collaborated with cross-functional teams to deliver features
    • Achieved 99.9% system uptime through proactive monitoring
    
    EDUCATION
    
    Bachelor of Science in Computer Science
    University of Technology, 2018
    GPA: 3.8/4.0
    
    SKILLS
    
    Programming Languages: Python, Java, JavaScript, Go, SQL
    Web Frameworks: Django, Flask, React, Node.js, Express
    Databases: PostgreSQL, MongoDB, Redis, MySQL, DynamoDB
    Cloud & DevOps: AWS (EC2, S3, Lambda), Docker, Kubernetes, Jenkins, Terraform
    Tools & Methodologies: Git, Agile/Scrum, CI/CD, Microservices, REST APIs
    
    CERTIFICATIONS
    
    • AWS Certified Solutions Architect - Associate (2022)
    • Certified Kubernetes Administrator (2021)
    
    PROJECTS
    
    Open Source Contributions
    • Contributor to popular Python libraries with 500+ stars on GitHub
    • Developed CLI tool for deployment automation used by 1000+ developers
    """
    
    # Calculate score
    result = calculator.calculate_from_text(sample_resume, source="test_resume")
    
    # Print results
    calculator.print_summary(result)


if __name__ == "__main__":
    test_score_calculator()
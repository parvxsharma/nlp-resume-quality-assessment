"""
Completeness Analyzer Module
Analyzes resume completeness based on essential sections and content
"""

import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import Dict, List
from extractors.section_parser import SectionParser
from utils.validators import ResumeValidator


class CompletenessAnalyzer:
    """
    Analyzes resume completeness
    """
    
    def __init__(self):
        self.parser = SectionParser()
        self.validator = ResumeValidator()
        
        # Define essential vs optional sections
        self.essential_sections = {
            'contact': 25,      # 25% weight
            'experience': 30,   # 30% weight
            'education': 25,    # 25% weight
            'skills': 20        # 20% weight
        }
        
        self.optional_sections = [
            'summary', 'projects', 'certifications', 
            'awards', 'languages', 'publications', 'volunteer'
        ]
    
    def analyze(self, text: str, section_data: Dict = None) -> Dict[str, any]:
        """
        Analyze resume completeness
        
        Args:
            text: Resume text
            section_data: Pre-parsed section data (optional)
            
        Returns:
            Dictionary with completeness scores and recommendations
        """
        result = {
            'overall_score': 0,
            'essential_sections_score': 0,
            'optional_sections_score': 0,
            'contact_info_score': 0,
            'length_score': 0,
            'missing_sections': [],
            'present_sections': [],
            'recommendations': [],
            'details': {}
        }
        
        # Parse sections if not provided
        if section_data is None:
            section_data = self.parser.parse(text)
        
        sections_found = section_data.get('sections_found', [])
        section_content = section_data.get('section_content', {})
        
        # 1. Check essential sections (70% of completeness score)
        essential_score = self._check_essential_sections(sections_found, section_content)
        result['essential_sections_score'] = essential_score
        
        # 2. Check optional sections (10% of completeness score)
        optional_score = self._check_optional_sections(sections_found)
        result['optional_sections_score'] = optional_score
        
        # 3. Check contact information completeness (10% of completeness score)
        contact_score = self._check_contact_info(text)
        result['contact_info_score'] = contact_score
        
        # 4. Check resume length (10% of completeness score)
        length_check = self.validator.check_resume_length(text)
        result['length_score'] = length_check['score']
        
        # Calculate overall score
        result['overall_score'] = (
            essential_score * 0.70 +
            optional_score * 0.10 +
            contact_score * 0.10 +
            length_check['score'] * 0.10
        )
        
        # Identify missing and present sections
        result['missing_sections'] = self._get_missing_sections(sections_found)
        result['present_sections'] = sections_found
        
        # Generate recommendations
        result['recommendations'] = self._generate_recommendations(
            sections_found, 
            section_content,
            contact_score,
            length_check
        )
        
        # Store detailed analysis
        result['details'] = {
            'essential_breakdown': self._get_essential_breakdown(sections_found, section_content),
            'optional_sections_present': len([s for s in sections_found if s in self.optional_sections]),
            'total_sections': len(sections_found),
            'length_status': length_check['status'],
            'word_count': length_check['word_count']
        }
        
        print(f"✓ Completeness Analysis: {result['overall_score']:.1f}/100")
        
        return result
    
    def _check_essential_sections(self, sections_found: List[str], 
                                 section_content: Dict[str, str]) -> float:
        """
        Check if essential sections are present and have sufficient content
        
        Returns:
            Score out of 100
        """
        total_score = 0
        
        for section, weight in self.essential_sections.items():
            section_score = 0
            
            if section in sections_found:
                # Section exists - base score
                section_score = 70
                
                # Check content quality (additional 30 points)
                content = section_content.get(section, '')
                
                if content:
                    word_count = len(content.split())
                    
                    # Different minimum word requirements for different sections
                    min_words = {
                        'contact': 10,
                        'experience': 50,
                        'education': 20,
                        'skills': 15
                    }
                    
                    required = min_words.get(section, 20)
                    
                    if word_count >= required:
                        section_score = 100
                    elif word_count >= required * 0.5:
                        section_score = 85
                    else:
                        section_score = 70
            
            # Apply weight and add to total
            weighted_score = (section_score / 100) * weight
            total_score += weighted_score
        
        return total_score
    
    def _check_optional_sections(self, sections_found: List[str]) -> float:
        """
        Check how many optional sections are present
        
        Returns:
            Score out of 100
        """
        optional_present = [s for s in sections_found if s in self.optional_sections]
        
        # Having 2-3 optional sections is ideal
        count = len(optional_present)
        
        if count >= 3:
            return 100
        elif count == 2:
            return 80
        elif count == 1:
            return 50
        else:
            return 30  # At least have a summary or projects
    
    def _check_contact_info(self, text: str) -> float:
        """
        Check completeness of contact information
        
        Returns:
            Score out of 100
        """
        contact_info = self.parser.extract_contact_info(text)
        
        score = 0
        
        # Email (mandatory) - 40 points
        if contact_info['email'] and self.validator.validate_email(contact_info['email']):
            score += 40
        
        # Phone (mandatory) - 40 points
        if contact_info['phone'] and self.validator.validate_phone(contact_info['phone']):
            score += 40
        
        # LinkedIn or GitHub (nice to have) - 20 points
        if contact_info['linkedin'] or contact_info['github']:
            score += 20
        
        return score
    
    def _get_missing_sections(self, sections_found: List[str]) -> List[str]:
        """Get list of missing essential sections"""
        missing = []
        for section in self.essential_sections.keys():
            if section not in sections_found:
                missing.append(section)
        return missing
    
    def _get_essential_breakdown(self, sections_found: List[str], 
                                 section_content: Dict[str, str]) -> Dict[str, Dict]:
        """Get detailed breakdown of essential sections"""
        breakdown = {}
        
        for section in self.essential_sections.keys():
            if section in sections_found:
                content = section_content.get(section, '')
                word_count = len(content.split()) if content else 0
                
                breakdown[section] = {
                    'present': True,
                    'word_count': word_count,
                    'status': 'complete' if word_count > 20 else 'needs_more_detail'
                }
            else:
                breakdown[section] = {
                    'present': False,
                    'word_count': 0,
                    'status': 'missing'
                }
        
        return breakdown
    
    def _generate_recommendations(self, sections_found: List[str], 
                                 section_content: Dict[str, str],
                                 contact_score: float,
                                 length_check: Dict) -> List[str]:
        """
        Generate actionable recommendations
        
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        # Check missing essential sections
        missing = self._get_missing_sections(sections_found)
        if missing:
            recommendations.append(
                f"Add missing essential sections: {', '.join(missing).upper()}"
            )
        
        # Check contact info
        if contact_score < 100:
            if contact_score < 80:
                recommendations.append(
                    "Add complete contact information (email and phone number)"
                )
            else:
                recommendations.append(
                    "Consider adding LinkedIn or GitHub profile for better visibility"
                )
        
        # Check section content
        for section, content in section_content.items():
            if section in self.essential_sections:
                word_count = len(content.split())
                min_words = {
                    'contact': 10,
                    'experience': 50,
                    'education': 20,
                    'skills': 15
                }.get(section, 20)
                
                if word_count < min_words:
                    recommendations.append(
                        f"Expand {section.upper()} section with more details (currently {word_count} words, needs at least {min_words})"
                    )
        
        # Check optional sections
        optional_present = [s for s in sections_found if s in self.optional_sections]
        if len(optional_present) < 2:
            suggestions = [s for s in ['summary', 'projects', 'certifications'] if s not in sections_found]
            if suggestions:
                recommendations.append(
                    f"Consider adding optional sections like: {', '.join(suggestions[:2]).upper()}"
                )
        
        # Check length
        if length_check['status'] in ['too_short', 'too_long']:
            recommendations.append(length_check['recommendation'])
        
        # If no recommendations, add positive feedback
        if not recommendations:
            recommendations.append("Resume has all essential sections with good content!")
        
        return recommendations


# Test function
def test_completeness_analyzer():
    """Test completeness analyzer"""
    analyzer = CompletenessAnalyzer()
    
    print("=== Testing Completeness Analyzer ===\n")
    
    # Sample resume with some sections
    sample_resume = """
    John Doe
    Software Engineer
    john.doe@email.com | (123) 456-7890 | linkedin.com/in/johndoe
    
    PROFESSIONAL SUMMARY
    Experienced software engineer with 5 years in backend development and cloud technologies.
    
    WORK EXPERIENCE
    Senior Software Developer at TechCorp Inc. (2020 - Present)
    - Led development of microservices architecture serving 1M+ users
    - Improved system performance by 40% through optimization
    - Managed team of 5 junior developers
    - Implemented CI/CD pipelines reducing deployment time by 60%
    
    Software Engineer at StartupXYZ (2018 - 2020)
    - Developed REST APIs using Python Django
    - Built data processing pipelines handling 10TB+ data
    - Collaborated with cross-functional teams
    
    EDUCATION
    Bachelor of Science in Computer Science
    University of Technology, 2018
    GPA: 3.8/4.0
    
    SKILLS
    Languages: Python, Java, JavaScript, SQL, Go
    Frameworks: Django, Flask, React, Node.js
    Tools: Docker, Kubernetes, AWS, Git, Jenkins
    Databases: PostgreSQL, MongoDB, Redis
    
    CERTIFICATIONS
    - AWS Certified Solutions Architect
    - Certified Kubernetes Administrator
    """
    
    # Analyze
    result = analyzer.analyze(sample_resume)
    
    print(f"\n{'='*50}")
    print(f"COMPLETENESS ANALYSIS RESULTS")
    print(f"{'='*50}")
    print(f"\n📊 Overall Score: {result['overall_score']:.1f}/100")
    print(f"\n📋 Component Scores:")
    print(f"   - Essential Sections: {result['essential_sections_score']:.1f}/100")
    print(f"   - Optional Sections: {result['optional_sections_score']:.1f}/100")
    print(f"   - Contact Info: {result['contact_info_score']:.1f}/100")
    print(f"   - Length: {result['length_score']:.1f}/100")
    
    print(f"\n✅ Sections Present: {', '.join(result['present_sections'])}")
    
    if result['missing_sections']:
        print(f"\n❌ Missing Sections: {', '.join(result['missing_sections'])}")
    
    print(f"\n💡 Recommendations:")
    for i, rec in enumerate(result['recommendations'], 1):
        print(f"   {i}. {rec}")
    
    print(f"\n📈 Details:")
    print(f"   - Total Sections: {result['details']['total_sections']}")
    print(f"   - Word Count: {result['details']['word_count']}")
    print(f"   - Length Status: {result['details']['length_status']}")


if __name__ == "__main__":
    test_completeness_analyzer()
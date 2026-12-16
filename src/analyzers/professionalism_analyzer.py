"""
Professionalism Analyzer Module
Analyzes resume professionalism, formatting, and presentation quality
"""

import sys
import os
import re

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import Dict, List
from utils.validators import ResumeValidator
from extractors.section_parser import SectionParser


class ProfessionalismAnalyzer:
    """
    Analyzes resume professionalism and presentation
    """
    
    def __init__(self):
        self.validator = ResumeValidator()
        self.parser = SectionParser()
    
    def analyze(self, text: str, section_data: Dict = None) -> Dict[str, any]:
        """
        Analyze resume professionalism
        
        Args:
            text: Full resume text
            section_data: Pre-parsed section data (optional)
            
        Returns:
            Dictionary with professionalism scores and details
        """
        result = {
            'overall_score': 0,
            'formatting_score': 0,
            'language_quality_score': 0,
            'contact_validity_score': 0,
            'consistency_score': 0,
            'recommendations': [],
            'details': {}
        }
        
        # Parse sections if not provided
        if section_data is None:
            section_data = self.parser.parse(text)
        
        # 1. Formatting Quality (30% weight)
        formatting_result = self._analyze_formatting(text, section_data)
        result['formatting_score'] = formatting_result['score']
        result['details']['formatting'] = formatting_result
        
        # 2. Language Quality (30% weight)
        language_result = self._analyze_language_quality(text)
        result['language_quality_score'] = language_result['score']
        result['details']['language'] = language_result
        
        # 3. Contact Information Validity (20% weight)
        contact_result = self._analyze_contact_validity(text)
        result['contact_validity_score'] = contact_result['score']
        result['details']['contact'] = contact_result
        
        # 4. Consistency (20% weight)
        consistency_result = self._analyze_consistency(text, section_data)
        result['consistency_score'] = consistency_result['score']
        result['details']['consistency'] = consistency_result
        
        # Calculate overall score
        result['overall_score'] = (
            result['formatting_score'] * 0.30 +
            result['language_quality_score'] * 0.30 +
            result['contact_validity_score'] * 0.20 +
            result['consistency_score'] * 0.20
        )
        
        # Generate recommendations
        result['recommendations'] = self._generate_recommendations(result)
        
        print(f"✓ Professionalism Analysis: {result['overall_score']:.1f}/100")
        
        return result
    
    def _analyze_formatting(self, text: str, section_data: Dict) -> Dict[str, any]:
        """
        Analyze formatting quality
        
        Returns:
            Dictionary with formatting analysis
        """
        result = {
            'score': 0,
            'has_sections': False,
            'section_headers_clear': False,
            'uses_bullets': False,
            'appropriate_spacing': False,
            'issues': []
        }
        
        lines = text.split('\n')
        
        # 1. Check if sections are present (30 points)
        sections_found = section_data.get('sections_found', [])
        result['has_sections'] = len(sections_found) >= 3
        if result['has_sections']:
            result['score'] += 30
        else:
            result['issues'].append("Resume needs clear section headers")
        
        # 2. Check for section headers (20 points)
        # Headers should be capitalized or have distinctive formatting
        header_patterns = [
            r'^[A-Z\s]{5,}$',  # ALL CAPS
            r'^[A-Z][a-z]+(\s+[A-Z][a-z]+)*$'  # Title Case
        ]
        
        clear_headers = 0
        for line in lines:
            line_stripped = line.strip()
            if line_stripped:
                for pattern in header_patterns:
                    if re.match(pattern, line_stripped) and len(line_stripped) < 50:
                        clear_headers += 1
                        break
        
        result['section_headers_clear'] = clear_headers >= 3
        if result['section_headers_clear']:
            result['score'] += 20
        else:
            result['issues'].append("Section headers should be clearly formatted (ALL CAPS or Title Case)")
        
        # 3. Check for bullet points (20 points)
        bullet_count = len([line for line in lines if re.match(r'^\s*[•\-\*\+]', line)])
        result['uses_bullets'] = bullet_count >= 3
        if result['uses_bullets']:
            result['score'] += 20
        else:
            result['issues'].append("Use bullet points for better readability")
        
        # 4. Check spacing (15 points)
        # Good spacing: not too many consecutive empty lines, not too dense
        empty_lines = sum(1 for line in lines if not line.strip())
        total_lines = len(lines)
        
        if total_lines > 0:
            empty_ratio = empty_lines / total_lines
            # Ideal ratio: 10-30% empty lines
            if 0.10 <= empty_ratio <= 0.30:
                result['appropriate_spacing'] = True
                result['score'] += 15
            elif 0.05 <= empty_ratio < 0.10 or 0.30 < empty_ratio <= 0.40:
                result['score'] += 10
            else:
                if empty_ratio < 0.05:
                    result['issues'].append("Resume is too dense; add spacing between sections")
                else:
                    result['issues'].append("Too much white space; make content more compact")
        
        # 5. Check line length consistency (15 points)
        non_empty_lines = [line for line in lines if line.strip()]
        if non_empty_lines:
            line_lengths = [len(line) for line in non_empty_lines]
            avg_length = sum(line_lengths) / len(line_lengths)
            
            # Good formatting has relatively consistent line lengths (not too variable)
            if 40 <= avg_length <= 100:
                result['score'] += 15
            elif 30 <= avg_length < 40 or 100 < avg_length <= 120:
                result['score'] += 10
        
        return result
    
    def _analyze_language_quality(self, text: str) -> Dict[str, any]:
        """
        Analyze professional language quality
        
        Returns:
            Dictionary with language quality analysis
        """
        result = {
            'score': 0,
            'no_slang': True,
            'professional_tone': True,
            'appropriate_length': True,
            'no_excessive_pronouns': True,
            'issues': []
        }
        
        text_lower = text.lower()
        
        # 1. Check for slang/informal language (25 points)
        slang_words = [
            'gonna', 'wanna', 'gotta', 'yeah', 'yep', 'nope', 
            'kinda', 'sorta', 'dunno', 'ain\'t', 'lol', 'btw'
        ]
        
        found_slang = [word for word in slang_words if word in text_lower]
        if not found_slang:
            result['score'] += 25
        else:
            result['no_slang'] = False
            result['issues'].append(f"Remove informal language: {', '.join(found_slang)}")
        
        # 2. Check for professional tone (25 points)
        # Avoid overly casual phrases
        casual_phrases = [
            'i think', 'i believe', 'pretty good', 'really great',
            'awesome', 'super', 'very passionate', 'tons of'
        ]
        
        found_casual = [phrase for phrase in casual_phrases if phrase in text_lower]
        if len(found_casual) <= 1:
            result['score'] += 25
        else:
            result['professional_tone'] = False
            result['issues'].append("Use more professional language; avoid casual phrases")
        
        # 3. Check sentence length appropriateness (25 points)
        sentences = [s for s in re.split(r'[.!?]+', text) if s.strip()]
        if sentences:
            avg_words_per_sentence = sum(len(s.split()) for s in sentences) / len(sentences)
            
            # Good range: 10-20 words per sentence
            if 10 <= avg_words_per_sentence <= 20:
                result['score'] += 25
                result['appropriate_length'] = True
            elif 8 <= avg_words_per_sentence < 10 or 20 < avg_words_per_sentence <= 25:
                result['score'] += 18
            else:
                if avg_words_per_sentence < 8:
                    result['issues'].append("Sentences are too short; provide more detail")
                else:
                    result['issues'].append("Sentences are too long; break them into shorter ones")
                result['appropriate_length'] = False
        
        # 4. Check personal pronouns (25 points)
        pronouns = self.validator.detect_personal_pronouns(text)
        if not pronouns['excessive']:
            result['score'] += 25
        else:
            result['no_excessive_pronouns'] = False
            result['issues'].append(f"Reduce personal pronouns (I/me/my: {pronouns['total']} times)")
        
        return result
    
    def _analyze_contact_validity(self, text: str) -> Dict[str, any]:
        """
        Analyze validity of contact information
        
        Returns:
            Dictionary with contact validity analysis
        """
        result = {
            'score': 0,
            'valid_email': False,
            'valid_phone': False,
            'has_linkedin': False,
            'has_portfolio': False,
            'issues': []
        }
        
        # Extract contact information
        contact_info = self.parser.extract_contact_info(text)
        
        # 1. Email validation (40 points)
        if contact_info['email']:
            if self.validator.validate_email(contact_info['email']):
                result['valid_email'] = True
                result['score'] += 40
            else:
                result['issues'].append(f"Invalid email format: {contact_info['email']}")
        else:
            result['issues'].append("No email address found")
        
        # 2. Phone validation (40 points)
        if contact_info['phone']:
            if self.validator.validate_phone(contact_info['phone']):
                result['valid_phone'] = True
                result['score'] += 40
            else:
                result['issues'].append(f"Invalid phone format: {contact_info['phone']}")
        else:
            result['issues'].append("No phone number found")
        
        # 3. LinkedIn presence (10 points)
        if contact_info['linkedin']:
            result['has_linkedin'] = True
            result['score'] += 10
        
        # 4. GitHub/Portfolio (10 points)
        if contact_info['github']:
            result['has_portfolio'] = True
            result['score'] += 10
        
        return result
    
    def _analyze_consistency(self, text: str, section_data: Dict) -> Dict[str, any]:
        """
        Analyze formatting consistency
        
        Returns:
            Dictionary with consistency analysis
        """
        result = {
            'score': 0,
            'consistent_bullets': False,
            'consistent_dates': False,
            'consistent_spacing': False,
            'issues': []
        }
        
        # Use validator's consistency check
        consistency = self.validator.check_consistency(text)
        
        # 1. Bullet point consistency (35 points)
        if consistency['bullet_consistency'] >= 0.8:
            result['consistent_bullets'] = True
            result['score'] += 35
        else:
            result['issues'].append(f"Use consistent bullet style (found {consistency['unique_bullet_styles']} different styles)")
        
        # 2. Date format consistency (35 points)
        if consistency['date_consistency'] >= 0.8:
            result['consistent_dates'] = True
            result['score'] += 35
        else:
            result['issues'].append("Use consistent date format throughout (e.g., 'Jan 2020' or '01/2020')")
        
        # 3. Section order (30 points)
        sections_found = section_data.get('sections_found', [])
        order_validation = self.validator.validate_section_order(sections_found)
        
        if order_validation['good_order']:
            result['consistent_spacing'] = True
            result['score'] += 30
        else:
            result['issues'].append("Consider reordering sections (Contact, Experience, Education, Skills should come first)")
        
        return result
    
    def _generate_recommendations(self, analysis: Dict) -> List[str]:
        """
        Generate professionalism recommendations
        
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        # Collect all issues from sub-analyses
        all_issues = []
        
        if analysis['details']['formatting']['issues']:
            all_issues.extend(analysis['details']['formatting']['issues'])
        
        if analysis['details']['language']['issues']:
            all_issues.extend(analysis['details']['language']['issues'])
        
        if analysis['details']['contact']['issues']:
            all_issues.extend(analysis['details']['contact']['issues'])
        
        if analysis['details']['consistency']['issues']:
            all_issues.extend(analysis['details']['consistency']['issues'])
        
        # Convert issues to recommendations
        recommendations.extend(all_issues)
        
        # Add priority recommendations based on scores
        if analysis['formatting_score'] < 60:
            recommendations.insert(0, "🔴 PRIORITY: Improve resume formatting with clear sections and bullet points")
        
        if analysis['contact_validity_score'] < 80:
            recommendations.insert(0, "🔴 PRIORITY: Add valid contact information (email and phone)")
        
        # Positive feedback
        if analysis['overall_score'] >= 85:
            recommendations.append("✓ Excellent professional presentation!")
        elif analysis['overall_score'] >= 70:
            recommendations.append("Good professional quality with room for minor improvements")
        
        # Remove duplicates while preserving order
        seen = set()
        unique_recommendations = []
        for rec in recommendations:
            if rec not in seen:
                seen.add(rec)
                unique_recommendations.append(rec)
        
        return unique_recommendations


# Test function
def test_professionalism_analyzer():
    """Test professionalism analyzer"""
    analyzer = ProfessionalismAnalyzer()
    
    print("=== Testing Professionalism Analyzer ===\n")
    
    # Sample resume
    sample_resume = """
    JOHN DOE
    Software Engineer
    john.doe@email.com | (123) 456-7890 | linkedin.com/in/johndoe
    
    PROFESSIONAL SUMMARY
    Experienced software engineer with 5 years in backend development.
    
    WORK EXPERIENCE
    
    Senior Software Developer at TechCorp Inc.
    Jan 2020 - Present
    • Led development of microservices architecture serving 1M+ users
    • Improved system performance by 40% through optimization
    • Managed team of 5 junior developers
    
    Software Engineer at StartupXYZ
    Jun 2018 - Dec 2020
    • Developed REST APIs using Python Django
    • Built data processing pipelines handling 10TB+ data
    • Collaborated with cross-functional teams
    
    EDUCATION
    
    Bachelor of Science in Computer Science
    University of Technology, 2018
    GPA: 3.8/4.0
    
    SKILLS
    
    Languages: Python, Java, JavaScript, SQL
    Frameworks: Django, Flask, React, Node.js
    Tools: Docker, Kubernetes, AWS, Git
    """
    
    # Analyze
    result = analyzer.analyze(sample_resume)
    
    print(f"\n{'='*50}")
    print(f"PROFESSIONALISM ANALYSIS RESULTS")
    print(f"{'='*50}")
    print(f"\n📊 Overall Score: {result['overall_score']:.1f}/100")
    print(f"\n📋 Component Scores:")
    print(f"   - Formatting: {result['formatting_score']:.1f}/100")
    print(f"   - Language Quality: {result['language_quality_score']:.1f}/100")
    print(f"   - Contact Validity: {result['contact_validity_score']:.1f}/100")
    print(f"   - Consistency: {result['consistency_score']:.1f}/100")
    
    print(f"\n✅ Formatting Checks:")
    fmt = result['details']['formatting']
    print(f"   - Has Clear Sections: {'✓' if fmt['has_sections'] else '✗'}")
    print(f"   - Clear Section Headers: {'✓' if fmt['section_headers_clear'] else '✗'}")
    print(f"   - Uses Bullet Points: {'✓' if fmt['uses_bullets'] else '✗'}")
    print(f"   - Appropriate Spacing: {'✓' if fmt['appropriate_spacing'] else '✗'}")
    
    print(f"\n✅ Language Quality:")
    lang = result['details']['language']
    print(f"   - No Slang: {'✓' if lang['no_slang'] else '✗'}")
    print(f"   - Professional Tone: {'✓' if lang['professional_tone'] else '✗'}")
    print(f"   - No Excessive Pronouns: {'✓' if lang['no_excessive_pronouns'] else '✗'}")
    
    print(f"\n✅ Contact Information:")
    contact = result['details']['contact']
    print(f"   - Valid Email: {'✓' if contact['valid_email'] else '✗'}")
    print(f"   - Valid Phone: {'✓' if contact['valid_phone'] else '✗'}")
    print(f"   - Has LinkedIn: {'✓' if contact['has_linkedin'] else '✗'}")
    
    if result['recommendations']:
        print(f"\n💡 Recommendations:")
        for i, rec in enumerate(result['recommendations'], 1):
            print(f"   {i}. {rec}")


if __name__ == "__main__":
    test_professionalism_analyzer()
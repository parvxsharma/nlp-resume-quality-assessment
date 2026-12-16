"""
Validators Module
Contains validation functions for email, phone, grammar checking, etc.
"""

import re
from typing import Dict, List, Tuple
import language_tool_python
import warnings

warnings.filterwarnings('ignore')


class ResumeValidator:
    """
    Validates various aspects of resume content
    """
    
    def __init__(self):
        """Initialize language tool for grammar checking"""
        try:
            # Initialize LanguageTool for grammar checking
            self.grammar_tool = language_tool_python.LanguageTool('en-US')
            print("✓ Grammar checking tool initialized")
        except Exception as e:
            print(f"⚠ Grammar tool initialization warning: {e}")
            self.grammar_tool = None
    
    def validate_email(self, email: str) -> bool:
        """
        Validate email format
        
        Args:
            email: Email address
            
        Returns:
            True if valid, False otherwise
        """
        if not email:
            return False
        
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    def validate_phone(self, phone: str) -> bool:
        """
        Validate phone number format
        
        Args:
            phone: Phone number
            
        Returns:
            True if valid, False otherwise
        """
        if not phone:
            return False
        
        # Remove common separators
        phone_clean = re.sub(r'[\s\-\(\)\.]', '', phone)
        
        # Check if it's a valid length (10-15 digits)
        return bool(re.match(r'^\+?\d{10,15}$', phone_clean))
    
    def validate_url(self, url: str) -> bool:
        """
        Validate URL format (for LinkedIn, GitHub, portfolio)
        
        Args:
            url: URL string
            
        Returns:
            True if valid, False otherwise
        """
        if not url:
            return False
        
        pattern = r'^(https?://)?(www\.)?[a-zA-Z0-9-]+\.[a-zA-Z]{2,}(/.*)?$'
        return bool(re.match(pattern, url))
    
    def check_grammar(self, text: str, max_errors_to_show: int = 10) -> Dict[str, any]:
        """
        Check text for grammar and spelling errors
        
        Args:
            text: Text to check
            max_errors_to_show: Maximum number of errors to return in detail
            
        Returns:
            Dictionary with error count, error rate, and detailed errors
        """
        result = {
            'total_errors': 0,
            'error_rate': 0.0,
            'errors': [],
            'success': False
        }
        
        if not self.grammar_tool or not text:
            result['success'] = False
            return result
        
        try:
            # Check grammar
            matches = self.grammar_tool.check(text)
            
            result['total_errors'] = len(matches)
            
            # Calculate error rate (errors per 100 words)
            word_count = len(text.split())
            result['error_rate'] = (result['total_errors'] / max(word_count, 1)) * 100
            
            # Extract detailed errors (limited)
            for match in matches[:max_errors_to_show]:
                error_detail = {
                    'message': match.message,
                    'context': match.context,
                    'suggestions': match.replacements[:3] if match.replacements else [],
                    'rule_id': match.ruleId,
                    'category': match.category
                }
                result['errors'].append(error_detail)
            
            result['success'] = True
            
        except Exception as e:
            print(f"✗ Grammar check error: {e}")
            result['success'] = False
        
        return result
    
    def check_spelling_errors(self, text: str) -> int:
        """
        Quick check for spelling errors
        
        Args:
            text: Text to check
            
        Returns:
            Approximate count of spelling errors
        """
        if not self.grammar_tool or not text:
            return 0
        
        try:
            matches = self.grammar_tool.check(text)
            # Filter for spelling-related errors
            spelling_errors = [m for m in matches if 'spell' in m.ruleId.lower() or 'typo' in m.ruleId.lower()]
            return len(spelling_errors)
        except:
            return 0
    
    def detect_buzzwords(self, text: str) -> List[str]:
        """
        Detect overused buzzwords and clichés
        
        Args:
            text: Text to check
            
        Returns:
            List of found buzzwords
        """
        # Common resume buzzwords to avoid
        buzzwords = [
            'synergy', 'leverage', 'disrupt', 'ninja', 'rockstar', 'guru',
            'passionate', 'hardworking', 'team player', 'think outside the box',
            'go-getter', 'dynamic', 'results-driven', 'best of breed',
            'low-hanging fruit', 'paradigm shift', 'game changer'
        ]
        
        text_lower = text.lower()
        found_buzzwords = []
        
        for buzzword in buzzwords:
            if buzzword in text_lower:
                found_buzzwords.append(buzzword)
        
        return found_buzzwords
    
    def detect_personal_pronouns(self, text: str) -> Dict[str, any]:
        """
        Detect excessive use of personal pronouns (I, me, my)
        Resumes should minimize these
        
        Args:
            text: Text to check
            
        Returns:
            Dictionary with pronoun counts
        """
        pronouns = {
            'I': len(re.findall(r'\bI\b', text)),
            'me': len(re.findall(r'\bme\b', text, re.IGNORECASE)),
            'my': len(re.findall(r'\bmy\b', text, re.IGNORECASE)),
            'mine': len(re.findall(r'\bmine\b', text, re.IGNORECASE))
        }
        
        total_pronouns = sum(pronouns.values())
        word_count = len(text.split())
        pronoun_ratio = total_pronouns / max(word_count, 1)
        
        return {
            'counts': pronouns,
            'total': total_pronouns,
            'ratio': pronoun_ratio,
            'excessive': pronoun_ratio > 0.02  # More than 2% is excessive
        }
    
    def validate_date_format(self, date_str: str) -> bool:
        """
        Validate common date formats in resumes
        
        Args:
            date_str: Date string
            
        Returns:
            True if valid format
        """
        # Common resume date patterns
        patterns = [
            r'\b\d{4}\b',  # 2020
            r'\b\d{4}\s*[-–]\s*\d{4}\b',  # 2020-2023
            r'\b\d{4}\s*[-–]\s*Present\b',  # 2020-Present
            r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}\b',  # Jan 2020
            r'\b\d{1,2}/\d{4}\b',  # 01/2020
        ]
        
        for pattern in patterns:
            if re.search(pattern, date_str, re.IGNORECASE):
                return True
        
        return False
    
    def check_consistency(self, text: str) -> Dict[str, any]:
        """
        Check for consistency in formatting
        
        Args:
            text: Resume text
            
        Returns:
            Dictionary with consistency scores
        """
        lines = text.split('\n')
        
        # Check bullet point consistency
        bullet_styles = []
        for line in lines:
            if re.match(r'^\s*[•\-\*]', line):
                bullet_styles.append(line.strip()[0])
        
        unique_bullets = len(set(bullet_styles))
        bullet_consistency = 1.0 if unique_bullets <= 1 else 0.5
        
        # Check date format consistency
        dates = re.findall(r'\b\d{4}(?:\s*[-–]\s*(?:\d{4}|Present))?\b', text, re.IGNORECASE)
        date_formats = [len(d.split()) for d in dates]
        date_consistency = 1.0 if len(set(date_formats)) <= 1 else 0.7
        
        return {
            'bullet_consistency': bullet_consistency,
            'date_consistency': date_consistency,
            'overall_consistency': (bullet_consistency + date_consistency) / 2,
            'unique_bullet_styles': unique_bullets,
            'total_bullets': len(bullet_styles)
        }
    
    def check_resume_length(self, text: str) -> Dict[str, any]:
        """
        Check if resume length is appropriate
        
        Args:
            text: Resume text
            
        Returns:
            Dictionary with length analysis
        """
        word_count = len(text.split())
        
        # Ideal resume length: 400-800 words (1-2 pages)
        if 400 <= word_count <= 800:
            status = 'optimal'
            score = 100
        elif 300 <= word_count < 400:
            status = 'slightly_short'
            score = 80
        elif 800 < word_count <= 1000:
            status = 'slightly_long'
            score = 85
        elif word_count < 300:
            status = 'too_short'
            score = 60
        else:
            status = 'too_long'
            score = 70
        
        return {
            'word_count': word_count,
            'status': status,
            'score': score,
            'recommendation': self._get_length_recommendation(status)
        }
    
    def _get_length_recommendation(self, status: str) -> str:
        """Get recommendation based on length status"""
        recommendations = {
            'optimal': 'Resume length is ideal.',
            'slightly_short': 'Consider adding more details about your achievements.',
            'slightly_long': 'Consider condensing some sections.',
            'too_short': 'Resume is too brief. Add more details about experience and skills.',
            'too_long': 'Resume is too lengthy. Focus on most relevant information.'
        }
        return recommendations.get(status, '')
    
    def validate_section_order(self, sections: List[str]) -> Dict[str, any]:
        """
        Validate if sections are in a logical order
        
        Args:
            sections: List of section names in order
            
        Returns:
            Dictionary with order validation
        """
        # Ideal order for resume sections
        ideal_order = [
            'contact', 'summary', 'experience', 'education', 
            'skills', 'projects', 'certifications', 'awards'
        ]
        
        # Check if important sections come early
        important_sections = ['contact', 'experience', 'education', 'skills']
        important_positions = []
        
        for section in important_sections:
            if section in sections:
                important_positions.append(sections.index(section))
        
        # All important sections should be in first 5 positions
        good_order = all(pos < 5 for pos in important_positions)
        
        return {
            'good_order': good_order,
            'important_sections_early': len([p for p in important_positions if p < 5]),
            'total_important': len(important_positions),
            'recommendation': 'Section order is appropriate.' if good_order else 'Consider moving key sections (Experience, Education, Skills) earlier.'
        }


# Test function
def test_validators():
    """Test validator functions"""
    validator = ResumeValidator()
    
    print("=== Testing Resume Validator ===\n")
    
    # Test email validation
    print("✓ Email Validation:")
    print(f"   john.doe@email.com: {validator.validate_email('john.doe@email.com')}")
    print(f"   invalid-email: {validator.validate_email('invalid-email')}")
    
    # Test phone validation
    print("\n✓ Phone Validation:")
    print(f"   (123) 456-7890: {validator.validate_phone('(123) 456-7890')}")
    print(f"   12345: {validator.validate_phone('12345')}")
    
    # Test grammar checking
    sample_text = "I has worked on many project. My experience include Python and Java."
    print("\n✓ Grammar Check:")
    grammar_result = validator.check_grammar(sample_text)
    if grammar_result['success']:
        print(f"   Total errors: {grammar_result['total_errors']}")
        print(f"   Error rate: {grammar_result['error_rate']:.2f} per 100 words")
    
    # Test buzzwords
    buzzword_text = "I am a passionate rockstar developer who thinks outside the box"
    buzzwords = validator.detect_buzzwords(buzzword_text)
    print(f"\n✓ Buzzwords found: {buzzwords}")
    
    # Test pronouns
    pronoun_text = "I developed software. My skills include Python. I worked on my projects."
    pronouns = validator.detect_personal_pronouns(pronoun_text)
    print(f"\n✓ Personal Pronouns:")
    print(f"   Total: {pronouns['total']}")
    print(f"   Excessive: {pronouns['excessive']}")
    
    # Test length check
    length_result = validator.check_resume_length(sample_text * 20)
    print(f"\n✓ Length Check:")
    print(f"   Word count: {length_result['word_count']}")
    print(f"   Status: {length_result['status']}")
    print(f"   Score: {length_result['score']}")


if __name__ == "__main__":
    test_validators()
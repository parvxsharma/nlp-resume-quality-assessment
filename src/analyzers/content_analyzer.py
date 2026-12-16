"""
Content Analyzer Module
Analyzes resume content quality including action verbs, achievements, grammar
"""

import sys
import os
import json

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import Dict, List
from utils.nlp_utils import NLPProcessor
from utils.validators import ResumeValidator


class ContentAnalyzer:
    """
    Analyzes resume content quality
    """
    
    def __init__(self):
        self.nlp = NLPProcessor()
        self.validator = ResumeValidator()
        
        # Load action verbs
        self.action_verbs = self._load_action_verbs()
        
    def _load_action_verbs(self) -> List[str]:
        """Load action verbs from JSON file"""
        try:
            # Try to load from data directory
            json_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 
                                    'data', 'keywords', 'action_verbs.json')
            
            if os.path.exists(json_path):
                with open(json_path, 'r') as f:
                    data = json.load(f)
                    # Flatten all categories into one list
                    all_verbs = []
                    for category_verbs in data.values():
                        all_verbs.extend(category_verbs)
                    return all_verbs
            else:
                print("⚠ Action verbs file not found, using default list")
                return self._get_default_action_verbs()
        except Exception as e:
            print(f"⚠ Error loading action verbs: {e}")
            return self._get_default_action_verbs()
    
    def _get_default_action_verbs(self) -> List[str]:
        """Default action verbs if file not found"""
        return [
            'led', 'managed', 'developed', 'created', 'designed', 'implemented',
            'achieved', 'improved', 'increased', 'reduced', 'analyzed', 'built',
            'coordinated', 'directed', 'established', 'launched', 'optimized',
            'organized', 'planned', 'presented', 'solved', 'trained', 'supervised'
        ]
    
    def analyze(self, text: str, section_content: Dict[str, str] = None) -> Dict[str, any]:
        """
        Analyze resume content quality
        
        Args:
            text: Full resume text
            section_content: Dictionary of section content (optional)
            
        Returns:
            Dictionary with content quality scores and details
        """
        result = {
            'overall_score': 0,
            'action_verbs_score': 0,
            'achievements_score': 0,
            'grammar_score': 0,
            'writing_quality_score': 0,
            'bullet_points_score': 0,
            'recommendations': [],
            'details': {}
        }
        
        # Focus on experience section for most metrics
        experience_text = section_content.get('experience', text) if section_content else text
        
        # 1. Action Verbs Analysis (25% weight)
        action_verb_result = self._analyze_action_verbs(experience_text)
        result['action_verbs_score'] = action_verb_result['score']
        result['details']['action_verbs'] = action_verb_result
        
        # 2. Quantifiable Achievements (30% weight)
        achievements_result = self._analyze_achievements(experience_text)
        result['achievements_score'] = achievements_result['score']
        result['details']['achievements'] = achievements_result
        
        # 3. Grammar and Spelling (25% weight)
        grammar_result = self._analyze_grammar(text)
        result['grammar_score'] = grammar_result['score']
        result['details']['grammar'] = grammar_result
        
        # 4. Writing Quality (10% weight)
        writing_result = self._analyze_writing_quality(text)
        result['writing_quality_score'] = writing_result['score']
        result['details']['writing_quality'] = writing_result
        
        # 5. Bullet Points (10% weight)
        bullet_result = self._analyze_bullet_points(experience_text)
        result['bullet_points_score'] = bullet_result['score']
        result['details']['bullet_points'] = bullet_result
        
        # Calculate overall score
        result['overall_score'] = (
            result['action_verbs_score'] * 0.25 +
            result['achievements_score'] * 0.30 +
            result['grammar_score'] * 0.25 +
            result['writing_quality_score'] * 0.10 +
            result['bullet_points_score'] * 0.10
        )
        
        # Generate recommendations
        result['recommendations'] = self._generate_recommendations(result)
        
        print(f"✓ Content Quality Analysis: {result['overall_score']:.1f}/100")
        
        return result
    
    def _analyze_action_verbs(self, text: str) -> Dict[str, any]:
        """
        Analyze usage of strong action verbs
        
        Returns:
            Dictionary with action verb analysis
        """
        result = {
            'score': 0,
            'total_found': 0,
            'unique_verbs': [],
            'density': 0,
            'examples': []
        }
        
        # Extract action verbs from text
        found_verbs = self.nlp.extract_action_verbs(text, self.action_verbs)
        unique_verbs = list(set(found_verbs))
        
        result['total_found'] = len(found_verbs)
        result['unique_verbs'] = unique_verbs
        result['examples'] = unique_verbs[:10]  # First 10 examples
        
        # Calculate density (action verbs per 100 words)
        word_count = len(text.split())
        result['density'] = (len(found_verbs) / max(word_count, 1)) * 100
        
        # Score based on quantity and diversity
        # Good resume should have 8-15 unique action verbs
        unique_count = len(unique_verbs)
        
        if unique_count >= 12:
            result['score'] = 100
        elif unique_count >= 8:
            result['score'] = 85
        elif unique_count >= 5:
            result['score'] = 70
        elif unique_count >= 3:
            result['score'] = 50
        else:
            result['score'] = 30
        
        return result
    
    def _analyze_achievements(self, text: str) -> Dict[str, any]:
        """
        Analyze quantifiable achievements (numbers, metrics, percentages)
        
        Returns:
            Dictionary with achievement analysis
        """
        result = {
            'score': 0,
            'total_numbers': 0,
            'achievements_found': [],
            'has_metrics': False
        }
        
        # Extract numbers with context
        numbers_with_context = self.nlp.extract_numbers_with_context(text)
        result['total_numbers'] = len(numbers_with_context)
        result['achievements_found'] = numbers_with_context[:5]  # Top 5 examples
        result['has_metrics'] = result['total_numbers'] > 0
        
        # Score based on number of quantifiable achievements
        # Good resume should have 5-10 quantifiable achievements
        num_count = result['total_numbers']
        
        if num_count >= 8:
            result['score'] = 100
        elif num_count >= 5:
            result['score'] = 85
        elif num_count >= 3:
            result['score'] = 70
        elif num_count >= 1:
            result['score'] = 50
        else:
            result['score'] = 20
        
        return result
    
    def _analyze_grammar(self, text: str) -> Dict[str, any]:
        """
        Analyze grammar and spelling
        
        Returns:
            Dictionary with grammar analysis
        """
        result = {
            'score': 0,
            'total_errors': 0,
            'error_rate': 0,
            'major_errors': [],
            'spelling_errors': 0
        }
        
        # Run grammar check
        grammar_check = self.validator.check_grammar(text, max_errors_to_show=5)
        
        if grammar_check['success']:
            result['total_errors'] = grammar_check['total_errors']
            result['error_rate'] = grammar_check['error_rate']
            result['major_errors'] = grammar_check['errors']
            
            # Score based on error rate (errors per 100 words)
            error_rate = grammar_check['error_rate']
            
            if error_rate == 0:
                result['score'] = 100
            elif error_rate <= 1:
                result['score'] = 90
            elif error_rate <= 2:
                result['score'] = 75
            elif error_rate <= 3:
                result['score'] = 60
            elif error_rate <= 5:
                result['score'] = 45
            else:
                result['score'] = 30
        else:
            # If grammar check fails, give neutral score
            result['score'] = 70
            result['total_errors'] = 0
        
        # Check spelling separately
        result['spelling_errors'] = self.validator.check_spelling_errors(text)
        
        return result
    
    def _analyze_writing_quality(self, text: str) -> Dict[str, any]:
        """
        Analyze overall writing quality (buzzwords, pronouns, etc.)
        
        Returns:
            Dictionary with writing quality analysis
        """
        result = {
            'score': 0,
            'buzzwords_found': [],
            'buzzword_count': 0,
            'personal_pronouns': {},
            'excessive_pronouns': False,
            'issues': []
        }
        
        # Check buzzwords
        buzzwords = self.validator.detect_buzzwords(text)
        result['buzzwords_found'] = buzzwords
        result['buzzword_count'] = len(buzzwords)
        
        # Check personal pronouns
        pronouns = self.validator.detect_personal_pronouns(text)
        result['personal_pronouns'] = pronouns['counts']
        result['excessive_pronouns'] = pronouns['excessive']
        
        # Calculate score (start at 100 and deduct for issues)
        score = 100
        
        # Deduct for buzzwords (5 points per buzzword)
        score -= min(len(buzzwords) * 5, 30)
        
        # Deduct for excessive pronouns
        if pronouns['excessive']:
            score -= 20
            result['issues'].append('Excessive use of personal pronouns (I, me, my)')
        
        # Add issues for buzzwords
        if len(buzzwords) > 0:
            result['issues'].append(f"Contains {len(buzzwords)} overused buzzwords")
        
        result['score'] = max(score, 30)  # Minimum 30
        
        return result
    
    def _analyze_bullet_points(self, text: str) -> Dict[str, any]:
        """
        Analyze bullet point usage
        
        Returns:
            Dictionary with bullet point analysis
        """
        result = {
            'score': 0,
            'total_bullets': 0,
            'has_bullets': False,
            'bullet_density': 0
        }
        
        # Count bullets
        bullet_count = self.nlp.detect_bullet_points(text)
        result['total_bullets'] = bullet_count
        result['has_bullets'] = bullet_count > 0
        
        # Calculate density (bullets per 100 words)
        word_count = len(text.split())
        result['bullet_density'] = (bullet_count / max(word_count, 1)) * 100
        
        # Score based on bullet usage
        # Good experience section should have 3-8 bullets per job
        if bullet_count >= 6:
            result['score'] = 100
        elif bullet_count >= 3:
            result['score'] = 85
        elif bullet_count >= 1:
            result['score'] = 60
        else:
            result['score'] = 30
        
        return result
    
    def _generate_recommendations(self, analysis: Dict) -> List[str]:
        """
        Generate content improvement recommendations
        
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        # Action verbs
        if analysis['action_verbs_score'] < 70:
            unique_count = len(analysis['details']['action_verbs']['unique_verbs'])
            recommendations.append(
                f"Use more strong action verbs to start bullet points (found {unique_count}, aim for 8-12)"
            )
        
        # Achievements
        if analysis['achievements_score'] < 70:
            num_count = analysis['details']['achievements']['total_numbers']
            recommendations.append(
                f"Add more quantifiable achievements with numbers/metrics (found {num_count}, aim for 5-8)"
            )
            recommendations.append(
                "Examples: 'Increased sales by 25%', 'Managed team of 5', 'Reduced costs by $50K'"
            )
        
        # Grammar
        if analysis['grammar_score'] < 80:
            error_count = analysis['details']['grammar']['total_errors']
            if error_count > 0:
                recommendations.append(
                    f"Fix {error_count} grammar/spelling errors for a more professional resume"
                )
        
        # Writing quality
        writing = analysis['details']['writing_quality']
        if writing['buzzword_count'] > 0:
            recommendations.append(
                f"Remove {writing['buzzword_count']} buzzwords: {', '.join(writing['buzzwords_found'][:3])}"
            )
        
        if writing['excessive_pronouns']:
            recommendations.append(
                "Reduce use of personal pronouns (I, me, my). Use action verbs to start sentences instead"
            )
        
        # Bullet points
        if analysis['bullet_points_score'] < 70:
            recommendations.append(
                "Format experience descriptions with bullet points for better readability"
            )
        
        # Positive feedback if score is high
        if analysis['overall_score'] >= 85:
            recommendations.append("✓ Excellent content quality! Resume is well-written and impactful.")
        
        return recommendations


# Test function
def test_content_analyzer():
    """Test content analyzer"""
    analyzer = ContentAnalyzer()
    
    print("=== Testing Content Analyzer ===\n")
    
    # Sample experience section
    sample_text = """
    Senior Software Developer at TechCorp Inc. (2020 - Present)
    • Led development of microservices architecture serving 1M+ users
    • Improved system performance by 40% through code optimization
    • Managed and mentored team of 5 junior developers
    • Implemented CI/CD pipelines reducing deployment time by 60%
    • Developed RESTful APIs processing 10K+ requests per second
    
    Software Engineer at StartupXYZ (2018 - 2020)
    • Built data processing pipelines handling 10TB+ daily data
    • Reduced infrastructure costs by $100K annually through optimization
    • Collaborated with cross-functional teams to deliver features
    • Achieved 99.9% system uptime through proactive monitoring
    """
    
    # Analyze
    result = analyzer.analyze(sample_text)
    
    print(f"\n{'='*50}")
    print(f"CONTENT QUALITY ANALYSIS RESULTS")
    print(f"{'='*50}")
    print(f"\n📊 Overall Score: {result['overall_score']:.1f}/100")
    print(f"\n📋 Component Scores:")
    print(f"   - Action Verbs: {result['action_verbs_score']:.1f}/100")
    print(f"   - Achievements: {result['achievements_score']:.1f}/100")
    print(f"   - Grammar: {result['grammar_score']:.1f}/100")
    print(f"   - Writing Quality: {result['writing_quality_score']:.1f}/100")
    print(f"   - Bullet Points: {result['bullet_points_score']:.1f}/100")
    
    print(f"\n🎯 Action Verbs Found ({result['details']['action_verbs']['total_found']}):")
    print(f"   {', '.join(result['details']['action_verbs']['examples'])}")
    
    print(f"\n📈 Quantifiable Achievements ({result['details']['achievements']['total_numbers']}):")
    for achievement in result['details']['achievements']['achievements_found'][:3]:
        print(f"   - {achievement['number']}: {achievement['context'][:60]}...")
    
    if result['details']['grammar']['total_errors'] > 0:
        print(f"\n⚠️  Grammar Errors: {result['details']['grammar']['total_errors']}")
    else:
        print(f"\n✓ No grammar errors detected")
    
    print(f"\n💡 Recommendations:")
    for i, rec in enumerate(result['recommendations'], 1):
        print(f"   {i}. {rec}")


if __name__ == "__main__":
    test_content_analyzer()
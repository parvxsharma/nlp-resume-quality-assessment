"""
Relevance Analyzer Module
Analyzes resume relevance based on skills, keywords, and industry standards
"""

import sys
import os
import json

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import Dict, List, Set
from collections import Counter
from utils.nlp_utils import NLPProcessor


class RelevanceAnalyzer:
    """
    Analyzes resume relevance for job market and specific roles
    """
    
    def __init__(self):
        self.nlp = NLPProcessor()
        
        # Load technical keywords
        self.tech_keywords = self._load_tech_keywords()
        
    def _load_tech_keywords(self) -> Dict[str, List[str]]:
        """Load technical keywords from JSON file"""
        try:
            # Try to load from data directory
            json_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 
                                    'data', 'keywords', 'tech_keywords.json')
            
            if os.path.exists(json_path):
                with open(json_path, 'r') as f:
                    return json.load(f)
            else:
                print("⚠ Tech keywords file not found, using default list")
                return self._get_default_keywords()
        except Exception as e:
            print(f"⚠ Error loading tech keywords: {e}")
            return self._get_default_keywords()
    
    def _get_default_keywords(self) -> Dict[str, List[str]]:
        """Default keywords if file not found"""
        return {
            'programming_languages': ['python', 'java', 'javascript', 'c++', 'sql'],
            'web_technologies': ['react', 'angular', 'node.js', 'django', 'flask'],
            'databases': ['mysql', 'postgresql', 'mongodb', 'redis'],
            'cloud_devops': ['aws', 'azure', 'docker', 'kubernetes', 'ci/cd'],
            'data_science_ml': ['machine learning', 'data analysis', 'tensorflow', 'pandas']
        }
    
    def analyze(self, text: str, section_content: Dict[str, str] = None, 
                target_role: str = None) -> Dict[str, any]:
        """
        Analyze resume relevance
        
        Args:
            text: Full resume text
            section_content: Dictionary of section content (optional)
            target_role: Target job role for specialized analysis (optional)
            
        Returns:
            Dictionary with relevance scores and details
        """
        result = {
            'overall_score': 0,
            'skills_coverage_score': 0,
            'technical_depth_score': 0,
            'industry_keywords_score': 0,
            'experience_relevance_score': 0,
            'recommendations': [],
            'details': {}
        }
        
        # Get skills section if available
        skills_text = section_content.get('skills', '') if section_content else ''
        experience_text = section_content.get('experience', '') if section_content else ''
        
        # Combine for full analysis
        combined_text = f"{skills_text}\n{experience_text}\n{text}"
        
        # 1. Skills Coverage Analysis (35% weight)
        skills_result = self._analyze_skills_coverage(combined_text)
        result['skills_coverage_score'] = skills_result['score']
        result['details']['skills'] = skills_result
        
        # 2. Technical Depth (30% weight)
        depth_result = self._analyze_technical_depth(combined_text)
        result['technical_depth_score'] = depth_result['score']
        result['details']['technical_depth'] = depth_result
        
        # 3. Industry Keywords (20% weight)
        keywords_result = self._analyze_industry_keywords(combined_text)
        result['industry_keywords_score'] = keywords_result['score']
        result['details']['keywords'] = keywords_result
        
        # 4. Experience Relevance (15% weight)
        experience_result = self._analyze_experience_relevance(experience_text)
        result['experience_relevance_score'] = experience_result['score']
        result['details']['experience'] = experience_result
        
        # Calculate overall score
        result['overall_score'] = (
            result['skills_coverage_score'] * 0.35 +
            result['technical_depth_score'] * 0.30 +
            result['industry_keywords_score'] * 0.20 +
            result['experience_relevance_score'] * 0.15
        )
        
        # Generate recommendations
        result['recommendations'] = self._generate_recommendations(result, target_role)
        
        print(f"✓ Relevance Analysis: {result['overall_score']:.1f}/100")
        
        return result
    
    def _analyze_skills_coverage(self, text: str) -> Dict[str, any]:
        """
        Analyze coverage of technical skills across categories
        
        Returns:
            Dictionary with skills coverage analysis
        """
        result = {
            'score': 0,
            'total_skills': 0,
            'skills_by_category': {},
            'missing_categories': [],
            'strong_categories': []
        }
        
        text_lower = text.lower()
        
        # Check each category
        for category, keywords in self.tech_keywords.items():
            found_skills = self.nlp.extract_skills_from_text(text, keywords)
            result['skills_by_category'][category] = {
                'count': len(found_skills),
                'skills': found_skills
            }
            result['total_skills'] += len(found_skills)
        
        # Identify strong and missing categories
        for category, data in result['skills_by_category'].items():
            if data['count'] >= 3:
                result['strong_categories'].append(category)
            elif data['count'] == 0:
                result['missing_categories'].append(category)
        
        # Score based on:
        # - Total unique skills (aim for 10-20)
        # - Category diversity (aim for 3-5 categories)
        total_skills = result['total_skills']
        num_categories_covered = len([c for c in result['skills_by_category'].values() if c['count'] > 0])
        
        # Skills quantity score (0-60 points)
        if total_skills >= 15:
            skills_score = 60
        elif total_skills >= 10:
            skills_score = 50
        elif total_skills >= 6:
            skills_score = 40
        elif total_skills >= 3:
            skills_score = 30
        else:
            skills_score = 15
        
        # Category diversity score (0-40 points)
        if num_categories_covered >= 4:
            diversity_score = 40
        elif num_categories_covered >= 3:
            diversity_score = 30
        elif num_categories_covered >= 2:
            diversity_score = 20
        else:
            diversity_score = 10
        
        result['score'] = skills_score + diversity_score
        
        return result
    
    def _analyze_technical_depth(self, text: str) -> Dict[str, any]:
        """
        Analyze depth of technical knowledge
        
        Returns:
            Dictionary with technical depth analysis
        """
        result = {
            'score': 0,
            'has_frameworks': False,
            'has_tools': False,
            'has_databases': False,
            'has_cloud': False,
            'technical_terms_count': 0,
            'depth_indicators': []
        }
        
        text_lower = text.lower()
        
        # Check for key technical areas
        if self.tech_keywords.get('web_technologies'):
            found = self.nlp.extract_skills_from_text(text, self.tech_keywords['web_technologies'])
            result['has_frameworks'] = len(found) > 0
            if result['has_frameworks']:
                result['depth_indicators'].append(f"Frameworks: {', '.join(found[:3])}")
        
        if self.tech_keywords.get('databases'):
            found = self.nlp.extract_skills_from_text(text, self.tech_keywords['databases'])
            result['has_databases'] = len(found) > 0
            if result['has_databases']:
                result['depth_indicators'].append(f"Databases: {', '.join(found[:3])}")
        
        if self.tech_keywords.get('cloud_devops'):
            found = self.nlp.extract_skills_from_text(text, self.tech_keywords['cloud_devops'])
            result['has_cloud'] = len(found) > 0
            if result['has_cloud']:
                result['depth_indicators'].append(f"Cloud/DevOps: {', '.join(found[:3])}")
        
        # Count technical terms (programming-related words)
        technical_indicators = ['api', 'algorithm', 'architecture', 'backend', 'frontend',
                              'database', 'framework', 'library', 'deployment', 'testing',
                              'optimization', 'performance', 'scalability', 'infrastructure']
        
        for term in technical_indicators:
            if term in text_lower:
                result['technical_terms_count'] += 1
        
        # Scoring
        score = 0
        
        # Award points for each technical area (20 points each)
        if result['has_frameworks']:
            score += 25
        if result['has_databases']:
            score += 25
        if result['has_cloud']:
            score += 25
        
        # Award points for technical terminology (up to 25 points)
        term_score = min(result['technical_terms_count'] * 3, 25)
        score += term_score
        
        result['score'] = min(score, 100)
        
        return result
    
    def _analyze_industry_keywords(self, text: str) -> Dict[str, any]:
        """
        Analyze presence of industry-standard keywords
        
        Returns:
            Dictionary with keyword analysis
        """
        result = {
            'score': 0,
            'certifications_found': [],
            'methodologies_found': [],
            'soft_skills_found': [],
            'total_keywords': 0
        }
        
        # Check for certifications
        if self.tech_keywords.get('certifications'):
            certs = self.nlp.extract_skills_from_text(text, self.tech_keywords['certifications'])
            result['certifications_found'] = certs
        
        # Check for methodologies/processes
        methodologies = ['agile', 'scrum', 'kanban', 'devops', 'ci/cd', 'tdd', 'waterfall']
        found_methodologies = self.nlp.extract_skills_from_text(text, methodologies)
        result['methodologies_found'] = found_methodologies
        
        # Check for soft skills
        if self.tech_keywords.get('soft_skills'):
            soft_skills = self.nlp.extract_skills_from_text(text, self.tech_keywords['soft_skills'])
            result['soft_skills_found'] = soft_skills
        
        result['total_keywords'] = (len(result['certifications_found']) + 
                                   len(result['methodologies_found']) + 
                                   len(result['soft_skills_found']))
        
        # Scoring
        score = 0
        
        # Certifications (0-40 points)
        cert_count = len(result['certifications_found'])
        if cert_count >= 2:
            score += 40
        elif cert_count == 1:
            score += 25
        else:
            score += 10  # Still give some points if no certs but other content is good
        
        # Methodologies (0-30 points)
        method_count = len(result['methodologies_found'])
        if method_count >= 2:
            score += 30
        elif method_count == 1:
            score += 20
        else:
            score += 5
        
        # Soft skills (0-30 points)
        soft_count = len(result['soft_skills_found'])
        if soft_count >= 3:
            score += 30
        elif soft_count >= 2:
            score += 20
        elif soft_count >= 1:
            score += 10
        else:
            score += 5
        
        result['score'] = min(score, 100)
        
        return result
    
    def _analyze_experience_relevance(self, experience_text: str) -> Dict[str, any]:
        """
        Analyze relevance and recency of experience
        
        Returns:
            Dictionary with experience relevance analysis
        """
        result = {
            'score': 0,
            'has_dates': False,
            'recent_experience': False,
            'duration_indicators': [],
            'company_names_found': 0
        }
        
        if not experience_text:
            result['score'] = 50  # Neutral if no experience section
            return result
        
        # Check for dates
        dates = self.nlp.extract_dates(experience_text)
        result['has_dates'] = len(dates) > 0
        result['duration_indicators'] = dates
        
        # Check for recent years (2018+)
        recent_years = ['2018', '2019', '2020', '2021', '2022', '2023', '2024', '2025', 'Present', 'Current']
        result['recent_experience'] = any(year in experience_text for year in recent_years)
        
        # Check for company names (organizations)
        orgs = self.nlp.extract_organizations(experience_text)
        result['company_names_found'] = len(orgs)
        
        # Scoring
        score = 50  # Base score
        
        # Award points for dates (25 points)
        if result['has_dates']:
            score += 25
        
        # Award points for recent experience (15 points)
        if result['recent_experience']:
            score += 15
        
        # Award points for company names (10 points)
        if result['company_names_found'] > 0:
            score += 10
        
        result['score'] = min(score, 100)
        
        return result
    
    def _generate_recommendations(self, analysis: Dict, target_role: str = None) -> List[str]:
        """
        Generate relevance improvement recommendations
        
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        # Skills coverage
        if analysis['skills_coverage_score'] < 70:
            total_skills = analysis['details']['skills']['total_skills']
            recommendations.append(
                f"Add more technical skills (currently {total_skills}, aim for 10-15 relevant skills)"
            )
            
            missing_cats = analysis['details']['skills']['missing_categories']
            if missing_cats and len(missing_cats) <= 3:
                cat_names = ', '.join(missing_cats).replace('_', ' ').title()
                recommendations.append(
                    f"Consider adding skills in: {cat_names}"
                )
        
        # Technical depth
        depth = analysis['details']['technical_depth']
        if analysis['technical_depth_score'] < 70:
            if not depth['has_frameworks']:
                recommendations.append("Mention frameworks/libraries you've used (e.g., React, Django, Spring)")
            if not depth['has_databases']:
                recommendations.append("Include database technologies (e.g., MySQL, MongoDB, PostgreSQL)")
            if not depth['has_cloud']:
                recommendations.append("Add cloud/DevOps tools if applicable (e.g., AWS, Docker, Kubernetes)")
        
        # Industry keywords
        keywords = analysis['details']['keywords']
        if analysis['industry_keywords_score'] < 70:
            if len(keywords['certifications_found']) == 0:
                recommendations.append("Add relevant certifications if you have any (e.g., AWS Certified, PMP)")
            if len(keywords['methodologies_found']) == 0:
                recommendations.append("Mention development methodologies (e.g., Agile, Scrum, CI/CD)")
        
        # Experience relevance
        exp = analysis['details']['experience']
        if analysis['experience_relevance_score'] < 70:
            if not exp['has_dates']:
                recommendations.append("Include dates for work experience (e.g., 2020-2023)")
        
        # Overall feedback
        if analysis['overall_score'] >= 85:
            recommendations.append("✓ Strong technical profile with relevant skills and keywords!")
        elif analysis['overall_score'] >= 70:
            recommendations.append("Good technical foundation. Minor improvements will make it stronger.")
        
        return recommendations


# Test function
def test_relevance_analyzer():
    """Test relevance analyzer"""
    analyzer = RelevanceAnalyzer()
    
    print("=== Testing Relevance Analyzer ===\n")
    
    # Sample resume sections
    sample_skills = """
    Programming Languages: Python, Java, JavaScript, SQL, Go
    Web Technologies: React, Node.js, Django, Flask, Express
    Databases: PostgreSQL, MongoDB, Redis, MySQL
    Cloud & DevOps: AWS, Docker, Kubernetes, Jenkins, Terraform
    Data & ML: Pandas, NumPy, Scikit-learn, TensorFlow
    Tools: Git, JIRA, Confluence, VS Code
    """
    
    sample_experience = """
    Senior Software Engineer at TechCorp (2020 - Present)
    Led development of cloud-based microservices using Python and AWS.
    Implemented CI/CD pipelines and managed containerized deployments.
    
    Software Developer at StartupXYZ (2018 - 2020)
    Built REST APIs and worked with Agile/Scrum methodology.
    """
    
    section_content = {
        'skills': sample_skills,
        'experience': sample_experience
    }
    
    # Analyze
    full_text = sample_skills + "\n" + sample_experience
    result = analyzer.analyze(full_text, section_content)
    
    print(f"\n{'='*50}")
    print(f"RELEVANCE ANALYSIS RESULTS")
    print(f"{'='*50}")
    print(f"\n📊 Overall Score: {result['overall_score']:.1f}/100")
    print(f"\n📋 Component Scores:")
    print(f"   - Skills Coverage: {result['skills_coverage_score']:.1f}/100")
    print(f"   - Technical Depth: {result['technical_depth_score']:.1f}/100")
    print(f"   - Industry Keywords: {result['industry_keywords_score']:.1f}/100")
    print(f"   - Experience Relevance: {result['experience_relevance_score']:.1f}/100")
    
    print(f"\n🎯 Skills Found ({result['details']['skills']['total_skills']}):")
    for category, data in result['details']['skills']['skills_by_category'].items():
        if data['count'] > 0:
            cat_name = category.replace('_', ' ').title()
            print(f"   - {cat_name}: {', '.join(data['skills'][:5])}")
    
    if result['details']['technical_depth']['depth_indicators']:
        print(f"\n💡 Technical Depth Indicators:")
        for indicator in result['details']['technical_depth']['depth_indicators']:
            print(f"   - {indicator}")
    
    print(f"\n📝 Recommendations:")
    for i, rec in enumerate(result['recommendations'], 1):
        print(f"   {i}. {rec}")


if __name__ == "__main__":
    test_relevance_analyzer()
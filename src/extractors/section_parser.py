"""
Section Parser Module
Identifies and extracts different sections from resume text
"""

import re
from typing import Dict, List, Tuple
from collections import defaultdict


class SectionParser:
    """
    Parses resume text to identify standard sections
    """
    
    def __init__(self):
        # Define section headers and their variations
        self.section_patterns = {
            'contact': [
                r'\b(contact|email|phone|address|linkedin|github)\b',
            ],
            'summary': [
                r'\b(summary|profile|objective|about\s+me|professional\s+summary|career\s+objective)\b',
            ],
            'experience': [
                r'\b(experience|work\s+experience|employment|work\s+history|professional\s+experience|career\s+history)\b',
            ],
            'education': [
                r'\b(education|academic|qualification|degree|university|college)\b',
            ],
            'skills': [
                r'\b(skills|technical\s+skills|competencies|expertise|proficiencies|technologies)\b',
            ],
            'projects': [
                r'\b(projects|personal\s+projects|academic\s+projects|portfolio)\b',
            ],
            'certifications': [
                r'\b(certifications?|licenses?|credentials?|training)\b',
            ],
            'awards': [
                r'\b(awards?|honors?|achievements?|accomplishments?|recognition)\b',
            ],
            'languages': [
                r'\b(languages?|linguistic)\b',
            ],
            'publications': [
                r'\b(publications?|papers?|research|articles?)\b',
            ],
            'volunteer': [
                r'\b(volunteer|community|social\s+work)\b',
            ]
        }
        
        # Compile patterns for efficiency
        self.compiled_patterns = {
            section: [re.compile(pattern, re.IGNORECASE) for pattern in patterns]
            for section, patterns in self.section_patterns.items()
        }
    
    def parse(self, text: str) -> Dict[str, any]:
        """
        Parse resume text and identify sections
        
        Args:
            text: Resume text
            
        Returns:
            Dictionary containing:
                - sections_found: List of section names found
                - section_content: Dict mapping section name to content
                - section_positions: Dict mapping section name to line number
                - total_sections: Count of sections found
        """
        result = {
            'sections_found': [],
            'section_content': {},
            'section_positions': {},
            'total_sections': 0,
            'completeness_score': 0
        }
        
        if not text or not text.strip():
            print("✗ Empty text provided")
            return result
        
        # Split text into lines
        lines = text.split('\n')
        
        # Detect sections
        detected_sections = self._detect_sections(lines)
        
        # Extract content for each section
        section_content = self._extract_section_content(lines, detected_sections)
        
        result['sections_found'] = list(detected_sections.keys())
        result['section_positions'] = detected_sections
        result['section_content'] = section_content
        result['total_sections'] = len(detected_sections)
        
        # Calculate completeness score
        result['completeness_score'] = self._calculate_completeness(detected_sections)
        
        print(f"✓ Found {result['total_sections']} sections: {', '.join(result['sections_found'])}")
        
        return result
    
    def _detect_sections(self, lines: List[str]) -> Dict[str, int]:
        """
        Detect section headers in the text
        
        Returns:
            Dict mapping section name to line number
        """
        detected = {}
        
        for line_num, line in enumerate(lines):
            line_stripped = line.strip()
            
            # Skip empty lines or very long lines (unlikely to be headers)
            if not line_stripped or len(line_stripped) > 100:
                continue
            
            # Check if line matches any section pattern
            for section_name, patterns in self.compiled_patterns.items():
                for pattern in patterns:
                    if pattern.search(line_stripped):
                        # Avoid duplicate sections - keep first occurrence
                        if section_name not in detected:
                            detected[section_name] = line_num
                            break
        
        return detected
    
    def _extract_section_content(self, lines: List[str], 
                                 detected_sections: Dict[str, int]) -> Dict[str, str]:
        """
        Extract content for each detected section
        
        Args:
            lines: All text lines
            detected_sections: Dict of section name to line number
            
        Returns:
            Dict mapping section name to its content
        """
        content = {}
        
        # Sort sections by line number
        sorted_sections = sorted(detected_sections.items(), key=lambda x: x[1])
        
        for i, (section_name, start_line) in enumerate(sorted_sections):
            # Determine end line (next section or end of document)
            if i < len(sorted_sections) - 1:
                end_line = sorted_sections[i + 1][1]
            else:
                end_line = len(lines)
            
            # Extract content between start and end
            section_lines = lines[start_line + 1:end_line]
            section_text = '\n'.join(section_lines).strip()
            
            content[section_name] = section_text
        
        return content
    
    def _calculate_completeness(self, detected_sections: Dict[str, int]) -> float:
        """
        Calculate completeness score based on essential sections
        
        Essential sections:
        - Contact (20%)
        - Experience OR Projects (30%)
        - Education (25%)
        - Skills (25%)
        """
        score = 0.0
        
        # Contact information
        if 'contact' in detected_sections:
            score += 20
        
        # Experience or Projects
        if 'experience' in detected_sections:
            score += 30
        elif 'projects' in detected_sections:
            score += 20  # Projects count but less than experience
        
        # Education
        if 'education' in detected_sections:
            score += 25
        
        # Skills
        if 'skills' in detected_sections:
            score += 25
        
        return min(score, 100)  # Cap at 100
    
    def get_required_sections(self) -> List[str]:
        """Return list of sections considered essential"""
        return ['contact', 'experience', 'education', 'skills']
    
    def get_optional_sections(self) -> List[str]:
        """Return list of optional but valuable sections"""
        return ['summary', 'projects', 'certifications', 'awards', 
                'languages', 'publications', 'volunteer']
    
    def extract_contact_info(self, text: str) -> Dict[str, any]:
        """
        Extract contact information from resume
        
        Returns:
            Dict with email, phone, linkedin, github if found
        """
        contact_info = {
            'email': None,
            'phone': None,
            'linkedin': None,
            'github': None
        }
        
        # Email pattern
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        if emails:
            contact_info['email'] = emails[0]
        
        # Phone pattern (various formats)
        phone_pattern = r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
        phones = re.findall(phone_pattern, text)
        if phones:
            # Join tuple elements if needed
            contact_info['phone'] = ''.join(phones[0]) if isinstance(phones[0], tuple) else phones[0]
        
        # LinkedIn
        linkedin_pattern = r'linkedin\.com/in/[\w-]+'
        linkedin = re.findall(linkedin_pattern, text, re.IGNORECASE)
        if linkedin:
            contact_info['linkedin'] = linkedin[0]
        
        # GitHub
        github_pattern = r'github\.com/[\w-]+'
        github = re.findall(github_pattern, text, re.IGNORECASE)
        if github:
            contact_info['github'] = github[0]
        
        return contact_info
    
    def get_section_stats(self, section_content: Dict[str, str]) -> Dict[str, Dict]:
        """
        Get statistics for each section
        
        Returns:
            Dict mapping section name to stats (word count, line count, etc.)
        """
        stats = {}
        
        for section_name, content in section_content.items():
            stats[section_name] = {
                'word_count': len(content.split()),
                'line_count': len(content.split('\n')),
                'char_count': len(content),
                'has_bullets': bool(re.search(r'[•\-\*]', content)),
                'has_dates': bool(re.search(r'\b\d{4}\b', content))
            }
        
        return stats


# Test function
def test_section_parser():
    """Test the section parser"""
    parser = SectionParser()
    
    print("=== Testing Section Parser ===\n")
    
    # Sample resume text
    sample_resume = """
    John Doe
    Software Engineer
    john.doe@email.com | (123) 456-7890 | linkedin.com/in/johndoe
    
    PROFESSIONAL SUMMARY
    Experienced software engineer with 5 years in backend development.
    
    WORK EXPERIENCE
    Senior Developer at Tech Corp (2020-2023)
    - Developed microservices using Python and FastAPI
    - Led a team of 5 developers
    - Improved system performance by 40%
    
    Software Engineer at StartupXYZ (2018-2020)
    - Built REST APIs using Django
    - Implemented CI/CD pipelines
    
    EDUCATION
    Bachelor of Science in Computer Science
    University of Technology, 2018
    GPA: 3.8/4.0
    
    SKILLS
    Languages: Python, Java, JavaScript, SQL
    Frameworks: Django, Flask, React
    Tools: Docker, Kubernetes, Git, AWS
    
    CERTIFICATIONS
    - AWS Certified Developer Associate
    - Python Professional Certificate
    
    PROJECTS
    E-commerce Platform: Built a scalable platform handling 10k+ users
    """
    
    # Parse sections
    result = parser.parse(sample_resume)
    
    print(f"\n✓ Total Sections Found: {result['total_sections']}")
    print(f"✓ Completeness Score: {result['completeness_score']:.1f}%")
    print(f"\n✓ Sections Detected:")
    for section in result['sections_found']:
        print(f"   - {section.upper()}")
    
    # Extract contact info
    contact = parser.extract_contact_info(sample_resume)
    print(f"\n✓ Contact Information:")
    for key, value in contact.items():
        if value:
            print(f"   - {key}: {value}")
    
    # Section stats
    stats = parser.get_section_stats(result['section_content'])
    print(f"\n✓ Section Statistics:")
    for section, stat in stats.items():
        print(f"   - {section}: {stat['word_count']} words, {stat['line_count']} lines")


if __name__ == "__main__":
    test_section_parser()
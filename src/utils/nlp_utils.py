"""
NLP Utilities Module
Contains helper functions for NLP processing using spaCy
"""

import spacy
import re
from typing import List, Dict, Tuple, Set
from collections import Counter
import warnings

warnings.filterwarnings('ignore')


class NLPProcessor:
    """
    NLP processing utilities using spaCy
    """
    
    def __init__(self):
        """Initialize spaCy model"""
        try:
            self.nlp = spacy.load('en_core_web_sm')
            print("✓ spaCy model loaded successfully")
        except OSError:
            print("✗ spaCy model not found. Please run: python -m spacy download en_core_web_sm")
            raise
        
        # Disable unnecessary components for speed
        self.nlp.disable_pipes(['ner'])  # We'll enable when needed
    
    def process_text(self, text: str) -> spacy.tokens.Doc:
        """
        Process text with spaCy
        
        Args:
            text: Input text
            
        Returns:
            spaCy Doc object
        """
        return self.nlp(text)
    
    def extract_sentences(self, text: str) -> List[str]:
        """
        Extract sentences from text
        
        Args:
            text: Input text
            
        Returns:
            List of sentences
        """
        doc = self.nlp(text)
        return [sent.text.strip() for sent in doc.sents]
    
    def extract_tokens(self, text: str, lowercase: bool = True, 
                      remove_stop: bool = False, remove_punct: bool = True) -> List[str]:
        """
        Extract tokens from text with various options
        
        Args:
            text: Input text
            lowercase: Convert to lowercase
            remove_stop: Remove stop words
            remove_punct: Remove punctuation
            
        Returns:
            List of tokens
        """
        doc = self.nlp(text)
        tokens = []
        
        for token in doc:
            # Skip based on options
            if remove_punct and token.is_punct:
                continue
            if remove_stop and token.is_stop:
                continue
            
            text = token.text.lower() if lowercase else token.text
            tokens.append(text)
        
        return tokens
    
    def extract_verbs(self, text: str) -> List[str]:
        """
        Extract all verbs from text
        
        Args:
            text: Input text
            
        Returns:
            List of verbs (base form)
        """
        doc = self.nlp(text)
        verbs = []
        
        for token in doc:
            if token.pos_ == 'VERB':
                # Get lemma (base form) of verb
                verbs.append(token.lemma_.lower())
        
        return verbs
    
    def extract_action_verbs(self, text: str, action_verb_list: List[str]) -> List[str]:
        """
        Extract action verbs from text based on a predefined list
        
        Args:
            text: Input text
            action_verb_list: List of action verbs to look for
            
        Returns:
            List of found action verbs with their base forms
        """
        verbs = self.extract_verbs(text)
        action_verb_set = set(v.lower() for v in action_verb_list)
        
        found_action_verbs = [v for v in verbs if v in action_verb_set]
        return found_action_verbs
    
    def extract_nouns(self, text: str) -> List[str]:
        """
        Extract nouns from text
        
        Args:
            text: Input text
            
        Returns:
            List of nouns
        """
        doc = self.nlp(text)
        nouns = []
        
        for token in doc:
            if token.pos_ in ['NOUN', 'PROPN']:
                nouns.append(token.text.lower())
        
        return nouns
    
    def extract_noun_chunks(self, text: str) -> List[str]:
        """
        Extract noun phrases/chunks from text
        
        Args:
            text: Input text
            
        Returns:
            List of noun chunks
        """
        doc = self.nlp(text)
        return [chunk.text for chunk in doc.noun_chunks]
    
    def extract_entities(self, text: str) -> List[Tuple[str, str]]:
        """
        Extract named entities from text
        
        Args:
            text: Input text
            
        Returns:
            List of tuples (entity_text, entity_label)
        """
        # Temporarily enable NER
        if 'ner' not in self.nlp.pipe_names:
            self.nlp.enable_pipe('ner')
        
        doc = self.nlp(text)
        entities = [(ent.text, ent.label_) for ent in doc.ents]
        
        # Disable again for speed
        self.nlp.disable_pipe('ner')
        
        return entities
    
    def extract_organizations(self, text: str) -> List[str]:
        """
        Extract organization names from text
        
        Args:
            text: Input text
            
        Returns:
            List of organization names
        """
        entities = self.extract_entities(text)
        orgs = [ent[0] for ent in entities if ent[1] == 'ORG']
        return orgs
    
    def extract_dates(self, text: str) -> List[str]:
        """
        Extract dates from text
        
        Args:
            text: Input text
            
        Returns:
            List of dates
        """
        entities = self.extract_entities(text)
        dates = [ent[0] for ent in entities if ent[1] == 'DATE']
        
        # Also use regex for common date patterns
        date_pattern = r'\b((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}|\d{4}(?:\s*[-–]\s*\d{4})?|\d{1,2}/\d{4})\b'
        regex_dates = re.findall(date_pattern, text, re.IGNORECASE)
        
        return list(set(dates + regex_dates))
    
    def count_numbers(self, text: str) -> int:
        """
        Count numeric values in text (for quantifiable achievements)
        
        Args:
            text: Input text
            
        Returns:
            Count of numbers/percentages
        """
        # Pattern for numbers, percentages, dollar amounts, etc.
        number_pattern = r'\b\d+(?:[.,]\d+)?[%$]?|\$\d+[KMB]?|\d+[KMB]\+?\b'
        numbers = re.findall(number_pattern, text, re.IGNORECASE)
        return len(numbers)
    
    def extract_numbers_with_context(self, text: str) -> List[Dict[str, str]]:
        """
        Extract numbers with their context (for achievement analysis)
        
        Args:
            text: Input text
            
        Returns:
            List of dicts with number and context
        """
        results = []
        sentences = self.extract_sentences(text)
        
        number_pattern = r'\b\d+(?:[.,]\d+)?[%$]?|\$\d+[KMB]?|\d+[KMB]\+?\b'
        
        for sentence in sentences:
            numbers = re.findall(number_pattern, sentence, re.IGNORECASE)
            if numbers:
                for num in numbers:
                    results.append({
                        'number': num,
                        'context': sentence
                    })
        
        return results
    
    def calculate_text_statistics(self, text: str) -> Dict[str, any]:
        """
        Calculate various text statistics
        
        Args:
            text: Input text
            
        Returns:
            Dictionary with statistics
        """
        doc = self.nlp(text)
        
        stats = {
            'total_tokens': len(doc),
            'total_words': len([t for t in doc if not t.is_punct and not t.is_space]),
            'total_sentences': len(list(doc.sents)),
            'total_verbs': len([t for t in doc if t.pos_ == 'VERB']),
            'total_nouns': len([t for t in doc if t.pos_ in ['NOUN', 'PROPN']]),
            'total_adjectives': len([t for t in doc if t.pos_ == 'ADJ']),
            'unique_words': len(set([t.text.lower() for t in doc if not t.is_punct and not t.is_space])),
            'avg_word_length': sum(len(t.text) for t in doc if not t.is_punct) / max(len([t for t in doc if not t.is_punct]), 1),
            'avg_sentence_length': len(doc) / max(len(list(doc.sents)), 1)
        }
        
        # Lexical diversity (unique words / total words)
        stats['lexical_diversity'] = stats['unique_words'] / max(stats['total_words'], 1)
        
        return stats
    
    def extract_skills_from_text(self, text: str, skill_keywords: List[str]) -> List[str]:
        """
        Extract skills mentioned in text based on keyword list
        
        Args:
            text: Input text
            skill_keywords: List of skill keywords to search for
            
        Returns:
            List of found skills
        """
        text_lower = text.lower()
        found_skills = []
        
        for skill in skill_keywords:
            skill_lower = skill.lower()
            # Use word boundary to avoid partial matches
            pattern = r'\b' + re.escape(skill_lower) + r'\b'
            if re.search(pattern, text_lower):
                found_skills.append(skill)
        
        return found_skills
    
    def get_pos_distribution(self, text: str) -> Dict[str, int]:
        """
        Get distribution of parts of speech
        
        Args:
            text: Input text
            
        Returns:
            Dictionary mapping POS tag to count
        """
        doc = self.nlp(text)
        pos_tags = [token.pos_ for token in doc if not token.is_punct and not token.is_space]
        return dict(Counter(pos_tags))
    
    def detect_bullet_points(self, text: str) -> int:
        """
        Count bullet points in text
        
        Args:
            text: Input text
            
        Returns:
            Number of bullet points
        """
        # Common bullet point patterns
        bullet_pattern = r'^[\s]*[•\-\*\+▪→➢◦○●▸▹►‣⦿⦾]\s+'
        lines = text.split('\n')
        bullet_count = sum(1 for line in lines if re.match(bullet_pattern, line))
        return bullet_count


# Test function
def test_nlp_utils():
    """Test NLP utilities"""
    processor = NLPProcessor()
    
    print("=== Testing NLP Processor ===\n")
    
    sample_text = """
    Led a team of 5 developers to deliver a microservices platform.
    Improved system performance by 40% through code optimization.
    Developed REST APIs using Python, Django, and PostgreSQL.
    Managed projects worth $500K with 95% success rate.
    """
    
    # Test sentence extraction
    sentences = processor.extract_sentences(sample_text)
    print(f"✓ Sentences: {len(sentences)}")
    for i, sent in enumerate(sentences, 1):
        print(f"   {i}. {sent}")
    
    # Test verb extraction
    verbs = processor.extract_verbs(sample_text)
    print(f"\n✓ Verbs found: {verbs}")
    
    # Test number extraction
    num_count = processor.count_numbers(sample_text)
    print(f"\n✓ Numbers found: {num_count}")
    
    numbers_with_context = processor.extract_numbers_with_context(sample_text)
    print(f"\n✓ Numbers with context:")
    for item in numbers_with_context:
        print(f"   - {item['number']}: {item['context'][:60]}...")
    
    # Test statistics
    stats = processor.calculate_text_statistics(sample_text)
    print(f"\n✓ Text Statistics:")
    print(f"   - Total words: {stats['total_words']}")
    print(f"   - Total sentences: {stats['total_sentences']}")
    print(f"   - Total verbs: {stats['total_verbs']}")
    print(f"   - Lexical diversity: {stats['lexical_diversity']:.2f}")
    
    # Test skill extraction
    skills = ['python', 'django', 'postgresql', 'java', 'aws']
    found_skills = processor.extract_skills_from_text(sample_text, skills)
    print(f"\n✓ Skills found: {found_skills}")


if __name__ == "__main__":
    test_nlp_utils()
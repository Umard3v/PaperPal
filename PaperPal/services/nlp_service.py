"""
Advanced NLP service for enhanced text extraction and categorization
"""

import re
import logging
from typing import List, Dict, Optional, Tuple
from collections import Counter
import nltk
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.chunk import ne_chunk
from nltk.tag import pos_tag
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

logger = logging.getLogger(__name__)

# Download required NLTK data
try:
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('wordnet', quiet=True)
    nltk.download('averaged_perceptron_tagger', quiet=True)
    nltk.download('maxent_ne_chunker', quiet=True)
    nltk.download('words', quiet=True)
except Exception as e:
    logger.warning(f"Could not download NLTK data: {e}")

# Initialize spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    logger.warning("spaCy model 'en_core_web_sm' not found. Install with: python -m spacy download en_core_web_sm")
    nlp = None


class AdvancedNLPService:
    """Advanced NLP service for research paper analysis"""
    
    def __init__(self):
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            stop_words='english',
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.95
        )
        
        # Academic keywords for enhanced categorization
        self.academic_keywords = {
            'Computer Science': [
                'algorithm', 'algorithms', 'computational', 'computing', 'software',
                'programming', 'data structure', 'complexity', 'optimization',
                'distributed systems', 'parallel computing', 'cloud computing'
            ],
            'Machine Learning': [
                'machine learning', 'neural network', 'deep learning', 'supervised learning',
                'unsupervised learning', 'reinforcement learning', 'classification',
                'regression', 'clustering', 'feature selection', 'model training',
                'prediction', 'artificial neural network', 'gradient descent'
            ],
            'Artificial Intelligence': [
                'artificial intelligence', 'expert system', 'knowledge representation',
                'reasoning', 'planning', 'decision making', 'intelligent agent',
                'cognitive computing', 'symbolic ai', 'logic programming'
            ],
            'Natural Language Processing': [
                'natural language processing', 'nlp', 'text mining', 'sentiment analysis',
                'language model', 'tokenization', 'parsing', 'named entity recognition',
                'machine translation', 'information extraction', 'text classification',
                'semantic analysis', 'syntactic analysis', 'word embedding'
            ],
            'Computer Vision': [
                'computer vision', 'image processing', 'object detection', 'face recognition',
                'pattern recognition', 'image classification', 'segmentation',
                'feature extraction', 'optical character recognition', 'video analysis'
            ],
            'Data Science': [
                'data science', 'data mining', 'big data', 'analytics', 'statistics',
                'data visualization', 'business intelligence', 'predictive analytics',
                'data warehouse', 'etl', 'data cleaning', 'exploratory data analysis'
            ],
            'Cybersecurity': [
                'cybersecurity', 'security', 'cryptography', 'encryption', 'authentication',
                'authorization', 'vulnerability', 'threat detection', 'malware',
                'intrusion detection', 'network security', 'information security'
            ],
            'Software Engineering': [
                'software engineering', 'software development', 'agile', 'scrum',
                'version control', 'testing', 'debugging', 'code review',
                'software architecture', 'design patterns', 'software quality'
            ],
            'Database Systems': [
                'database', 'sql', 'nosql', 'relational database', 'data modeling',
                'query optimization', 'database design', 'acid properties',
                'transaction', 'indexing', 'data storage', 'database management'
            ],
            'Robotics': [
                'robotics', 'robot', 'automation', 'control systems', 'sensor',
                'actuator', 'path planning', 'robot navigation', 'manipulation',
                'autonomous systems', 'robotic vision', 'human-robot interaction'
            ]
        }
    
    def extract_title_advanced(self, text: str) -> str:
        """Advanced title extraction using NLP"""
        lines = text.split('\n')[:15]  # First 15 lines
        
        candidates = []
        for i, line in enumerate(lines):
            line = line.strip()
            if len(line) < 10 or len(line) > 200:
                continue
            
            # Score based on position, length, and linguistic features
            score = 0
            
            # Position score (earlier is better)
            score += max(0, 10 - i)
            
            # Length score (prefer moderate length)
            if 20 <= len(line) <= 100:
                score += 5
            
            # Check for title indicators
            if nlp:
                doc = nlp(line)
                
                # Prefer noun phrases
                for chunk in doc.noun_chunks:
                    score += 1
                
                # Avoid lines with too many verbs (likely abstract)
                verbs = [token for token in doc if token.pos_ == 'VERB']
                if len(verbs) > 3:
                    score -= 3
                
                # Prefer proper nouns and technical terms
                for token in doc:
                    if token.pos_ == 'PROPN':
                        score += 1
            
            # Avoid common non-title patterns
            if re.search(r'^\d+\.', line) or line.lower().startswith('abstract'):
                score -= 5
            
            candidates.append((score, line))
        
        if candidates:
            candidates.sort(key=lambda x: x[0], reverse=True)
            return candidates[0][1]
        
        return "Untitled Paper"
    
    def extract_abstract_advanced(self, text: str) -> str:
        """Advanced abstract extraction"""
        text = re.sub(r'\s+', ' ', text)
        
        # Look for explicit abstract sections
        abstract_patterns = [
            r'abstract[:\s]+(.*?)(?=\n\s*(?:keywords|introduction|1\.|i\.|background|methodology))',
            r'summary[:\s]+(.*?)(?=\n\s*(?:keywords|introduction|1\.|i\.|background))',
        ]
        
        for pattern in abstract_patterns:
            match = re.search(pattern, text.lower(), re.IGNORECASE | re.DOTALL)
            if match:
                abstract = match.group(1).strip()
                abstract = re.sub(r'\s+', ' ', abstract)
                
                # Validate the abstract
                if self._is_valid_abstract(abstract):
                    return abstract[:1500] + ('...' if len(abstract) > 1500 else '')
        
        # If no explicit abstract, try to find the most abstract-like paragraph
        paragraphs = text.split('\n\n')
        best_paragraph = None
        best_score = 0
        
        for para in paragraphs:
            para = para.strip()
            if 100 <= len(para) <= 2000:
                score = self._score_abstract_paragraph(para)
                if score > best_score:
                    best_score = score
                    best_paragraph = para
        
        return best_paragraph or "Abstract not found or could not be extracted."
    
    def _is_valid_abstract(self, text: str) -> bool:
        """Validate if text is a proper abstract"""
        if len(text) < 50:
            return False
        
        # Check for abstract-like content
        sentences = sent_tokenize(text)
        if len(sentences) < 2:
            return False
        
        # Should contain research-related words
        research_words = ['study', 'research', 'analyze', 'investigate', 'propose', 
                         'method', 'approach', 'results', 'findings', 'conclusion']
        text_lower = text.lower()
        if not any(word in text_lower for word in research_words):
            return False
        
        return True
    
    def _score_abstract_paragraph(self, paragraph: str) -> float:
        """Score paragraph for abstract-likeness"""
        score = 0
        text_lower = paragraph.lower()
        
        # Research indicators
        research_indicators = ['we', 'this paper', 'this study', 'our', 'propose', 
                              'present', 'investigate', 'analyze', 'results', 'method']
        for indicator in research_indicators:
            if indicator in text_lower:
                score += 1
        
        # Methodology indicators
        method_words = ['algorithm', 'approach', 'method', 'technique', 'framework', 
                       'model', 'system', 'analysis', 'evaluation']
        for word in method_words:
            if word in text_lower:
                score += 0.5
        
        # Avoid introduction-like content
        if 'introduction' in text_lower or 'background' in text_lower:
            score -= 2
        
        return score
    
    def extract_keywords_advanced(self, text: str, title: str = "", abstract: str = "") -> List[str]:
        """Advanced keyword extraction using multiple NLP techniques"""
        combined_text = f"{title} {abstract} {text[:5000]}"  # Use first 5000 chars
        
        keywords = set()
        
        # Method 1: Named Entity Recognition
        if nlp:
            doc = nlp(combined_text)
            for ent in doc.ents:
                if ent.label_ in ['ORG', 'PRODUCT', 'TECHNOLOGY', 'LANGUAGE']:
                    keywords.add(ent.text.lower())
        
        # Method 2: TF-IDF based extraction
        tfidf_keywords = self._extract_tfidf_keywords(combined_text)
        keywords.update(tfidf_keywords)
        
        # Method 3: Pattern-based extraction
        pattern_keywords = self._extract_pattern_keywords(combined_text)
        keywords.update(pattern_keywords)
        
        # Method 4: Academic term extraction
        academic_keywords = self._extract_academic_terms(combined_text)
        keywords.update(academic_keywords)
        
        # Filter and rank keywords
        filtered_keywords = self._filter_keywords(list(keywords), combined_text)
        
        return filtered_keywords[:15]  # Return top 15 keywords
    
    def _extract_tfidf_keywords(self, text: str) -> List[str]:
        """Extract keywords using TF-IDF"""
        try:
            # Clean and preprocess text
            clean_text = re.sub(r'[^a-zA-Z\s]', ' ', text)
            clean_text = re.sub(r'\s+', ' ', clean_text).strip().lower()
            
            # Simple TF-IDF without fitting (for single document)
            words = word_tokenize(clean_text)
            words = [word for word in words if word not in self.stop_words and len(word) > 2]
            
            # Calculate term frequency
            word_freq = Counter(words)
            total_words = len(words)
            
            # Simple scoring: frequency * length penalty
            scored_words = []
            for word, freq in word_freq.items():
                if freq >= 2:  # Must appear at least twice
                    tf_score = freq / total_words
                    length_bonus = min(len(word) / 10, 1.0)  # Favor longer terms
                    score = tf_score * length_bonus
                    scored_words.append((word, score))
            
            # Sort by score and return top terms
            scored_words.sort(key=lambda x: x[1], reverse=True)
            return [word for word, score in scored_words[:20]]
            
        except Exception as e:
            logger.error(f"Error in TF-IDF keyword extraction: {e}")
            return []
    
    def _extract_pattern_keywords(self, text: str) -> List[str]:
        """Extract keywords using linguistic patterns"""
        keywords = []
        
        # Pattern 1: Compound technical terms
        compound_pattern = r'\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)+\b'
        compounds = re.findall(compound_pattern, text)
        keywords.extend([comp.lower() for comp in compounds])
        
        # Pattern 2: Hyphenated terms
        hyphenated_pattern = r'\b[a-zA-Z]+-[a-zA-Z]+(?:-[a-zA-Z]+)*\b'
        hyphenated = re.findall(hyphenated_pattern, text)
        keywords.extend([hyph.lower() for hyph in hyphenated])
        
        # Pattern 3: Acronyms
        acronym_pattern = r'\b[A-Z]{2,}\b'
        acronyms = re.findall(acronym_pattern, text)
        keywords.extend([acr.lower() for acr in acronyms if len(acr) <= 6])
        
        return keywords
    
    def _extract_academic_terms(self, text: str) -> List[str]:
        """Extract known academic and technical terms"""
        text_lower = text.lower()
        found_terms = []
        
        # Look for predefined academic terms
        all_academic_terms = []
        for category_terms in self.academic_keywords.values():
            all_academic_terms.extend(category_terms)
        
        for term in all_academic_terms:
            if term in text_lower:
                found_terms.append(term)
        
        return found_terms
    
    def _filter_keywords(self, keywords: List[str], text: str) -> List[str]:
        """Filter and rank keywords by relevance"""
        keyword_scores = {}
        text_lower = text.lower()
        
        for keyword in keywords:
            if len(keyword) < 3 or len(keyword) > 30:
                continue
            
            score = 0
            
            # Frequency score
            frequency = text_lower.count(keyword.lower())
            score += min(frequency, 10)  # Cap at 10
            
            # Length score (prefer moderate length)
            if 4 <= len(keyword) <= 15:
                score += 2
            
            # Academic relevance score
            if any(keyword in terms for terms in self.academic_keywords.values()):
                score += 5
            
            # Avoid common words
            if keyword in self.stop_words or keyword in ['paper', 'study', 'research', 'method']:
                score -= 3
            
            keyword_scores[keyword] = score
        
        # Sort by score and return filtered list
        filtered = [(k, v) for k, v in keyword_scores.items() if v > 0]
        filtered.sort(key=lambda x: x[1], reverse=True)
        
        return [keyword for keyword, score in filtered]
    
    def extract_authors_advanced(self, text: str) -> List[str]:
        """Advanced author extraction using NLP"""
        authors = []
        
        # Look in the first portion of the text
        text_portion = text[:2000]
        
        if nlp:
            doc = nlp(text_portion)
            
            # Extract person entities
            for ent in doc.ents:
                if ent.label_ == 'PERSON':
                    authors.append(ent.text)
        
        # Pattern-based extraction for academic name formats
        patterns = [
            r'\b[A-Z][a-z]+\s+[A-Z][a-z]+\b',  # First Last
            r'\b[A-Z]\.\s*[A-Z][a-z]+\b',      # F. Last
            r'\b[A-Z][a-z]+\s+[A-Z]\.\s*[A-Z][a-z]+\b',  # First M. Last
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text_portion)
            authors.extend(matches)
        
        # Filter out false positives
        filtered_authors = []
        exclude_words = {'Abstract', 'Introduction', 'Keywords', 'References', 
                        'Conclusion', 'Results', 'Methods', 'Discussion'}
        
        for author in authors:
            if author not in exclude_words and len(author.split()) <= 4:
                filtered_authors.append(author)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_authors = []
        for author in filtered_authors:
            if author not in seen:
                seen.add(author)
                unique_authors.append(author)
        
        return unique_authors[:8]  # Return up to 8 authors
    
    def categorize_paper_advanced(self, title: str, abstract: str, keywords: List[str], 
                                  full_text: str = "") -> Tuple[str, float]:
        """Advanced paper categorization with confidence score"""
        
        # Combine all available text
        combined_text = f"{title} {abstract} {' '.join(keywords)} {full_text[:3000]}"
        combined_text = combined_text.lower()
        
        category_scores = {}
        
        for category, category_keywords in self.academic_keywords.items():
            score = 0
            
            # Direct keyword matching
            for keyword in category_keywords:
                keyword_lower = keyword.lower()
                
                # Exact phrase matching
                if keyword_lower in combined_text:
                    # Score based on context (title > abstract > keywords > full text)
                    if keyword_lower in title.lower():
                        score += 5
                    elif keyword_lower in abstract.lower():
                        score += 3
                    elif keyword_lower in ' '.join(keywords).lower():
                        score += 4
                    else:
                        score += 1
                
                # Partial matching for compound terms
                if ' ' in keyword_lower:
                    words = keyword_lower.split()
                    if all(word in combined_text for word in words):
                        score += 2
            
            # Semantic similarity (if spaCy is available)
            if nlp and category_keywords:
                try:
                    category_text = ' '.join(category_keywords)
                    similarity = self._calculate_semantic_similarity(combined_text, category_text)
                    score += similarity * 10
                except Exception:
                    pass
            
            category_scores[category] = score
        
        # Find best category
        if not category_scores:
            return "Uncategorized", 0.0
        
        best_category = max(category_scores, key=category_scores.get)
        best_score = category_scores[best_category]
        
        # Calculate confidence (normalize score)
        max_possible_score = len(self.academic_keywords[best_category]) * 5
        confidence = min(best_score / max_possible_score, 1.0) if max_possible_score > 0 else 0.0
        
        # Return default category if confidence is too low
        if confidence < 0.1:
            return "Computer Science", confidence
        
        return best_category, confidence
    
    def _calculate_semantic_similarity(self, text1: str, text2: str) -> float:
        """Calculate semantic similarity between two texts"""
        if not nlp:
            return 0.0
        
        try:
            doc1 = nlp(text1[:1000])  # Limit length for performance
            doc2 = nlp(text2[:1000])
            
            # Use spaCy's built-in similarity
            return doc1.similarity(doc2)
        except Exception as e:
            logger.error(f"Error calculating semantic similarity: {e}")
            return 0.0
    
    def suggest_related_papers(self, paper_text: str, all_papers: List[Dict]) -> List[Dict]:
        """Suggest related papers based on content similarity"""
        if not all_papers:
            return []
        
        similarities = []
        
        for paper in all_papers:
            # Combine paper content
            paper_content = f"{paper.get('title', '')} {paper.get('abstract', '')} {' '.join(paper.get('keywords', []))}"
            
            # Calculate similarity
            similarity = self._calculate_text_similarity(paper_text, paper_content)
            
            if similarity > 0.1:  # Only consider papers with some similarity
                similarities.append((paper, similarity))
        
        # Sort by similarity and return top 10
        similarities.sort(key=lambda x: x[1], reverse=True)
        return [paper for paper, sim in similarities[:10]]
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """Calculate text similarity using TF-IDF vectors"""
        try:
            # Preprocess texts
            texts = [self._preprocess_text(text1), self._preprocess_text(text2)]
            
            # Calculate TF-IDF vectors
            tfidf_matrix = self.vectorizer.fit_transform(texts)
            
            # Calculate cosine similarity
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
            
            return float(similarity[0][0])
            
        except Exception as e:
            logger.error(f"Error calculating text similarity: {e}")
            return 0.0
    
    def _preprocess_text(self, text: str) -> str:
        """Preprocess text for similarity calculation"""
        # Remove special characters and normalize
        text = re.sub(r'[^a-zA-Z\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip().lower()
        
        # Tokenize and remove stop words
        words = word_tokenize(text)
        words = [self.lemmatizer.lemmatize(word) for word in words 
                if word not in self.stop_words and len(word) > 2]
        
        return ' '.join(words)
    
    def _normalize_keep_newlines(self, text: str) -> str:
        """Normalize whitespace but preserve newlines so section regexes work."""
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        # collapse horizontal whitespace but keep newlines
        text = re.sub(r'[\t\f\v ]+', ' ', text)
        # collapse 3+ newlines to 2 newlines (paragraph separation)
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text

    def extract_methodology_advanced(self, text: str) -> str:
        """Advanced methodology section extraction with improved boundary detection"""
        norm = self._normalize_keep_newlines(text)

        # Debug: Find all potential section headers for troubleshooting
        section_headers = re.findall(r'(?:\n|^)\s*(?:\d+\.|[ivx]+\.)?\s*([a-zA-Z][a-zA-Z\s&]{3,30})\s*[:\-]?\s*(?=\n)', norm, re.IGNORECASE)
        print(f"DEBUG: Found section headers: {section_headers[:20]}")

        # Enhanced methodology section patterns with more specific boundaries
        methodology_patterns = [
            # Pattern 1: Strict section heading with number/roman numeral
            r"(?is)(?:\n|^)\s*(\d+\.|[ivx]+\.)\s*(materials\s+and\s+methods?|methodology|methods?)\s*[:\-]?\s*(?:\n|\s)(.*?)(?=\n\s*(?:\d+\.|[ivx]+\.)\s*(?:results?|findings?|analysis|experiments?|evaluation|discussion|conclusion[s]?|limitations?)\b)",
            
            # Pattern 2: Section heading without numbering but with clear boundaries
            r"(?is)(?:\n|^)\s*(materials\s+and\s+methods?|methodology|methods?|experimental\s+design|study\s+design)\s*[:\-]?\s*(?:\n|\s)(.*?)(?=\n\s*(?:results?|findings?|analysis|experiments?|evaluation|discussion|conclusion[s]?)\b)",
            
            # Pattern 3: Method/approach sections with more flexible boundaries
            r"(?is)(?:\n|^)\s*(\d+\.?\d*\s*)?(research\s+method[s]?|experimental\s+setup|data\s+collection|procedure[s]?|approach)\s*[:\-]?\s*(?:\n|\s)(.*?)(?=\n\s*(?:\d+\.?\d*\s*)?(?:results?|analysis|evaluation|discussion|conclusion)\b)",
            
            # Pattern 4: Simple "Method" section (case insensitive)
            r"(?is)(?:\n|^)\s*(?:\d+\.?\d*\s*)?\s*method\s*[:\-]?\s*(?:\n|\s)(.*?)(?=\n\s*(?:\d+\.?\d*\s*)?(?:results?|analysis|evaluation|discussion|conclusion)\b)",
            
            # Pattern 5: Methodology content that might not have clear section headers
            r"(?is)(?:\n|^)\s*(?:the\s+)?(?:proposed\s+)?(?:experimental\s+)?method(?:ology)?[:\-]?\s+(.*?)(?=\n\s*(?:results?|analysis|evaluation|discussion|conclusion)\b)",
        ]
        
        for i, pattern in enumerate(methodology_patterns):
            matches = re.findall(pattern, norm)
            print(f"DEBUG METHODOLOGY: Pattern {i+1} found {len(matches)} matches")
            
            for match in matches:
                # Extract content (last group is always the content)
                content = match[-1].strip() if isinstance(match, tuple) else match.strip()
                content = re.sub(r'\s+', ' ', content)
                
                print(f"DEBUG METHODOLOGY: Pattern {i+1} extracted {len(content)} chars: '{content[:200]}...'")
                print(f"DEBUG METHODOLOGY: Full match groups: {match if isinstance(match, tuple) else match}")
                
                if self._is_valid_methodology_section(content):
                    print(f"DEBUG METHODOLOGY: Valid section found with {len(content)} characters")
                    return content[:2500] + ('...' if len(content) > 2500 else '')
        
        # Fallback 1: Look for methodology content using keyword density in paragraphs
        paragraphs = self._split_into_meaningful_paragraphs(norm)
        best_paragraph = None
        best_score = 0
        
        methodology_keywords = [
            'experiment', 'experimental', 'analysis', 'procedure', 'technique', 'approach', 'method',
            'dataset', 'evaluation', 'implementation', 'algorithm', 'framework', 'model',
            'conducted', 'performed', 'applied', 'used', 'employed', 'participants',
            'data collection', 'sampling', 'instruments', 'measures', 'protocol',
            'design', 'setup', 'configuration', 'training', 'testing', 'validation'
        ]
        
        for para in paragraphs:
            if 100 <= len(para) <= 4000:  # Methodology sections are usually substantial
                score = self._score_methodology_paragraph(para, methodology_keywords)
                if score > best_score:
                    best_score = score
                    best_paragraph = para
        
        if best_paragraph and best_score >= 8:  # Higher threshold for methodology
            return best_paragraph[:2500] + ('...' if len(best_paragraph) > 2500 else '')
        
        return "Methodology section not found or could not be extracted."
    
    def extract_conclusion_advanced(self, text: str) -> str:
        """Advanced conclusion section extraction with improved boundary detection"""
        norm = self._normalize_keep_newlines(text)

        # Enhanced conclusion section patterns with better boundaries
        conclusion_patterns = [
            # Pattern 1: Numbered conclusion sections
            r"(?is)(?:\n|^)\s*(\d+\.|[ivx]+\.)\s*(conclusion[s]?|discussion\s+and\s+conclusions?|summary)\s*[:\-]?\s*(?:\n|\s)(.*?)(?=\n\s*(?:\d+\.|[ivx]+\.)\s*(?:references?|acknowledg(?:e)?ments?|appendix|bibliography|notes?)\b|$)",
            
            # Pattern 2: Conclusion sections without numbering
            r"(?is)(?:\n|^)\s*(conclusion[s]?|discussion\s+and\s+conclusions?|summary|final\s+remarks?)\s*[:\-]?\s*(?:\n|\s)(.*?)(?=\n\s*(?:references?|acknowledg(?:e)?ments?|appendix|bibliography|notes?)\b|$)",
            
            # Pattern 3: Discussion sections (often contain conclusions)
            r"(?is)(?:\n|^)\s*(\d+\.|[ivx]+\.)?\s*discussion\s*[:\-]?\s*(?:\n|\s)(.*?)(?=\n\s*(?:\d+\.|[ivx]+\.)?\s*(?:references?|acknowledg(?:e)?ments?|appendix|bibliography)\b|$)",
            
            # Pattern 4: More flexible "Discussion and Conclusion" variations
            r"(?is)(?:\n|^)\s*(?:\d+\.?\d*\s*)?(?:discussions?\s+and\s+conclusions?|conclusions?\s+and\s+discussions?)\s*[:\-]?\s*(?:\n|\s)(.*?)(?=\n\s*(?:references?|acknowledg(?:e)?ments?|appendix|bibliography)\b|$)",
            
            # Pattern 5: Simple conclusion patterns
            r"(?is)(?:\n|^)\s*(?:\d+\.?\d*\s*)?conclusions?\s*[:\-]?\s*(?:\n|\s)(.*?)(?=\n\s*(?:references?|acknowledg(?:e)?ments?|appendix|bibliography)\b|$)",
        ]
        
        for i, pattern in enumerate(conclusion_patterns):
            matches = re.findall(pattern, norm)
            print(f"DEBUG CONCLUSION: Pattern {i+1} found {len(matches)} matches")
            
            for match in matches:
                # Extract content (last group is always the content)
                content = match[-1].strip() if isinstance(match, tuple) else match.strip()
                content = re.sub(r'\s+', ' ', content)
                
                print(f"DEBUG CONCLUSION: Pattern {i+1} extracted {len(content)} chars: '{content[:200]}...'")
                print(f"DEBUG CONCLUSION: Full match groups: {match if isinstance(match, tuple) else match}")
                
                if self._is_valid_conclusion_section(content):
                    print(f"DEBUG CONCLUSION: Valid section found with {len(content)} characters")
                    return content[:2000] + ('...' if len(content) > 2000 else '')
        
        # Fallback 1: Search in the last 30% of the paper for conclusion-like content
        lines = norm.split('\n')
        last_portion = '\n'.join(lines[int(len(lines) * 0.7):])
        
        paragraphs = self._split_into_meaningful_paragraphs(last_portion)
        best_paragraph = None
        best_score = 0
        
        conclusion_keywords = [
            'conclude', 'conclusion', 'summary', 'findings', 'results', 'demonstrated',
            'shown', 'proved', 'evidence', 'suggest', 'indicate', 'future work',
            'limitations', 'implications', 'contribution', 'achieved', 'discussion',
            'therefore', 'thus', 'hence', 'finally', 'overall', 'proposed'
        ]
        
        for para in paragraphs:
            if 80 <= len(para) <= 3000:  # Conclusion sections can be substantial
                score = self._score_conclusion_paragraph(para, conclusion_keywords)
                if score > best_score:
                    best_score = score
                    best_paragraph = para
        
        if best_paragraph and best_score >= 6:  # Reasonable threshold for conclusion
            return best_paragraph[:2000] + ('...' if len(best_paragraph) > 2000 else '')
        
        return "Conclusion section not found or could not be extracted."
    
    def _is_valid_section(self, text: str, min_words: int = 20) -> bool:
        """Validate if text is a proper section"""
        if len(text.split()) < min_words:
            return False
        
        # Check if it's not just a list of references or citations
        if text.count('[') > len(text) / 50:  # Too many citations
            return False
        
        return True
    
    def _score_section_paragraph(self, paragraph: str, keywords: List[str]) -> int:
        """Score a paragraph based on how well it matches section keywords"""
        score = 0
        para_lower = paragraph.lower()
        
        for keyword in keywords:
            if keyword in para_lower:
                score += 2
        
        # Bonus for paragraph length (moderate length preferred)
        word_count = len(paragraph.split())
        if 30 <= word_count <= 300:
            score += 3
        
        # Penalty for too many numbers (likely results/data)
        numbers = re.findall(r'\d+', paragraph)
        if len(numbers) > word_count * 0.1:
            score -= 2
        
        return score
    
    def _is_valid_methodology_section(self, text: str) -> bool:
        """Validate if text is a proper methodology section"""
        if len(text.split()) < 50:  # Methodology should be substantial
            return False
        
        # Check for methodology-specific indicators
        method_indicators = [
            'method', 'approach', 'procedure', 'experiment', 'analysis',
            'design', 'setup', 'implementation', 'algorithm', 'framework',
            'dataset', 'evaluation', 'training', 'testing', 'validation'
        ]
        
        text_lower = text.lower()
        indicator_count = sum(1 for indicator in method_indicators if indicator in text_lower)
        
        # Should contain multiple methodology indicators
        if indicator_count < 2:
            return False
        
        # Avoid sections that are primarily results or conclusions
        avoid_patterns = [
            'figure', 'table', 'shows that', 'results indicate',
            'we found', 'our results', 'in conclusion', 'to conclude'
        ]
        
        avoid_count = sum(1 for pattern in avoid_patterns if pattern in text_lower)
        if avoid_count > 2:
            return False
        
        return True
    
    def _split_into_meaningful_paragraphs(self, text: str) -> List[str]:
        """Split text into meaningful paragraphs, preserving context"""
        # First split by double newlines (paragraph boundaries)
        paragraphs = text.split('\n\n')
        
        # Then process each paragraph
        meaningful_paragraphs = []
        for para in paragraphs:
            para = para.strip()
            if para and len(para) > 50:  # Skip very short paragraphs
                # Clean up extra whitespace within paragraphs
                para = re.sub(r'\s+', ' ', para)
                meaningful_paragraphs.append(para)
        
        return meaningful_paragraphs
    
    def _score_methodology_paragraph(self, paragraph: str, keywords: List[str]) -> int:
        """Score a paragraph specifically for methodology content"""
        score = 0
        para_lower = paragraph.lower()
        word_count = len(paragraph.split())
        
        # Keyword matching with different weights
        high_value_keywords = ['method', 'methodology', 'approach', 'procedure', 'experiment', 'analysis']
        medium_value_keywords = ['design', 'setup', 'implementation', 'algorithm', 'framework', 'evaluation']
        
        for keyword in high_value_keywords:
            if keyword in para_lower:
                score += 4
        
        for keyword in medium_value_keywords:
            if keyword in para_lower:
                score += 3
        
        for keyword in keywords:
            if keyword not in high_value_keywords and keyword not in medium_value_keywords:
                if keyword in para_lower:
                    score += 2
        
        # Length bonus (methodology sections should be substantial)
        if 150 <= word_count <= 500:
            score += 4
        elif 100 <= word_count <= 150:
            score += 2
        
        # Methodology-specific patterns
        method_patterns = [
            r'we (?:used|employed|applied|implemented)',
            r'the (?:method|approach|procedure|algorithm)',
            r'data (?:collection|analysis|processing)',
            r'experimental (?:setup|design|procedure)',
            r'training (?:data|set|procedure)',
            r'evaluation (?:metrics|method|procedure)'
        ]
        
        for pattern in method_patterns:
            if re.search(pattern, para_lower):
                score += 3
        
        # Avoid result-oriented content
        result_indicators = ['results show', 'we found', 'figure shows', 'table shows', 'performance']
        for indicator in result_indicators:
            if indicator in para_lower:
                score -= 2
        
        return max(0, score)  # Ensure non-negative score
    
    def _is_valid_conclusion_section(self, text: str) -> bool:
        """Validate if text is a proper conclusion section"""
        if len(text.split()) < 30:  # Conclusion should be meaningful
            return False
        
        # Check for conclusion-specific indicators
        conclusion_indicators = [
            'conclude', 'conclusion', 'summary', 'findings', 'results',
            'demonstrated', 'shown', 'evidence', 'suggest', 'indicate',
            'implications', 'contribution', 'achieved', 'therefore', 'thus'
        ]
        
        text_lower = text.lower()
        indicator_count = sum(1 for indicator in conclusion_indicators if indicator in text_lower)
        
        # Should contain conclusion indicators
        if indicator_count < 1:
            return False
        
        # Avoid sections that are primarily methodology or introduction
        avoid_patterns = [
            'method', 'procedure', 'experiment', 'dataset', 'training',
            'implementation', 'background', 'related work', 'previous studies'
        ]
        
        avoid_count = sum(1 for pattern in avoid_patterns if pattern in text_lower)
        if avoid_count > 3:  # Too many methodology terms
            return False
        
        return True
    
    def _score_conclusion_paragraph(self, paragraph: str, keywords: List[str]) -> int:
        """Score a paragraph specifically for conclusion content"""
        score = 0
        para_lower = paragraph.lower()
        word_count = len(paragraph.split())
        
        # High-value conclusion keywords
        high_value_keywords = ['conclude', 'conclusion', 'summary', 'findings', 'therefore', 'thus']
        medium_value_keywords = ['results', 'demonstrated', 'shown', 'evidence', 'suggest', 'indicate']
        
        for keyword in high_value_keywords:
            if keyword in para_lower:
                score += 5
        
        for keyword in medium_value_keywords:
            if keyword in para_lower:
                score += 3
        
        for keyword in keywords:
            if keyword not in high_value_keywords and keyword not in medium_value_keywords:
                if keyword in para_lower:
                    score += 2
        
        # Length bonus (conclusions should be substantial but not too long)
        if 100 <= word_count <= 400:
            score += 4
        elif 50 <= word_count <= 100:
            score += 2
        
        # Conclusion-specific patterns
        conclusion_patterns = [
            r'in conclusion',
            r'to conclude',
            r'in summary',
            r'we have (?:shown|demonstrated|presented)',
            r'our (?:results|findings|work) (?:show|demonstrate|indicate)',
            r'this (?:paper|study|work) (?:presents|demonstrates|shows)',
            r'future (?:work|research|directions)',
            r'(?:overall|in general), (?:our|the|this)'
        ]
        
        for pattern in conclusion_patterns:
            if re.search(pattern, para_lower):
                score += 4
        
        # Avoid methodology-oriented content
        method_indicators = ['we used', 'we applied', 'we implemented', 'experimental setup', 'data collection']
        for indicator in method_indicators:
            if indicator in para_lower:
                score -= 3
        
        # Bonus for being near the end of the document (already filtered in main function)
        # This is implicit since we search in the last portion of the document
        
        return max(0, score)  # Ensure non-negative score
    
    def extract_research_metrics(self, text: str) -> Dict:
        """Extract research metrics and statistics from paper"""
        metrics = {
            'dataset_size': None,
            'accuracy': None,
            'precision': None,
            'recall': None,
            'f1_score': None,
            'sample_size': None,
            'confidence_interval': None
        }
        
        # Regular expressions for common metrics
        patterns = {
            'accuracy': r'accuracy\s*[:=]\s*(\d+\.?\d*%?)',
            'precision': r'precision\s*[:=]\s*(\d+\.?\d*%?)',
            'recall': r'recall\s*[:=]\s*(\d+\.?\d*%?)',
            'f1_score': r'f1[-\s]?score\s*[:=]\s*(\d+\.?\d*)',
            'dataset_size': r'dataset\s*(?:of|with|contains)\s*(\d+[\d,]*)\s*(?:samples|instances|examples)',
            'sample_size': r'(?:n\s*=\s*|sample\s*size\s*[:=]\s*)(\d+)',
        }
        
        text_lower = text.lower()
        
        for metric, pattern in patterns.items():
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            if matches:
                try:
                    value = matches[0].replace(',', '').replace('%', '')
                    metrics[metric] = float(value)
                except ValueError:
                    continue
        
        return {k: v for k, v in metrics.items() if v is not None}
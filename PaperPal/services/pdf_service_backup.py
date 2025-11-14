import os
import re
from typing import Dict, List, Optional
import logging

# Try to import all available PDF libraries
PDF_LIBRARIES = []

try:
    import fitz  # PyMuPDF
    PDF_LIBRARIES.append('PyMuPDF')
except ImportError:
    pass

try:
    from pdfminer.high_level import extract_text, extract_pages
    from pdfminer.layout import LTTextContainer, LTTextBox, LTTextLine
    PDF_LIBRARIES.append('PDFMiner')
except ImportError:
    pass

try:
    import PyPDF2
    PDF_LIBRARIES.append('PyPDF2')
except ImportError:
    pass

try:
    import pdfplumber
    PDF_LIBRARIES.append('pdfplumber')
except ImportError:
    pass

if not PDF_LIBRARIES:
    logging.warning("No PDF libraries available. Install PyMuPDF, PDFMiner, PyPDF2, or pdfplumber for PDF processing.")
else:
    logging.info(f"Available PDF libraries: {', '.join(PDF_LIBRARIES)}")

class PDFExtractionService:
    """Service for extracting text and metadata from PDF files"""
    
    def __init__(self):
        self.supported_formats = ['.pdf']
    
    def extract_paper_data(self, pdf_path: str) -> Optional[Dict]:
        """Extract key information from a research paper PDF"""
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        logging.info(f"Starting PDF extraction for: {pdf_path}")
        
        if not PDF_LIBRARIES:
            logging.warning("No PDF libraries available")
            # Fallback: basic file info without text extraction
            filename = os.path.basename(pdf_path).replace('.pdf', '').replace('_', ' ').replace('-', ' ')
            return {
                'title': filename,
                'abstract': 'PDF text extraction not available. Please install PyMuPDF, PDFMiner, PyPDF2, or pdfplumber.',
                'full_text': '',
                'keywords': [],
                'authors': []
            }
        
        # Try multiple extraction methods in priority order
        extraction_methods = []
        if 'PyMuPDF' in PDF_LIBRARIES:
            extraction_methods.append(('PyMuPDF', self._extract_with_pymupdf))
        if 'PDFMiner' in PDF_LIBRARIES:
            extraction_methods.append(('PDFMiner', self._extract_with_pdfminer))
        if 'pdfplumber' in PDF_LIBRARIES:
            extraction_methods.append(('pdfplumber', self._extract_with_pdfplumber))
        if 'PyPDF2' in PDF_LIBRARIES:
            extraction_methods.append(('PyPDF2', self._extract_with_pypdf2))
        
        last_error = None
        for method_name, method_func in extraction_methods:
            try:
                logging.info(f"Trying extraction with {method_name}")
                result = method_func(pdf_path)
                if result and result.get('title') and result['title'] != 'Untitled Paper':
                    logging.info(f"Successfully extracted with {method_name}")
                    return result
                else:
                    logging.warning(f"{method_name} extraction produced poor results")
            except Exception as e:
                last_error = e
                logging.error(f"Error with {method_name}: {str(e)}")
                continue
        
        # Final fallback with cleaned filename
        logging.warning("All extraction methods failed, using filename fallback")
        filename = os.path.basename(pdf_path).replace('.pdf', '').replace('_', ' ').replace('-', ' ')
        # Capitalize words for a nicer title
        filename = ' '.join(word.capitalize() for word in filename.split())
        
        return {
            'title': filename or 'Untitled Paper',
            'abstract': f'Error extracting text from PDF. Last error: {str(last_error) if last_error else "Unknown error"}',
            'full_text': '',
            'keywords': [],
            'authors': []
        }
    
    def _extract_with_pymupdf(self, pdf_path: str) -> Dict:
        """Extract text using PyMuPDF (fitz) - Most reliable"""
        if 'PyMuPDF' not in PDF_LIBRARIES:
            raise ImportError("PyMuPDF not available")
        
        text_content = []
        
        try:
            doc = fitz.open(pdf_path)
            
            for page_num in range(doc.page_count):
                page = doc.load_page(page_num)
                text = page.get_text()
                if text.strip():
                    text_content.append(text)
            
            doc.close()
            
        except Exception as e:
            logging.error(f"PyMuPDF extraction error: {e}")
            raise e
        
        full_text = '\n'.join(text_content)
        return self._process_extracted_text(full_text)
    
    def _extract_with_pdfminer(self, pdf_path: str) -> Dict:
        """Extract text using PDFMiner - Good for complex layouts"""
        if 'PDFMiner' not in PDF_LIBRARIES:
            raise ImportError("PDFMiner not available")
        
        try:
            # High-level text extraction
            full_text = extract_text(pdf_path)
            
            if not full_text.strip():
                # Try detailed extraction for complex PDFs
                full_text = self._extract_with_pdfminer_detailed(pdf_path)
            
        except Exception as e:
            logging.error(f"PDFMiner extraction error: {e}")
            raise e
        
        return self._process_extracted_text(full_text)
    
    def _extract_with_pdfminer_detailed(self, pdf_path: str) -> str:
        """Detailed PDFMiner extraction for complex layouts"""
        text_content = []
        
        for page_layout in extract_pages(pdf_path):
            for element in page_layout:
                if isinstance(element, LTTextContainer):
                    text_content.append(element.get_text())
        
        return '\n'.join(text_content)
    
    def _extract_with_pypdf2(self, pdf_path: str) -> Dict:
        """Extract text using PyPDF2 - Fallback option"""
        if 'PyPDF2' not in PDF_LIBRARIES:
            raise ImportError("PyPDF2 not available")
        
        text_content = []
        
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page in pdf_reader.pages:
                    text = page.extract_text()
                    if text.strip():
                        text_content.append(text)
        
        except Exception as e:
            logging.error(f"PyPDF2 extraction error: {e}")
            raise e
        
        full_text = '\n'.join(text_content)
        return self._process_extracted_text(full_text)
    
    def _extract_with_pdfplumber(self, pdf_path: str) -> Dict:
        """Extract text using pdfplumber - Good for tables and structured data"""
        if 'pdfplumber' not in PDF_LIBRARIES:
            raise ImportError("pdfplumber not available")
        
        text_content = []
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text and text.strip():
                        text_content.append(text)
        
        except Exception as e:
            logging.error(f"pdfplumber extraction error: {e}")
            raise e
        
        full_text = '\n'.join(text_content)
        return self._process_extracted_text(full_text)
    
    def _process_extracted_text(self, full_text: str) -> Dict:
        """Process extracted text to identify key sections with improved precision"""
        if not full_text or not full_text.strip():
            logging.warning("No text extracted from PDF")
            return {
                'title': 'Untitled Paper',
                'abstract': 'No text could be extracted from this PDF',
                'full_text': '',
                'keywords': [],
                'authors': []
            }
        
        # Clean up the text but preserve line breaks for section detection
        clean_text = re.sub(r'[ \t]+', ' ', full_text)  # Replace multiple spaces/tabs with single space
        clean_text = re.sub(r'\n+', '\n', clean_text)     # Replace multiple newlines with single
        clean_text = clean_text.strip()
        
        # Log some debug info
        logging.info(f"Extracted text length: {len(clean_text)} characters")
        logging.info(f"First 200 characters: {clean_text[:200]}...")
        
        # Identify document structure first
        structure = self._identify_document_structure(clean_text)
        
        # Extract different sections using structure information
        title = self._extract_title_improved(clean_text, structure)
        authors = self._extract_authors_improved(clean_text, structure)
        abstract = self._extract_abstract_improved(clean_text, structure)
        keywords = self._extract_keywords_improved(clean_text, structure)
        
        # Log extraction results
        logging.info(f"Extracted title: {title[:100]}...")
        logging.info(f"Extracted abstract: {abstract[:100]}...")
        logging.info(f"Extracted {len(keywords)} keywords: {keywords[:5]}")
        logging.info(f"Extracted {len(authors)} authors: {authors[:3]}")
        
        return {
            'title': title,
            'abstract': abstract,
            'full_text': clean_text,
            'keywords': keywords,
            'authors': authors
        }
    
    # Old extraction methods - replaced by improved versions
    # Keeping these commented out for reference if needed
    """
    def _extract_title(self, text: str) -> str:
        # This method has been replaced by _extract_title_improved()
        pass
    
    def _extract_abstract(self, text: str) -> str:
        # This method has been replaced by _extract_abstract_improved()
        pass
    
    def _extract_keywords(self, text: str) -> List[str]:
        # This method has been replaced by _extract_keywords_improved()
        pass
    
    def _extract_authors(self, text: str) -> List[str]:
        # This method has been replaced by _extract_authors_improved()
        pass
    """
    
    def _identify_document_structure(self, text: str) -> Dict:
        """Identify key sections and their positions in the document"""
        lines = text.split('\n')
        structure = {
            'title_range': (0, min(30, len(lines))),
            'authors_range': (0, min(20, len(lines))),
            'abstract_start': None,
            'abstract_end': None,
            'keywords_start': None,
            'keywords_end': None,
            'introduction_start': None,
            'content_sections': []
        }
        
        # Find section markers
        for i, line in enumerate(lines):
            line_lower = line.strip().lower()
            
            # Abstract section
            if re.match(r'^\s*abstract\s*:?\s*$', line_lower):
                structure['abstract_start'] = i
            elif structure['abstract_start'] and not structure['abstract_end']:
                if re.match(r'^\s*(?:keywords?|introduction|1\.|i\.|background)\s*:?\s*$', line_lower):
                    structure['abstract_end'] = i
            
            # Keywords section - detect both standalone "Keywords" and "Keywords:" inline
            if re.match(r'^\s*keywords?\s*:?\s*$', line_lower):
                structure['keywords_start'] = i
            elif re.match(r'^\s*keywords?\s*:', line_lower):  # Keywords: followed by content on same line
                structure['keywords_start'] = i
            elif structure['keywords_start'] and not structure['keywords_end']:
                if re.match(r'^\s*(?:introduction|1\.|i\.|background|method)\s*:?\s*$', line_lower):
                    structure['keywords_end'] = i
            
            # Introduction section
            if re.match(r'^\s*(?:introduction|1\.|i\.)\s*:?\s*$', line_lower):
                structure['introduction_start'] = i
                # Adjust authors range to end before introduction
                if structure['introduction_start'] < 30:
                    structure['authors_range'] = (0, structure['introduction_start'])
        
        return structure
    
    def _extract_title_improved(self, text: str, structure: Dict) -> str:
        """Improved title extraction using document structure"""
        lines = text.split('\n')
        start, end = structure['title_range']
        search_lines = lines[start:end]
        
        # Skip lines that are clearly not titles
        skip_patterns = [
            r'^\s*$',  # empty lines
            r'^\s*(?:research\s+)?paper\s*$',  # just "paper" or "research paper"
            r'^\s*\d+\s*$',  # page numbers
            r'^\s*(?:abstract|keywords?|introduction)\s*:?\s*$',  # section headers
            r'\b(?:university|department|email|@)\b',  # institutional info
            r'^\s*(?:figure|table|fig\.|tab\.)\s*\d',  # figure/table captions
        ]
        
        potential_titles = []
        
        for i, line in enumerate(search_lines):
            if not line.strip() or len(line.strip()) < 10 or len(line.strip()) > 200:
                continue
            
            # Skip unwanted patterns
            should_skip = False
            for pattern in skip_patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    should_skip = True
                    break
            
            if should_skip:
                continue
            
            # Calculate title score
            score = self._calculate_title_score_improved(line, i)
            if score > 50:
                potential_titles.append((line.strip(), score))
        
        if potential_titles:
            potential_titles.sort(key=lambda x: x[1], reverse=True)
            title = potential_titles[0][0]
            title = re.sub(r'\s+', ' ', title).strip()
            # Limit title length to prevent excessively long titles
            return title[:1000] if len(title) > 1000 else title
        
        return "Untitled Paper"
    
    def _calculate_title_score_improved(self, line: str, position: int) -> int:
        """Improved title scoring with better heuristics"""
        score = 100
        
        # Word count (titles typically 3-20 words)
        words = line.split()
        word_count = len(words)
        
        if 4 <= word_count <= 15:
            score += 30
        elif 16 <= word_count <= 20:
            score += 15
        elif word_count < 4 or word_count > 25:
            score -= 30
        
        # Position bonus (earlier is better)
        score += max(0, 20 - position * 2)
        
        # Capitalization patterns
        if words:
            capital_words = sum(1 for word in words if word[0].isupper())
            if capital_words >= word_count * 0.7:  # Most words capitalized
                score += 25
            elif line[0].isupper():  # At least first word capitalized
                score += 15
        
        # Content indicators
        title_indicators = [
            'analysis', 'study', 'research', 'investigation', 'approach', 'method',
            'system', 'model', 'framework', 'algorithm', 'evaluation', 'review',
            'using', 'based', 'novel', 'improved', 'efficient'
        ]
        
        indicator_count = sum(1 for indicator in title_indicators 
                            if indicator in line.lower())
        score += min(indicator_count * 8, 25)
        
        # Punctuation patterns
        if line.endswith(':'):  # Titles usually don't end with colons
            score -= 20
        elif not line.endswith('.'):  # Good - titles usually don't end with periods
            score += 10
        
        # Length bonus
        if 30 <= len(line) <= 120:
            score += 15
        
        return max(0, score)
    
    def _extract_authors_improved(self, text: str, structure: Dict) -> List[str]:
        """Improved author extraction with better precision"""
        lines = text.split('\n')
        start, end = structure['authors_range']
        search_lines = [line.strip() for line in lines[start:end] if line.strip()]
        
        authors = set()
        
        # Two-pass approach: first identify potential names, then validate with context
        potential_names = []
        affiliations = []
        
        # Pass 1: Categorize lines
        for i, line in enumerate(search_lines):
            # Skip very short or very long lines
            if len(line) < 5 or len(line) > 100:
                continue
            
            # Skip common non-author patterns
            skip_patterns = [
                r'^\s*(?:research\s+)?paper\s*',
                r'^\s*(?:abstract|keywords?|introduction)\s*:?\s*$',
                r'\d{4}',  # years
                r'\bpp\.|\bvol\.|\bissue\b',  # publication info
                r'@',  # email
            ]
            
            should_skip = False
            for pattern in skip_patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    should_skip = True
                    break
            
            if should_skip:
                continue
            
            # Check if this is an affiliation line
            affiliation_keywords = ['university', 'college', 'institute', 'department', 'school', 'laboratory', 'lab']
            is_affiliation = any(keyword in line.lower() for keyword in affiliation_keywords)
            
            if is_affiliation:
                affiliations.append((i, line))
                continue
            
            # Check if this looks like a title (too many technical terms)
            title_indicators = ['machine', 'learning', 'deep', 'neural', 'network', 'classification', 
                              'text', 'approach', 'framework', 'novel', 'method', 'algorithm', 'analysis']
            title_word_count = sum(1 for word in title_indicators if word in line.lower())
            if title_word_count >= 2 or ':' in line:
                continue
            
            # Check if this looks like a person's name
            name_patterns = [
                r'^\s*([A-Z][a-z]+\s+[A-Z][a-z]+)\s*$',  # "First Last"
                r'^\s*([A-Z][a-z]+\s+[A-Z]\s*\.\s*[A-Z][a-z]+)\s*$',  # "First M. Last"
                r'^\s*([A-Z]\s*\.\s*[A-Z][a-z]+)\s*$',  # "F. Last"
                r'^\s*([A-Z][a-z]+\s+[A-Z][a-z]+\s+[A-Z][a-z]+)\s*$',  # "First Middle Last"
            ]
            
            for pattern in name_patterns:
                match = re.search(pattern, line)
                if match:
                    name = match.group(1).strip()
                    name = re.sub(r'\s+', ' ', name)  # Clean up spacing
                    if self._is_valid_author_name(name) and not self._is_likely_title_fragment(name):
                        potential_names.append((i, name))
                    break
        
        # Pass 2: Validate names using context
        for line_idx, name in potential_names:
            # Check if there's an affiliation line nearby (within 2 lines)
            has_nearby_affiliation = False
            for aff_idx, aff_line in affiliations:
                if abs(aff_idx - line_idx) <= 2:
                    has_nearby_affiliation = True
                    break
            
            # Add name if it has good validation
            if has_nearby_affiliation or self._looks_like_real_name(name):
                authors.add(name)
        
        # Convert to list and limit
        return list(authors)[:5]
    
    def _is_valid_author_name(self, name: str) -> bool:
        """Validate if text looks like a person's name"""
        if not name or len(name) < 4 or len(name) > 50:
            return False
        
        # Should have 2-4 parts (first, middle, last)
        parts = name.split()
        if len(parts) < 2 or len(parts) > 4:
            return False
        
        # Each part should start with capital letter
        for part in parts:
            if not part[0].isupper():
                return False
            # Skip initials and very short parts
            if len(part) == 1 or (len(part) == 2 and part.endswith('.')):
                continue
            # Regular name parts should be mostly letters
            if not re.match(r'^[A-Za-z]+$', part.replace('.', '')):
                return False
        
        # Check if it's a common first name + last name pattern
        common_first_names = [
            'john', 'jane', 'michael', 'sarah', 'david', 'mary', 'james', 'lisa',
            'robert', 'jennifer', 'william', 'linda', 'richard', 'patricia', 'charles',
            'elizabeth', 'christopher', 'susan', 'daniel', 'jessica', 'matthew', 'nancy'
        ]
        
        first_part = parts[0].lower()
        # Give bonus points for common first names
        is_likely_first_name = first_part in common_first_names or len(first_part) >= 3
        
        # Avoid common false positives
        false_positives = [
            'Abstract Keywords', 'Research Paper', 'University Department',
            'Email Address', 'Page Number', 'Figure Caption', 'Text Classification',
            'Machine Learning', 'Deep Learning', 'Neural Network', 'Novel Framework'
        ]
        
        for fp in false_positives:
            if fp.lower() in name.lower():
                return False
        
        return is_likely_first_name
    
    def _is_likely_title_fragment(self, name: str) -> bool:
        """Check if a name is likely a fragment from a paper title"""
        title_indicators = [
            'machine', 'learning', 'deep', 'neural', 'network', 'classification',
            'text', 'approach', 'framework', 'novel', 'method', 'algorithm',
            'analysis', 'study', 'research', 'evaluation', 'system', 'model'
        ]
        
        name_lower = name.lower()
        for indicator in title_indicators:
            if indicator in name_lower:
                return True
        
        # Check if both parts are technical terms
        parts = name.split()
        if len(parts) == 2:
            technical_terms = [
                'machine', 'learning', 'deep', 'neural', 'text', 'novel', 'approach',
                'framework', 'method', 'classification', 'analysis', 'system'
            ]
            if (parts[0].lower() in technical_terms and 
                parts[1].lower() in technical_terms):
                return True
        
        return False
    
    def _looks_like_real_name(self, name: str) -> bool:
        """Additional validation to check if a name looks like a real person's name"""
        parts = name.split()
        if len(parts) < 2:
            return False
        
        # Check if the first part looks like a common first name
        common_first_names = [
            'john', 'jane', 'michael', 'sarah', 'david', 'mary', 'james', 'lisa',
            'robert', 'jennifer', 'william', 'linda', 'richard', 'patricia', 'charles',
            'elizabeth', 'christopher', 'susan', 'daniel', 'jessica', 'matthew', 'nancy',
            'mark', 'karen', 'paul', 'betty', 'donald', 'helen', 'george', 'sandra',
            'steven', 'donna', 'edward', 'carol', 'brian', 'ruth', 'ronald', 'sharon',
            'anthony', 'michelle', 'kevin', 'laura', 'jason', 'sarah', 'jeff', 'kimberly'
        ]
        
        first_name = parts[0].lower()
        if first_name in common_first_names:
            return True
        
        # Check if it has typical name characteristics
        # - Not too short or too long
        # - Has proper capitalization
        # - No numbers or special characters
        for part in parts:
            if len(part) < 2 or len(part) > 15:
                return False
            if not part[0].isupper() or not part[1:].islower():
                return False
            if any(char.isdigit() or char in '!@#$%^&*()' for char in part):
                return False
        
        return True
    
    def _clean_abstract_from_keywords(self, text: str) -> str:
        """Remove keywords section that might have been included in abstract"""
        # Remove anything after "Keywords:" or similar patterns
        patterns_to_remove = [
            r'\s*keywords?\s*:.*$',
            r'\s*key\s+words?\s*:.*$',
            r'\s*index\s+terms?\s*:.*$',
        ]
        
        cleaned_text = text
        for pattern in patterns_to_remove:
            cleaned_text = re.sub(pattern, '', cleaned_text, flags=re.IGNORECASE | re.DOTALL)
        
        # Also remove common section starters that might have leaked in
        section_patterns = [
            r'\s*1\s*\.\s*introduction.*$',
            r'\s*i\s*\.\s*introduction.*$',
            r'\s*introduction\s*.*$',
            r'\s*\d+\s*\.\s*[a-z].*$',  # numbered sections
        ]
        
        for pattern in section_patterns:
            cleaned_text = re.sub(pattern, '', cleaned_text, flags=re.IGNORECASE | re.DOTALL)
        
        return cleaned_text.strip()
    
    def _extract_abstract_improved(self, text: str, structure: Dict) -> str:
        """Improved abstract extraction using structure information"""
        lines = text.split('\n')
        
        # Try structured approach first
        if structure['abstract_start'] is not None:
            start = structure['abstract_start'] + 1  # Skip "Abstract" line
            end = structure['abstract_end'] if structure['abstract_end'] else min(start + 20, len(lines))
            
            abstract_lines = []
            for i in range(start, end):
                if i < len(lines):
                    line = lines[i].strip()
                    if not line:
                        continue
                    
                    # Check if this line starts a new section
                    line_lower = line.lower()
                    if (re.match(r'^\s*(?:keywords?|introduction|1\.|i\.)\s*:?\s*$', line_lower) or
                        re.match(r'^\s*keywords?\s*:', line_lower) or
                        re.match(r'^\s*\d+\.\s', line)):
                        break
                    
                    # Check if line contains "Keywords:" - stop before it
                    if re.search(r'\bkeywords?\s*:', line_lower):
                        # Split the line and only take the part before Keywords
                        keyword_match = re.search(r'(.*)\bkeywords?\s*:', line, re.IGNORECASE)
                        if keyword_match:
                            before_keywords = keyword_match.group(1).strip()
                            if before_keywords:
                                abstract_lines.append(before_keywords)
                        break
                    
                    abstract_lines.append(line)
            
            if abstract_lines:
                abstract_text = ' '.join(abstract_lines)
                abstract_text = re.sub(r'\s+', ' ', abstract_text).strip()
                
                # Validate it looks like an abstract
                if self._is_valid_abstract(abstract_text):
                    return abstract_text[:1500] + ('...' if len(abstract_text) > 1500 else '')
        
        # Fallback to pattern matching
        text_lower = text.lower()
        patterns = [
            # More precise patterns that stop at Keywords
            r'abstract[:\s\-]*([^\n]*(?:\n(?!\s*(?:keywords?\s*:|keywords?\s*$|introduction|1\.?\s|i\.?\s))[^\n]*)*)',
            r'summary[:\s\-]*([^\n]*(?:\n(?!\s*(?:keywords?\s*:|keywords?\s*$|introduction|1\.?\s|i\.?\s))[^\n]*)*)',
        ]
        
        best_abstract = None
        best_score = 0
        
        for pattern in patterns:
            matches = re.finditer(pattern, text_lower, re.MULTILINE | re.DOTALL)
            for match in matches:
                candidate = match.group(1).strip()
                if candidate and len(candidate) > 50:
                    # Additional cleanup: remove any keywords that might have slipped through
                    candidate = self._clean_abstract_from_keywords(candidate)
                    
                    score = self._score_abstract_candidate(candidate)
                    if score > best_score and score > 60:
                        best_abstract = candidate
                        best_score = score
        
        if best_abstract:
            abstract = re.sub(r'\s+', ' ', best_abstract).strip()
            return abstract[:1500] + ('...' if len(abstract) > 1500 else '')
        
        return "Abstract not found or could not be extracted."
    
    def _is_valid_abstract(self, text: str) -> bool:
        """Check if text is a valid abstract"""
        if not text or len(text) < 50:
            return False
        
        word_count = len(text.split())
        if word_count < 20 or word_count > 500:
            return False
        
        # Should have multiple sentences
        sentence_count = text.count('.') + text.count('!') + text.count('?')
        if sentence_count < 2:
            return False
        
        # Should contain abstract-like words
        abstract_words = ['research', 'study', 'analysis', 'method', 'results', 'conclusion']
        word_count_found = sum(1 for word in abstract_words if word in text.lower())
        
        return word_count_found >= 2
    
    def _score_abstract_candidate(self, text: str) -> int:
        """Score abstract candidate quality"""
        score = 100
        
        # Length scoring
        word_count = len(text.split())
        if 50 <= word_count <= 300:
            score += 30
        elif 30 <= word_count < 50 or 300 < word_count <= 400:
            score += 15
        elif word_count < 30 or word_count > 500:
            score -= 30
        
        # Content indicators
        indicators = ['research', 'study', 'analysis', 'method', 'approach', 'results', 
                     'conclusion', 'findings', 'demonstrate', 'propose', 'evaluate']
        indicator_count = sum(1 for indicator in indicators if indicator in text.lower())
        score += min(indicator_count * 5, 25)
        
        # Sentence structure
        sentence_count = text.count('.') + text.count('!') + text.count('?')
        if 3 <= sentence_count <= 8:
            score += 20
        elif sentence_count < 2:
            score -= 20
        
        # Penalties for non-abstract content
        if re.search(r'\b(?:figure|table|section)\s+\d', text, re.IGNORECASE):
            score -= 25
        if re.search(r'\b(?:email|university|department)\b', text, re.IGNORECASE):
            score -= 15
        
        return max(0, score)
    
    def _extract_keywords_improved(self, text: str, structure: Dict) -> List[str]:
        """Improved keyword extraction with better precision"""
        lines = text.split('\n')
        keywords = set()
        
        # Try structured approach first
        if structure['keywords_start'] is not None:
            start = structure['keywords_start'] + 1  # Skip "Keywords" line
            end = structure['keywords_end'] if structure['keywords_end'] else min(start + 5, len(lines))
            
            keywords_text = ''
            for i in range(start, end):
                if i < len(lines):
                    line = lines[i].strip()
                    if line and not re.match(r'^\s*(?:introduction|1\.|i\.)\s*:?\s*$', line.lower()):
                        keywords_text += ' ' + line
            
            if keywords_text:
                extracted_keywords = self._parse_keywords_text(keywords_text)
                if extracted_keywords:
                    return extracted_keywords[:10]
        
        # Pattern-based fallback
        patterns = [
            r'keywords?[:\s]+(.*?)(?=\n\s*(?:introduction|1\.|i\.|background|method))',
            r'key\s+words?[:\s]+(.*?)(?=\n\s*(?:introduction|1\.|i\.|background))',
        ]
        
        text_lower = text.lower()
        for pattern in patterns:
            match = re.search(pattern, text_lower, re.MULTILINE | re.DOTALL)
            if match:
                keywords_text = match.group(1).strip()
                extracted_keywords = self._parse_keywords_text(keywords_text)
                if extracted_keywords:
                    return extracted_keywords[:10]
        
        # Final fallback: extract technical terms
        return self._extract_technical_terms_improved(text)[:8]
    
    def _parse_keywords_text(self, text: str) -> List[str]:
        """Parse keywords from extracted keywords text"""
        if not text or len(text.strip()) < 3:
            return []
        
        # Split by common delimiters
        keywords = re.split(r'[,;·•\n]|\s+and\s+|\s+&\s+', text)
        
        # Clean and filter keywords
        cleaned_keywords = []
        for keyword in keywords:
            keyword = keyword.strip().lower()
            keyword = re.sub(r'^[^a-zA-Z]*|[^a-zA-Z]*$', '', keyword)  # Remove leading/trailing non-letters
            
            # Filter valid keywords
            if (3 <= len(keyword) <= 30 and 
                not re.match(r'^\d+$', keyword) and  # Not just numbers
                not keyword in ['and', 'or', 'the', 'of', 'in', 'for', 'with'] and  # Not stop words
                re.search(r'[a-zA-Z]', keyword)):  # Contains letters
                cleaned_keywords.append(keyword)
        
        return list(set(cleaned_keywords))  # Remove duplicates
    
    def _extract_technical_terms_improved(self, text: str) -> List[str]:
        """Improved technical term extraction"""
        technical_patterns = [
            r'\b(?:machine\s+learning|deep\s+learning|neural\s+network|artificial\s+intelligence)\b',
            r'\b(?:algorithm|optimization|classification|clustering|regression)\b',
            r'\b(?:data\s+(?:mining|analysis|science)|big\s+data)\b',
            r'\b(?:natural\s+language|computer\s+vision|pattern\s+recognition)\b',
            r'\b(?:framework|methodology|approach|technique|model)\b',
        ]
        
        keywords = set()
        text_lower = text.lower()
        
        for pattern in technical_patterns:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                if len(match) >= 4:  # Only reasonably long terms
                    keywords.add(match.strip())
        
        return list(keywords)
    
    def validate_pdf(self, file_path: str) -> bool:
        """Validate if file is a readable PDF"""
        if not file_path.lower().endswith('.pdf'):
            return False
        
        try:
            if PDF_LIBRARY == 'PyPDF2':
                with open(file_path, 'rb') as file:
                    PyPDF2.PdfReader(file)
            elif PDF_LIBRARY == 'pdfplumber':
                with pdfplumber.open(file_path) as pdf:
                    if len(pdf.pages) == 0:
                        return False
            return True
        except Exception:
            return False

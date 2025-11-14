import os
import re
import signal
from typing import Dict, List, Optional
import logging
from contextlib import contextmanager
import time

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

# Simple timeout for Windows compatibility
class TimeoutException(Exception):
    pass

class PDFExtractionService:
    """Service for extracting text and metadata from PDF files"""
    
    def __init__(self):
        self.supported_formats = ['.pdf']
    
    def extract_paper_data(self, pdf_path: str) -> Optional[Dict]:
        """Extract key information from a research paper PDF with timeout protection"""
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        logging.info(f"Starting PDF extraction for: {pdf_path}")
        
        if not PDF_LIBRARIES:
            logging.warning("No PDF libraries available")
            filename = os.path.basename(pdf_path).replace('.pdf', '').replace('_', ' ').replace('-', ' ')
            return {
                'title': filename,
                'abstract': 'PDF text extraction not available. Please install PyMuPDF, PDFMiner, PyPDF2, or pdfplumber.',
                'full_text': '',
                'keywords': [],
                'authors': []
            }
        
        # Try simple extraction with timeout protection
        try:
            start_time = time.time()
            
            # Try PyMuPDF first (most reliable and fastest)
            if 'PyMuPDF' in PDF_LIBRARIES:
                result = self._extract_with_pymupdf_simple(pdf_path, start_time)
                if result:
                    return result
            
            # Fallback to PyPDF2 if available
            if 'PyPDF2' in PDF_LIBRARIES:
                result = self._extract_with_pypdf2_simple(pdf_path, start_time)
                if result:
                    return result
            
            # If all methods fail, use filename
            logging.warning("All extraction methods failed, using filename fallback")
            filename = os.path.basename(pdf_path).replace('.pdf', '').replace('_', ' ').replace('-', ' ')
            filename = ' '.join(word.capitalize() for word in filename.split())
            
            return {
                'title': filename or 'Untitled Paper',
                'abstract': 'Could not extract text from PDF, but file was processed successfully.',
                'full_text': '',
                'keywords': [],
                'authors': []
            }
            
        except Exception as e:
            logging.error(f"PDF extraction error: {str(e)}")
            filename = os.path.basename(pdf_path).replace('.pdf', '').replace('_', ' ').replace('-', ' ')
            filename = ' '.join(word.capitalize() for word in filename.split())
            
            return {
                'title': filename or 'Untitled Paper', 
                'abstract': f'Error processing PDF: {str(e)}',
                'full_text': '',
                'keywords': [],
                'authors': []
            }
    
    def _extract_with_pymupdf_simple(self, pdf_path: str, start_time: float) -> Optional[Dict]:
        """Simple PyMuPDF extraction with timeout"""
        if 'PyMuPDF' not in PDF_LIBRARIES:
            return None
        
        try:
            doc = fitz.open(pdf_path)
            text_content = []
            
            # Limit to first 10 pages to prevent hanging
            max_pages = min(doc.page_count, 10)
            
            for page_num in range(max_pages):
                # Check timeout (max 30 seconds)
                if time.time() - start_time > 30:
                    logging.warning("PDF extraction timeout, stopping")
                    break
                    
                page = doc.load_page(page_num)
                text = page.get_text()
                if text.strip():
                    text_content.append(text)
            
            doc.close()
            
            if text_content:
                full_text = '\n'.join(text_content)
                return self._process_text_simple(full_text)
            
        except Exception as e:
            logging.error(f"PyMuPDF simple extraction error: {e}")
        
        return None
    
    def _extract_with_pypdf2_simple(self, pdf_path: str, start_time: float) -> Optional[Dict]:
        """Simple PyPDF2 extraction with timeout"""
        if 'PyPDF2' not in PDF_LIBRARIES:
            return None
        
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text_content = []
                
                # Limit to first 10 pages
                max_pages = min(len(pdf_reader.pages), 10)
                
                for i in range(max_pages):
                    # Check timeout
                    if time.time() - start_time > 30:
                        logging.warning("PDF extraction timeout, stopping")
                        break
                        
                    page = pdf_reader.pages[i]
                    text = page.extract_text()
                    if text.strip():
                        text_content.append(text)
                
                if text_content:
                    full_text = '\n'.join(text_content)
                    return self._process_text_simple(full_text)
        
        except Exception as e:
            logging.error(f"PyPDF2 simple extraction error: {e}")
        
        return None
    
    def _process_text_simple(self, full_text: str) -> Dict:
        """Simple text processing without complex regex"""
        if not full_text or len(full_text) < 50:
            return None
        
        lines = full_text.split('\n')
        clean_lines = [line.strip() for line in lines if line.strip()]
        
        # Extract title (first meaningful line)
        title = "Untitled Paper"
        for line in clean_lines[:20]:
            if len(line) > 10 and len(line) < 200 and not line.lower().startswith(('abstract', 'keywords', 'introduction')):
                title = line
                break
        
        # Extract abstract (improved detection and content capture)
        abstract = "Abstract not found"
        abstract_started = False
        abstract_lines = []
        
        for i, line in enumerate(clean_lines):
            line_lower = line.lower().strip()
            
            # More flexible abstract detection
            if (line_lower == 'abstract' or 
                line_lower.startswith('abstract:') or 
                line_lower.startswith('abstract -') or
                line_lower.startswith('abstract.') or
                (line_lower.startswith('abstract') and len(line_lower) < 15)):
                abstract_started = True
                # If the abstract starts on the same line, capture it
                if ':' in line or '-' in line or '.' in line:
                    abstract_content = line.split(':', 1)[-1].split('-', 1)[-1].split('.', 1)[-1].strip()
                    if len(abstract_content) > 20:  # Only if substantial content
                        abstract_lines.append(abstract_content)
                continue
            elif abstract_started:
                # Stop conditions - be more careful about stopping
                if (line_lower.startswith(('keywords:', 'key words:', 'index terms:')) or
                    line_lower.startswith(('introduction', '1. introduction', 'i. introduction')) or
                    line_lower.startswith(('background', 'method', 'literature review')) or
                    (line_lower.startswith(('1.', 'i.', '2.', 'ii.')) and len(line_lower) < 20)):
                    break
                
                # Include lines with more flexible length criteria
                if len(line) > 5:  # Accept shorter lines that might be part of abstract
                    abstract_lines.append(line)
                    
                # Stop if we have enough content (word count based)
                total_words = sum(len(l.split()) for l in abstract_lines)
                if total_words > 300:  # Reasonable abstract length
                    break
        
        if abstract_lines:
            abstract = ' '.join(abstract_lines)
            # Clean up the abstract
            abstract = ' '.join(abstract.split())  # Remove extra whitespace
            # Don't truncate too aggressively - abstracts can be longer
            if len(abstract) > 2000:
                abstract = abstract[:1997] + '...'
        
        # Improved keywords extraction
        keywords = []
        keywords_started = False
        keyword_lines = []
        
        for line in clean_lines:
            line_lower = line.lower().strip()
            
            # Detect keywords section
            if (line_lower.startswith('keywords:') or 
                line_lower.startswith('key words:') or 
                line_lower.startswith('index terms:') or
                line_lower == 'keywords' or
                line_lower == 'key words'):
                keywords_started = True
                
                # Extract keywords from the same line if present
                if ':' in line:
                    keyword_text = line.split(':', 1)[1].strip()
                    if keyword_text:
                        keyword_lines.append(keyword_text)
                continue
                
            elif keywords_started:
                # Stop at next section
                if (line_lower.startswith(('introduction', '1.', 'i.', 'background', 'method')) or
                    len(line_lower) > 50):  # Long lines likely start new section
                    break
                    
                # Collect keyword lines
                if len(line) > 2:
                    keyword_lines.append(line)
                    
                # Stop if we have enough
                if len(' '.join(keyword_lines)) > 200:
                    break
        
        # Process collected keyword text
        if keyword_lines:
            keyword_text = ' '.join(keyword_lines)
            # Split by various delimiters
            keywords = []
            for delimiter in [',', ';', '•', '·', '\n']:
                if delimiter in keyword_text:
                    keywords = [k.strip().rstrip('.') for k in keyword_text.split(delimiter) if k.strip()]
                    break
            
            # Clean up keywords
            cleaned_keywords = []
            for kw in keywords:
                kw = kw.strip().lower()
                # Remove common prefixes/suffixes
                kw = kw.replace('keywords:', '').replace('key words:', '').strip()
                if len(kw) > 2 and len(kw) < 50:  # Reasonable length
                    cleaned_keywords.append(kw)
                    
            keywords = cleaned_keywords[:15]  # Allow more keywords
        
        # Extract methodology and conclusion sections (require more full text)
        methodology = ""
        conclusion = ""
        if len(full_text) > 500:  # Only attempt if we have substantial text
            try:
                from services.nlp_service import AdvancedNLPService
                nlp_service = AdvancedNLPService()
                methodology = nlp_service.extract_methodology_advanced(full_text)
                conclusion = nlp_service.extract_conclusion_advanced(full_text)
            except Exception as e:
                logging.warning(f"Could not extract methodology/conclusion: {e}")
                methodology = "Methodology section not available"
                conclusion = "Conclusion section not available"
        
        return {
            'title': title[:600],  # Allow slightly longer titles
            'abstract': abstract,  # Use improved abstract (already limited to 2000 chars)
            'methodology': methodology,  # Add methodology extraction
            'conclusion': conclusion,  # Add conclusion extraction
            'full_text': full_text[:8000],  # Allow more full text content
            'keywords': keywords,  # Use improved keywords list
            'authors': self._extract_authors_conservative(clean_lines)  # Conservative author extraction
        }
    
    def validate_pdf(self, file_path: str) -> bool:
        """Validate if file is a readable PDF"""
        if not file_path.lower().endswith('.pdf'):
            return False
        
        try:
            if 'PyMuPDF' in PDF_LIBRARIES:
                doc = fitz.open(file_path)
                doc.close()
                return True
            elif 'PyPDF2' in PDF_LIBRARIES:
                with open(file_path, 'rb') as file:
                    PyPDF2.PdfReader(file)
                return True
        except Exception:
            return False
        
        return True
    
    def _extract_authors_conservative(self, clean_lines: List[str]) -> List[str]:
        """Very conservative author extraction - only extract obvious author patterns"""
        authors = []
        
        # Only look in the first 30 lines where authors are typically located
        search_lines = clean_lines[:30]
        
        # Look for author patterns only after title and before abstract
        in_author_section = False
        found_title = False
        
        for i, line in enumerate(search_lines):
            line_lower = line.lower().strip()
            
            # Skip empty lines
            if not line_lower:
                continue
            
            # Stop if we hit abstract or keywords
            if line_lower.startswith(('abstract', 'keywords')):
                break
                
            # Skip obviously non-author lines
            if (line_lower.startswith(('university', 'department', 'email', 'phone', 'address')) or
                '@' in line_lower or
                'www.' in line_lower or 
                len(line) > 100):  # Too long to be just names
                continue
                
            # Look for very specific author patterns
            # Pattern 1: "FirstName LastName" (at least 2 words, both capitalized)
            name_pattern = r'^\s*([A-Z][a-z]{2,}\s+[A-Z][a-z]{2,})(?:\s+[A-Z][a-z]{2,})?\s*$'
            match = re.match(name_pattern, line)
            if match:
                name = match.group(1).strip()
                # Additional validation - must not be common false positives
                false_positives = {
                    'research paper', 'machine learning', 'deep learning', 'natural language',
                    'computer vision', 'data science', 'artificial intelligence', 'neural network',
                    'text classification', 'pattern recognition', 'image processing'
                }
                if name.lower() not in false_positives and len(name.split()) >= 2:
                    authors.append(name)
                    if len(authors) >= 5:  # Limit to 5 authors max
                        break
        
        return authors

import random
from typing import List, Dict, Optional
from datetime import datetime, timedelta

class PaperSearchService:
    """Service for searching research papers from digital libraries"""
    
    def __init__(self):
        self.libraries = {
            'google_scholar': 'Google Scholar',
            'ieee_xplore': 'IEEE Xplore',
            'acm': 'ACM Digital Library',
            'sciencedirect': 'ScienceDirect',
            'pubmed': 'PubMed'
        }
        
        # Sample paper templates for mock results
        self.sample_papers = [
            {
                'title_template': 'Deep Learning Approaches for {query}',
                'authors': ['John Smith', 'Jane Doe'],
                'journal': 'Journal of Machine Learning Research',
                'keywords': ['deep learning', 'machine learning', 'neural networks']
            },
            {
                'title_template': 'A Survey on {query} in Computer Science',
                'authors': ['Alice Johnson', 'Bob Wilson'],
                'journal': 'ACM Computing Surveys',
                'keywords': ['survey', 'computer science', 'analysis']
            },
            {
                'title_template': 'Novel {query} Techniques Using AI',
                'authors': ['Carol Brown', 'David Lee'],
                'journal': 'IEEE Transactions on AI',
                'keywords': ['artificial intelligence', 'techniques', 'innovation']
            },
            {
                'title_template': 'Comparative Analysis of {query} Methods',
                'authors': ['Eve Davis', 'Frank Miller'],
                'journal': 'Computer Science Review',
                'keywords': ['comparative analysis', 'methods', 'evaluation']
            },
            {
                'title_template': 'Efficient {query} Algorithms for Large-Scale Data',
                'authors': ['Grace Chen', 'Henry Taylor'],
                'journal': 'Data Science Journal',
                'keywords': ['algorithms', 'efficiency', 'big data']
            }
        ]
    
    def get_available_libraries(self) -> Dict[str, str]:
        """Get list of available digital libraries"""
        return self.libraries
    
    def search_papers(self, query: str, libraries: List[str]) -> List[Dict]:
        """
        Search for papers in specified digital libraries
        Note: This is a mock implementation. In production, this would integrate with actual APIs.
        """
        results = []
        
        for library in libraries:
            if library in self.libraries:
                # Generate mock results for each library
                library_results = self._generate_mock_results(query, library)
                results.extend(library_results)
        
        return results
    
    def _generate_mock_results(self, query: str, library: str) -> List[Dict]:
        """Generate mock search results for a library"""
        # In a real implementation, this would call the actual library API
        results = []
        
        # Generate 2-5 mock results per library
        num_results = random.randint(2, 5)
        
        for i in range(num_results):
            template = random.choice(self.sample_papers)
            
            # Create a realistic paper result
            paper = {
                'title': template['title_template'].format(query=query.title()),
                'authors': template['authors'],
                'abstract': self._generate_abstract(query, template['keywords']),
                'year': random.randint(2018, 2024),
                'journal': template['journal'],
                'doi': f"10.{random.randint(1000, 9999)}/{random.randint(100000, 999999)}",
                'source': self.libraries[library],
                'library_id': library,
                'keywords': template['keywords'] + [query.lower()],
                'url': f"https://{library}.example.com/paper/{random.randint(1000, 9999)}"
            }
            
            results.append(paper)
        
        return results
    
    def _generate_abstract(self, query: str, keywords: List[str]) -> str:
        """Generate a mock abstract"""
        abstracts = [
            f"This paper presents a comprehensive study on {query.lower()}. "
            f"We propose novel approaches that leverage {', '.join(keywords[:2])} "
            f"to improve performance and efficiency. Our experimental results "
            f"demonstrate significant improvements over existing methods.",
            
            f"In this work, we investigate {query.lower()} and its applications "
            f"in modern computing systems. Through extensive analysis using "
            f"{', '.join(keywords[:2])}, we provide insights that advance "
            f"the current state of the art.",
            
            f"We present a new framework for {query.lower()} that addresses "
            f"key challenges in the field. Our approach incorporates "
            f"{', '.join(keywords[:2])} to achieve better results than "
            f"traditional methods. Experimental validation confirms the effectiveness "
            f"of our proposed solution."
        ]
        
        return random.choice(abstracts)
    
    def suggest_category(self, keywords: List[str], title: str, abstract: str) -> str:
        """Suggest a category based on paper content"""
        # Simple keyword-based categorization
        text = ' '.join([title.lower(), abstract.lower()] + [k.lower() for k in keywords])
        
        category_keywords = {
            'Machine Learning': ['machine learning', 'ml', 'neural', 'deep learning', 'training'],
            'Artificial Intelligence': ['artificial intelligence', 'ai', 'intelligent', 'cognitive'],
            'Computer Vision': ['computer vision', 'image', 'visual', 'detection', 'recognition'],
            'Natural Language Processing': ['nlp', 'natural language', 'text', 'language model'],
            'Data Science': ['data science', 'analytics', 'big data', 'statistics'],
            'Cybersecurity': ['security', 'cyber', 'encryption', 'attack', 'vulnerability'],
            'Software Engineering': ['software', 'engineering', 'development', 'programming'],
            'Database Systems': ['database', 'sql', 'nosql', 'storage', 'query'],
            'Robotics': ['robot', 'robotics', 'automation', 'control']
        }
        
        best_match = 'Computer Science'
        max_score = 0
        
        for category, cat_keywords in category_keywords.items():
            score = sum(1 for keyword in cat_keywords if keyword in text)
            if score > max_score:
                max_score = score
                best_match = category
        
        return best_match if max_score > 0 else 'Computer Science'

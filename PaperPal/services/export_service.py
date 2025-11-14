import os
import csv
import tempfile
from typing import List
from datetime import datetime
from models import ResearchPaper

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

class ExportService:
    """Service for exporting research paper data"""
    
    def __init__(self):
        self.temp_dir = tempfile.gettempdir()
    
    def export_to_csv(self, papers) -> str:
        """Export papers to CSV format"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(self.temp_dir, f"research_papers_{timestamp}.csv")
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [
                'ID', 'Title', 'Authors', 'Abstract', 'Methodology', 'Conclusion',
                'Publication Year', 'Journal', 'Keywords', 'DOI', 'Source Library', 
                'Category', 'Created At', 'Has PDF'
            ]
            
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for paper in papers:
                # Handle both ResearchPaper objects and dictionaries
                if isinstance(paper, dict):
                    row = {
                        'ID': paper.get('id', ''),
                        'Title': paper.get('title', ''),
                        'Authors': paper.get('authors', ''),
                        'Abstract': paper.get('abstract', ''),
                        'Methodology': paper.get('methodology', ''),
                        'Conclusion': paper.get('conclusion', ''),
                        'Publication Year': paper.get('publication_year', ''),
                        'Journal': paper.get('journal', ''),
                        'Keywords': paper.get('keywords', ''),
                        'DOI': paper.get('doi', ''),
                        'Source Library': paper.get('source_library', ''),
                        'Category': paper.get('category', ''),
                        'Created At': paper.get('created_at', ''),
                        'Has PDF': paper.get('has_pdf', 'No')
                    }
                else:
                    # ResearchPaper object
                    row = {
                        'ID': paper.id,
                        'Title': paper.title,
                        'Authors': '; '.join(paper.authors) if paper.authors else '',
                        'Abstract': paper.abstract or '',
                        'Methodology': paper.methodology or '',
                        'Conclusion': paper.conclusion or '',
                        'Publication Year': paper.publication_year or '',
                        'Journal': paper.journal or '',
                        'Keywords': '; '.join(paper.keywords) if paper.keywords else '',
                        'DOI': paper.doi or '',
                        'Source Library': paper.source_library or '',
                        'Category': paper.category.name if paper.category else '',
                        'Created At': paper.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                        'Has PDF': 'Yes' if paper.pdf_path else 'No'
                    }
                
                writer.writerow(row)
        
        return filename
    
    def export_to_excel(self, papers) -> str:
        """Export papers to Excel format"""
        if not PANDAS_AVAILABLE:
            # Fallback to CSV if pandas is not available
            return self.export_to_csv(papers)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(self.temp_dir, f"research_papers_{timestamp}.xlsx")
        
        # Prepare data for DataFrame
        data = []
        for paper in papers:
            if isinstance(paper, dict):
                # Dictionary format
                row = {
                    'ID': paper.get('id', ''),
                    'Title': paper.get('title', ''),
                    'Authors': paper.get('authors', ''),
                    'Abstract': paper.get('abstract', ''),
                    'Methodology': paper.get('methodology', ''),
                    'Conclusion': paper.get('conclusion', ''),
                    'Publication Year': paper.get('publication_year', ''),
                    'Journal': paper.get('journal', ''),
                    'Keywords': paper.get('keywords', ''),
                    'DOI': paper.get('doi', ''),
                    'Source Library': paper.get('source_library', ''),
                    'Category': paper.get('category', ''),
                    'Created At': paper.get('created_at', ''),
                    'Has PDF': paper.get('has_pdf', 'No'),
                    'PDF Path': paper.get('pdf_path', '')
                }
            else:
                # ResearchPaper object
                row = {
                    'ID': paper.id,
                    'Title': paper.title,
                    'Authors': '; '.join(paper.authors) if paper.authors else '',
                    'Abstract': paper.abstract or '',
                    'Methodology': paper.methodology or '',
                    'Conclusion': paper.conclusion or '',
                    'Publication Year': paper.publication_year or '',
                    'Journal': paper.journal or '',
                    'Keywords': '; '.join(paper.keywords) if paper.keywords else '',
                    'DOI': paper.doi or '',
                    'Source Library': paper.source_library or '',
                    'Category': paper.category.name if paper.category else '',
                    'Created At': paper.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                    'Has PDF': 'Yes' if paper.pdf_path else 'No',
                    'PDF Path': paper.pdf_path or ''
                }
            data.append(row)
        
        # Create DataFrame and export
        df = pd.DataFrame(data)
        
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Main data sheet
            df.to_excel(writer, sheet_name='Research Papers', index=False)
            
            # Summary sheet
            summary_data = self._create_summary_data(papers)
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            # Category breakdown sheet
            category_data = self._create_category_breakdown(papers)
            category_df = pd.DataFrame(category_data)
            category_df.to_excel(writer, sheet_name='Categories', index=False)
        
        return filename
    
    def _create_summary_data(self, papers: List[ResearchPaper]) -> List[dict]:
        """Create summary statistics"""
        total_papers = len(papers)
        papers_with_pdf = len([p for p in papers if p.pdf_path])
        unique_sources = len(set(p.source_library for p in papers))
        unique_categories = len(set(p.category for p in papers))
        
        # Year distribution
        years = [p.publication_year for p in papers if p.publication_year]
        avg_year = sum(years) / len(years) if years else 0
        
        return [
            {'Metric': 'Total Papers', 'Value': total_papers},
            {'Metric': 'Papers with PDF', 'Value': papers_with_pdf},
            {'Metric': 'Unique Sources', 'Value': unique_sources},
            {'Metric': 'Unique Categories', 'Value': unique_categories},
            {'Metric': 'Average Publication Year', 'Value': round(avg_year, 1) if avg_year else 'N/A'},
            {'Metric': 'Export Date', 'Value': datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        ]
    
    def _create_category_breakdown(self, papers: List[ResearchPaper]) -> List[dict]:
        """Create category breakdown"""
        category_counts = {}
        for paper in papers:
            category = paper.category or 'Uncategorized'
            category_counts[category] = category_counts.get(category, 0) + 1
        
        return [
            {'Category': category, 'Count': count, 'Percentage': f"{(count/len(papers)*100):.1f}%"}
            for category, count in sorted(category_counts.items(), key=lambda x: x[1], reverse=True)
        ]
    
    def export_filtered_data(self, papers: List[ResearchPaper], filters: dict) -> str:
        """Export filtered data based on criteria"""
        filtered_papers = papers
        
        # Apply filters
        if filters.get('category'):
            filtered_papers = [p for p in filtered_papers if p.category == filters['category']]
        
        if filters.get('source'):
            filtered_papers = [p for p in filtered_papers if p.source_library == filters['source']]
        
        if filters.get('year_from'):
            filtered_papers = [p for p in filtered_papers 
                             if p.publication_year and p.publication_year >= filters['year_from']]
        
        if filters.get('year_to'):
            filtered_papers = [p for p in filtered_papers 
                             if p.publication_year and p.publication_year <= filters['year_to']]
        
        # Export based on format preference
        format_type = filters.get('format', 'csv')
        if format_type == 'excel':
            return self.export_to_excel(filtered_papers)
        else:
            return self.export_to_csv(filtered_papers)

from datetime import datetime
from typing import List, Optional
from app import db
from sqlalchemy import String, Integer, Text, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column
from flask_login import UserMixin


class User(UserMixin, db.Model):
    """User model for authentication"""
    __tablename__ = 'users'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    first_name: Mapped[Optional[str]] = mapped_column(String(50))
    last_name: Mapped[Optional[str]] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    is_active: Mapped[bool] = mapped_column(default=True)


class ResearchPaper(db.Model):
    """Research paper model"""
    __tablename__ = 'research_papers'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(1000), nullable=False)
    authors: Mapped[List[str]] = mapped_column(JSON, default=list)
    abstract: Mapped[Optional[str]] = mapped_column(Text)
    methodology: Mapped[Optional[str]] = mapped_column(Text)
    conclusion: Mapped[Optional[str]] = mapped_column(Text)
    publication_year: Mapped[Optional[int]] = mapped_column(Integer)
    journal: Mapped[Optional[str]] = mapped_column(String(255))
    keywords: Mapped[List[str]] = mapped_column(JSON, default=list)
    doi: Mapped[Optional[str]] = mapped_column(String(255))
    source_library: Mapped[str] = mapped_column(String(100), nullable=False)
    pdf_path: Mapped[Optional[str]] = mapped_column(String(500))
    extracted_text: Mapped[Optional[str]] = mapped_column(Text)
    category_id: Mapped[Optional[int]] = mapped_column(Integer, db.ForeignKey('categories.id'))
    user_id: Mapped[Optional[int]] = mapped_column(Integer, db.ForeignKey('users.id'))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    category = db.relationship('Category', backref='papers')
    user = db.relationship('User', backref='papers')


class Category(db.Model):
    """Category model for organizing papers"""
    __tablename__ = 'categories'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    color: Mapped[Optional[str]] = mapped_column(String(7), default='#6c757d')  # Bootstrap secondary color
    is_system: Mapped[bool] = mapped_column(default=False)  # System vs user-created categories
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class SearchHistory(db.Model):
    """Search history model"""
    __tablename__ = 'search_history'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    query: Mapped[str] = mapped_column(String(500), nullable=False)
    libraries: Mapped[List[str]] = mapped_column(JSON, default=list)
    results_count: Mapped[int] = mapped_column(Integer, default=0)
    user_id: Mapped[Optional[int]] = mapped_column(Integer, db.ForeignKey('users.id'))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='search_history')


class PaperTag(db.Model):
    """Many-to-many relationship for paper tags"""
    __tablename__ = 'paper_tags'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    paper_id: Mapped[int] = mapped_column(Integer, db.ForeignKey('research_papers.id'), nullable=False)
    tag_id: Mapped[int] = mapped_column(Integer, db.ForeignKey('tags.id'), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Tag(db.Model):
    """Tag model for flexible paper organization"""
    __tablename__ = 'tags'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    color: Mapped[Optional[str]] = mapped_column(String(7), default='#6c757d')
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    papers = db.relationship('ResearchPaper', secondary='paper_tags', backref='tags')


class APIKey(db.Model):
    """API keys for external services"""
    __tablename__ = 'api_keys'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    service_name: Mapped[str] = mapped_column(String(100), nullable=False)  # google_scholar, ieee, etc.
    api_key: Mapped[str] = mapped_column(String(500), nullable=False)
    is_active: Mapped[bool] = mapped_column(default=True)
    user_id: Mapped[Optional[int]] = mapped_column(Integer, db.ForeignKey('users.id'))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    last_used: Mapped[Optional[datetime]] = mapped_column(DateTime)
    
    user = db.relationship('User', backref='api_keys')


def init_default_categories():
    """Initialize default categories"""
    default_categories = [
        {"name": "Computer Science", "description": "General computer science research", "color": "#007bff"},
        {"name": "Machine Learning", "description": "Machine learning algorithms and methods", "color": "#28a745"},
        {"name": "Artificial Intelligence", "description": "AI research and applications", "color": "#dc3545"},
        {"name": "Data Science", "description": "Data analysis and data science", "color": "#ffc107"},
        {"name": "Software Engineering", "description": "Software development and engineering", "color": "#6f42c1"},
        {"name": "Cybersecurity", "description": "Security and privacy research", "color": "#fd7e14"},
        {"name": "Natural Language Processing", "description": "NLP and text processing", "color": "#20c997"},
        {"name": "Computer Vision", "description": "Image and video processing", "color": "#e83e8c"},
        {"name": "Robotics", "description": "Robotics and automation", "color": "#6c757d"},
        {"name": "Database Systems", "description": "Database and storage systems", "color": "#17a2b8"},
        {"name": "Uncategorized", "description": "Papers without specific category", "color": "#6c757d"}
    ]
    
    for cat_data in default_categories:
        existing = Category.query.filter_by(name=cat_data["name"]).first()
        if not existing:
            category = Category(
                name=cat_data["name"],
                description=cat_data["description"],
                color=cat_data["color"],
                is_system=True
            )
            db.session.add(category)
    
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"Error initializing categories: {e}")


# Database helper functions
class PaperRepository:
    """Repository pattern for paper operations"""
    
    @staticmethod
    def create_paper(title: str, **kwargs) -> ResearchPaper:
        """Create a new research paper"""
        paper = ResearchPaper(title=title, **kwargs)
        db.session.add(paper)
        db.session.commit()
        return paper
    
    @staticmethod
    def get_paper(paper_id: int) -> Optional[ResearchPaper]:
        """Get paper by ID"""
        return ResearchPaper.query.get(paper_id)
    
    @staticmethod
    def get_all_papers(user_id: Optional[int] = None) -> List[ResearchPaper]:
        """Get all papers, optionally filtered by user"""
        query = ResearchPaper.query
        if user_id:
            query = query.filter_by(user_id=user_id)
        return query.order_by(ResearchPaper.created_at.desc()).all()
    
    @staticmethod
    def search_papers(query: str, user_id: Optional[int] = None) -> List[ResearchPaper]:
        """Search papers by title, abstract, or keywords"""
        search_query = ResearchPaper.query
        if user_id:
            search_query = search_query.filter_by(user_id=user_id)
        
        search_query = search_query.filter(
            db.or_(
                ResearchPaper.title.ilike(f'%{query}%'),
                ResearchPaper.abstract.ilike(f'%{query}%'),
                ResearchPaper.extracted_text.ilike(f'%{query}%')
            )
        )
        return search_query.order_by(ResearchPaper.created_at.desc()).all()
    
    @staticmethod
    def delete_paper(paper_id: int) -> bool:
        """Delete a paper"""
        paper = ResearchPaper.query.get(paper_id)
        if paper:
            db.session.delete(paper)
            db.session.commit()
            return True
        return False
    
    @staticmethod
    def find_duplicates(user_id: Optional[int] = None) -> List[List[ResearchPaper]]:
        """Find potential duplicate papers"""
        query = ResearchPaper.query
        if user_id:
            query = query.filter_by(user_id=user_id)
        
        papers = query.all()
        duplicates = []
        
        for i, paper1 in enumerate(papers):
            for paper2 in papers[i+1:]:
                if PaperRepository._titles_similar(paper1.title, paper2.title):
                    duplicates.append([paper1, paper2])
        
        return duplicates
    
    @staticmethod
    def _titles_similar(title1: str, title2: str, threshold: float = 0.8) -> bool:
        """Check if two titles are similar"""
        if not title1 or not title2:
            return False
        
        # Normalize titles
        t1 = ''.join(c.lower() for c in title1 if c.isalnum() or c.isspace())
        t2 = ''.join(c.lower() for c in title2 if c.isalnum() or c.isspace())
        
        if t1 == t2:
            return True
        
        # Word-based similarity
        words1 = set(t1.split())
        words2 = set(t2.split())
        
        if len(words1) > 0 and len(words2) > 0:
            intersection = len(words1.intersection(words2))
            union = len(words1.union(words2))
            similarity = intersection / union
            return similarity > threshold
        
        return False


class CategoryRepository:
    """Repository for category operations"""
    
    @staticmethod
    def get_all_categories() -> List[Category]:
        """Get all categories"""
        return Category.query.order_by(Category.name).all()
    
    @staticmethod
    def get_category_by_name(name: str) -> Optional[Category]:
        """Get category by name"""
        return Category.query.filter_by(name=name).first()
    
    @staticmethod
    def create_category(name: str, description: str = None, color: str = None) -> Category:
        """Create a new category"""
        category = Category(
            name=name,
            description=description,
            color=color or '#6c757d',
            is_system=False
        )
        db.session.add(category)
        db.session.commit()
        return category

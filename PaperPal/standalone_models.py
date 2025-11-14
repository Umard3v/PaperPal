from datetime import datetime
from typing import List, Optional
from sqlalchemy import String, Integer, Text, DateTime, JSON, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, DeclarativeBase, relationship
from flask_login import UserMixin


class Base(DeclarativeBase):
    pass


class User(UserMixin, Base):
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


class ResearchPaper(Base):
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
    category_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey('categories.id'))
    user_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey('users.id'))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    category = relationship('Category', back_populates='papers')
    user = relationship('User', back_populates='papers')


class Category(Base):
    """Category model for organizing papers"""
    __tablename__ = 'categories'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    color: Mapped[Optional[str]] = mapped_column(String(7), default='#6c757d')  # Bootstrap secondary color
    is_system: Mapped[bool] = mapped_column(default=False)  # System vs user-created categories
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    papers = relationship('ResearchPaper', back_populates='category')


class SearchHistory(Base):
    """Search history model"""
    __tablename__ = 'search_history'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    query: Mapped[str] = mapped_column(String(500), nullable=False)
    libraries: Mapped[List[str]] = mapped_column(JSON, default=list)
    results_count: Mapped[int] = mapped_column(Integer, default=0)
    user_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey('users.id'))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    user = relationship('User', back_populates='search_history')


# Add back_populates to User
User.papers = relationship('ResearchPaper', back_populates='user')
User.search_history = relationship('SearchHistory', back_populates='user')


def init_default_categories(db_session):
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
        existing = db_session.query(Category).filter_by(name=cat_data["name"]).first()
        if not existing:
            category = Category(
                name=cat_data["name"],
                description=cat_data["description"],
                color=cat_data["color"],
                is_system=True
            )
            db_session.add(category)
    
    try:
        db_session.commit()
    except Exception as e:
        db_session.rollback()
        print(f"Error initializing categories: {e}")


# Database helper functions
class PaperRepository:
    """Repository pattern for paper operations"""
    
    @staticmethod
    def create_paper(db_session, title: str, **kwargs) -> ResearchPaper:
        """Create a new research paper"""
        paper = ResearchPaper(title=title, **kwargs)
        db_session.add(paper)
        db_session.commit()
        return paper
    
    @staticmethod
    def get_paper(db_session, paper_id: int) -> Optional[ResearchPaper]:
        """Get paper by ID"""
        return db_session.query(ResearchPaper).get(paper_id)
    
    @staticmethod
    def get_all_papers(db_session, user_id: Optional[int] = None) -> List[ResearchPaper]:
        """Get all papers, optionally filtered by user"""
        query = db_session.query(ResearchPaper)
        if user_id:
            query = query.filter_by(user_id=user_id)
        return query.order_by(ResearchPaper.created_at.desc()).all()
    
    @staticmethod
    def search_papers(db_session, query: str, user_id: Optional[int] = None) -> List[ResearchPaper]:
        """Search papers by title, abstract, or keywords"""
        search_query = db_session.query(ResearchPaper)
        if user_id:
            search_query = search_query.filter_by(user_id=user_id)
        
        search_query = search_query.filter(
            db_session.or_(
                ResearchPaper.title.ilike(f'%{query}%'),
                ResearchPaper.abstract.ilike(f'%{query}%'),
                ResearchPaper.extracted_text.ilike(f'%{query}%')
            )
        )
        return search_query.order_by(ResearchPaper.created_at.desc()).all()


class CategoryRepository:
    """Repository pattern for category operations"""
    
    @staticmethod
    def get_all_categories(db_session) -> List[Category]:
        """Get all categories"""
        return db_session.query(Category).order_by(Category.name).all()
    
    @staticmethod
    def get_category_by_name(db_session, name: str) -> Optional[Category]:
        """Get category by name"""
        return db_session.query(Category).filter_by(name=name).first()
    
    @staticmethod
    def create_category(db_session, name: str, **kwargs) -> Category:
        """Create a new category"""
        category = Category(name=name, **kwargs)
        db_session.add(category)
        db_session.commit()
        return category
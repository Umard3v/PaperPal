"""
Main application routes using PostgreSQL database and enhanced services
"""

import os
import json
from flask import render_template, request, redirect, url_for, flash, jsonify, send_file
from flask_login import current_user, login_required
from werkzeug.utils import secure_filename
from app import app, db
from models import (ResearchPaper, Category, PaperRepository, CategoryRepository, 
                    init_default_categories)
from services.digital_libraries import DigitalLibraryManager
from services.nlp_service import AdvancedNLPService
from services.pdf_service import PDFExtractionService
from services.export_service import ExportService
from auth import SessionManager, login_required_with_message

# Initialize services
library_manager = DigitalLibraryManager()
nlp_service = AdvancedNLPService()
pdf_service = PDFExtractionService()
export_service = ExportService()

# Initialize default categories on first run
with app.app_context():
    init_default_categories()

@app.route('/')
def index():
    """Home page with stats and user-specific content"""
    if current_user.is_authenticated:
        all_papers = PaperRepository.get_all_papers(user_id=current_user.id)
        user_categories = db.session.query(Category).join(
            ResearchPaper, Category.id == ResearchPaper.category_id
        ).filter(ResearchPaper.user_id == current_user.id).distinct().all()
    else:
        all_papers = PaperRepository.get_all_papers()
        user_categories = CategoryRepository.get_all_categories()
    
    stats = {
        'total_papers': len(all_papers),
        'categories': len(user_categories),
        'recent_papers': all_papers[:5] if all_papers else []
    }
    
    return render_template('index.html', stats=stats)

@app.route('/search', methods=['GET', 'POST'])
def search_papers():
    """Search for research papers using real APIs"""
    available_libraries = library_manager.get_available_libraries()
    
    if request.method == 'POST':
        query = request.form.get('query', '').strip()
        selected_libraries = request.form.getlist('libraries')
        
        if not query:
            flash('Please enter search keywords', 'error')
            return render_template('search.html', libraries=available_libraries)
        
        if not selected_libraries:
            flash('Please select at least one digital library', 'error')
            return render_template('search.html', libraries=available_libraries)
        
        try:
            # Search papers using real APIs
            results = library_manager.search_multiple_libraries(query, selected_libraries)
            
            if not results:
                flash('No papers found for your search query. Try different keywords.', 'warning')
                return render_template('search.html', 
                                     libraries=available_libraries,
                                     query=query)
            
            # Store search in session and database if user is logged in
            SessionManager.add_recent_search(query, selected_libraries)
            
            if current_user.is_authenticated:
                from models import SearchHistory
                search_history = SearchHistory(
                    query=query,
                    libraries=selected_libraries,
                    results_count=len(results),
                    user_id=current_user.id
                )
                db.session.add(search_history)
                db.session.commit()
            
            app.logger.info(f"Found {len(results)} papers for query: {query}")
            
            return render_template('search.html',
                                 libraries=available_libraries,
                                 results=results,
                                 query=query,
                                 selected_libraries=selected_libraries)
        
        except Exception as e:
            app.logger.error(f"Search error: {str(e)}")
            flash('An error occurred during search. Please try again.', 'error')
            return render_template('search.html', libraries=available_libraries)
    
    return render_template('search.html', libraries=available_libraries)

@app.route('/add_to_library', methods=['POST'])
@login_required_with_message
def add_to_library():
    """Add selected papers to user's library"""
    selected_papers = request.form.getlist('selected_papers')
    
    if not selected_papers:
        flash('No papers selected', 'error')
        return redirect(url_for('search_papers'))
    
    added_count = 0
    for paper_json in selected_papers:
        try:
            paper_data = json.loads(paper_json)
            
            # Use NLP service for enhanced categorization
            title = paper_data.get('title', '')
            abstract = paper_data.get('abstract', '')
            keywords = paper_data.get('keywords', [])
            
            category_name, confidence = nlp_service.categorize_paper_advanced(
                title, abstract, keywords
            )
            
            # Get category
            category = CategoryRepository.get_category_by_name(category_name)
            category_id = category.id if category else None
            
            # Create paper
            paper = PaperRepository.create_paper(
                title=title,
                authors=paper_data.get('authors', []),
                abstract=abstract,
                publication_year=paper_data.get('publication_year'),
                journal=paper_data.get('journal', ''),
                keywords=keywords,
                doi=paper_data.get('doi', ''),
                source_library=paper_data.get('source_library', ''),
                category_id=category_id,
                user_id=current_user.id
            )
            
            added_count += 1
            
        except Exception as e:
            app.logger.error(f"Error adding paper to library: {e}")
            continue
    
    if added_count > 0:
        flash(f'Successfully added {added_count} paper(s) to your library!', 'success')
    else:
        flash('No papers could be added. Please try again.', 'error')
    
    return redirect(url_for('library'))

@app.route('/upload', methods=['GET', 'POST'])
def upload_pdf():
    """Upload and process PDF files"""
    if request.method == 'POST':
        if 'pdf_file' not in request.files:
            flash('No file selected', 'error')
            return render_template('upload.html')
        
        file = request.files['pdf_file']
        if file.filename == '':
            flash('No file selected', 'error')
            return render_template('upload.html')
        
        if file and file.filename.lower().endswith('.pdf'):
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            
            try:
                # Extract text and metadata using enhanced NLP
                extracted_data = pdf_service.extract_from_pdf(file_path)
                
                if not extracted_data.get('title'):
                    flash('Could not extract paper information from PDF. Please check the file.', 'error')
                    return render_template('upload.html')
                
                # Enhanced extraction using NLP service
                title = nlp_service.extract_title_advanced(extracted_data.get('text', ''))
                abstract = nlp_service.extract_abstract_advanced(extracted_data.get('text', ''))
                keywords = nlp_service.extract_keywords_advanced(
                    extracted_data.get('text', ''), title, abstract
                )
                # Skip automatic author extraction to prevent false positives
                # authors = nlp_service.extract_authors_advanced(extracted_data.get('text', ''))
                authors = []  # Users can manually add authors
                
                # Categorize paper
                category_name, confidence = nlp_service.categorize_paper_advanced(
                    title, abstract, keywords
                )
                
                # Prepare data for template
                paper_data = {
                    'title': title,
                    'authors': authors,
                    'abstract': abstract,
                    'keywords': keywords,
                    'category': category_name,
                    'confidence': confidence,
                    'file_path': file_path,
                    'extracted_text': extracted_data.get('text', '')[:1000] + '...' if len(extracted_data.get('text', '')) > 1000 else extracted_data.get('text', '')
                }
                
                return render_template('upload.html', 
                                     paper_data=paper_data,
                                     categories=CategoryRepository.get_all_categories())
            
            except Exception as e:
                app.logger.error(f"PDF processing error: {e}")
                flash('Error processing PDF file. Please try a different file.', 'error')
                # Clean up file
                if os.path.exists(file_path):
                    os.remove(file_path)
                
        else:
            flash('Please upload a PDF file', 'error')
    
    return render_template('upload.html', categories=CategoryRepository.get_all_categories())

@app.route('/save_uploaded_paper', methods=['POST'])
@login_required_with_message
def save_uploaded_paper():
    """Save uploaded and processed paper to library"""
    try:
        title = request.form.get('title', '').strip()
        authors_str = request.form.get('authors', '')
        abstract = request.form.get('abstract', '').strip()
        keywords_str = request.form.get('keywords', '')
        category_name = request.form.get('category', '')
        file_path = request.form.get('file_path', '')
        extracted_text = request.form.get('extracted_text', '')
        
        if not title:
            flash('Title is required', 'error')
            return redirect(url_for('upload_pdf'))
        
        # Parse authors and keywords
        authors = [a.strip() for a in authors_str.split(',') if a.strip()]
        keywords = [k.strip() for k in keywords_str.split(',') if k.strip()]
        
        # Get category
        category = CategoryRepository.get_category_by_name(category_name)
        category_id = category.id if category else None
        
        # Create paper record
        paper = PaperRepository.create_paper(
            title=title,
            authors=authors,
            abstract=abstract,
            keywords=keywords,
            category_id=category_id,
            pdf_path=file_path,
            extracted_text=extracted_text,
            source_library='Upload',
            user_id=current_user.id if current_user.is_authenticated else None
        )
        
        flash('Paper successfully added to your library!', 'success')
        return redirect(url_for('library'))
        
    except Exception as e:
        app.logger.error(f"Error saving uploaded paper: {e}")
        flash('Error saving paper. Please try again.', 'error')
        return redirect(url_for('upload_pdf'))

@app.route('/library')
def library():
    """View user's research paper library"""
    # Get filter parameters
    category_filter = request.args.get('category', '')
    search_query = request.args.get('search', '')
    sort_by = request.args.get('sort', 'created_at')
    
    if current_user.is_authenticated:
        # Get user's papers
        if search_query:
            papers = PaperRepository.search_papers(search_query, user_id=current_user.id)
        else:
            papers = PaperRepository.get_all_papers(user_id=current_user.id)
        
        # Filter by category if specified
        if category_filter:
            papers = [p for p in papers if p.category and p.category.name == category_filter]
        
        # Sort papers
        if sort_by == 'title':
            papers.sort(key=lambda x: x.title.lower())
        elif sort_by == 'year':
            papers.sort(key=lambda x: x.publication_year or 0, reverse=True)
        elif sort_by == 'category':
            papers.sort(key=lambda x: x.category.name if x.category else 'ZZZ')
        else:  # created_at
            papers.sort(key=lambda x: x.created_at, reverse=True)
    else:
        papers = []
        flash('Please log in to view your personal library.', 'info')
    
    categories = CategoryRepository.get_all_categories()
    
    return render_template('library.html', 
                         papers=papers, 
                         categories=categories,
                         current_category=category_filter,
                         current_search=search_query,
                         current_sort=sort_by)

@app.route('/paper/<int:paper_id>')
def view_paper(paper_id):
    """View detailed paper information"""
    paper = PaperRepository.get_paper(paper_id)
    
    if not paper:
        flash('Paper not found', 'error')
        return redirect(url_for('library'))
    
    # Check if user has access to this paper
    if paper.user_id and (not current_user.is_authenticated or paper.user_id != current_user.id):
        flash('Access denied', 'error')
        return redirect(url_for('library'))
    
    # Get paper suggestions if user is authenticated
    suggestions = []
    if current_user.is_authenticated:
        try:
            all_user_papers = PaperRepository.get_all_papers(user_id=current_user.id)
            if len(all_user_papers) > 1:  # Only if user has more papers
                from services.nlp_service import AdvancedNLPService
                nlp_service = AdvancedNLPService()
                
                paper_text = f"{paper.title} {paper.abstract or ''} {' '.join(paper.keywords or [])}"
                papers_dict = []
                
                for p in all_user_papers:
                    if p.id != paper.id:
                        papers_dict.append({
                            'id': p.id,
                            'title': p.title,
                            'abstract': p.abstract or '',
                            'keywords': p.keywords or []
                        })
                
                suggested = nlp_service.suggest_related_papers(paper_text, papers_dict)
                suggestions = [PaperRepository.get_paper(s['id']) for s in suggested[:3]]
                suggestions = [s for s in suggestions if s]  # Remove None values
        except Exception as e:
            app.logger.error(f"Error generating suggestions: {e}")
    
    return render_template('paper_detail.html', paper=paper, suggestions=suggestions)

@app.route('/delete_paper/<int:paper_id>', methods=['POST'])
@login_required_with_message
def delete_paper(paper_id):
    """Delete a paper from user's library"""
    paper = PaperRepository.get_paper(paper_id)
    
    if not paper:
        flash('Paper not found', 'error')
        return redirect(url_for('library'))
    
    # Check ownership
    if paper.user_id != current_user.id:
        flash('Access denied', 'error')
        return redirect(url_for('library'))
    
    # Delete associated PDF file if exists
    if paper.pdf_path and os.path.exists(paper.pdf_path):
        try:
            os.remove(paper.pdf_path)
        except Exception as e:
            app.logger.warning(f"Could not delete PDF file: {e}")
    
    # Delete paper from database
    success = PaperRepository.delete_paper(paper_id)
    
    if success:
        flash('Paper deleted successfully', 'success')
    else:
        flash('Error deleting paper', 'error')
    
    return redirect(url_for('library'))

@app.route('/export')
@login_required_with_message
def export_library():
    """Export user's library in various formats"""
    format_type = request.args.get('format', 'csv')
    
    if current_user.is_authenticated:
        papers = PaperRepository.get_all_papers(user_id=current_user.id)
    else:
        papers = []
    
    if not papers:
        flash('No papers to export', 'warning')
        return redirect(url_for('library'))
    
    try:
        # Convert to dict format for export service
        papers_data = []
        for paper in papers:
            papers_data.append({
                'title': paper.title,
                'authors': ', '.join(paper.authors) if paper.authors else '',
                'abstract': paper.abstract or '',
                'publication_year': paper.publication_year,
                'journal': paper.journal or '',
                'keywords': ', '.join(paper.keywords) if paper.keywords else '',
                'doi': paper.doi or '',
                'source_library': paper.source_library or '',
                'category': paper.category.name if paper.category else '',
                'created_at': paper.created_at.strftime('%Y-%m-%d %H:%M:%S')
            })
        
        if format_type == 'excel':
            file_path = export_service.export_to_excel(papers_data)
            return send_file(file_path, as_attachment=True, 
                           download_name=f'research_papers_{current_user.username}.xlsx')
        else:  # CSV
            file_path = export_service.export_to_csv(papers_data)
            return send_file(file_path, as_attachment=True, 
                           download_name=f'research_papers_{current_user.username}.csv')
    
    except Exception as e:
        app.logger.error(f"Export error: {e}")
        flash('Error exporting data. Please try again.', 'error')
        return redirect(url_for('library'))

@app.route('/categories')
@login_required_with_message
def manage_categories():
    """Manage paper categories"""
    categories = CategoryRepository.get_all_categories()
    return render_template('categories.html', categories=categories)

@app.route('/add_category', methods=['POST'])
@login_required_with_message
def add_category():
    """Add a new category"""
    name = request.form.get('name', '').strip()
    description = request.form.get('description', '').strip()
    color = request.form.get('color', '#6c757d')
    
    if not name:
        flash('Category name is required', 'error')
        return redirect(url_for('manage_categories'))
    
    try:
        CategoryRepository.create_category(name, description, color)
        flash(f'Category "{name}" created successfully', 'success')
    except Exception as e:
        app.logger.error(f"Error creating category: {e}")
        flash('Error creating category. Name might already exist.', 'error')
    
    return redirect(url_for('manage_categories'))

@app.route('/api/library_status')
def api_library_status():
    """API endpoint to check digital library API status"""
    status = library_manager.check_api_status()
    return jsonify(status)

@app.route('/remove_duplicate/<int:paper_id>')
@login_required_with_message
def remove_duplicate(paper_id):
    """Remove a duplicate paper"""
    success = PaperRepository.delete_paper(paper_id)
    
    if success:
        flash('Duplicate paper removed', 'success')
    else:
        flash('Error removing paper', 'error')
    
    return redirect(url_for('library'))

# Error handlers
@app.errorhandler(404)
def page_not_found(e):
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('errors/500.html'), 500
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

# Note: Default categories are initialized during database setup in app.py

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
    for i, paper_json in enumerate(selected_papers):
        try:
            # Debug log the raw JSON data
            app.logger.debug(f"Processing paper {i+1}: {paper_json[:200]}...")
            
            # Parse JSON with better error handling
            try:
                paper_data = json.loads(paper_json)
            except json.JSONDecodeError as json_error:
                app.logger.error(f"JSON decode error for paper {i+1}: {json_error}")
                app.logger.error(f"Raw data: {paper_json[:500]}")
                continue
            
            # Validate required fields
            if not paper_data or not isinstance(paper_data, dict):
                app.logger.error(f"Invalid paper data structure: {type(paper_data)}")
                continue
                
            title = paper_data.get('title', '').strip()
            if not title:
                app.logger.error(f"Paper {i+1} missing title, skipping")
                continue
                
            # Limit title length to fit database
            title = title[:1000] if len(title) > 1000 else title
            
            # Extract and clean other fields
            abstract = paper_data.get('abstract', '').strip()[:10000]  # Limit abstract length
            keywords = paper_data.get('keywords', [])
            if not isinstance(keywords, list):
                keywords = []
            keywords = keywords[:20]  # Limit number of keywords
            
            authors = paper_data.get('authors', [])
            if not isinstance(authors, list):
                authors = []
            authors = authors[:10]  # Limit number of authors
            
            # Handle publication year
            pub_year = paper_data.get('publication_year') or paper_data.get('year')
            if pub_year and isinstance(pub_year, str):
                try:
                    pub_year = int(pub_year)
                except ValueError:
                    pub_year = None
            
            # Use NLP service for enhanced categorization with error handling
            try:
                if hasattr(nlp_service, 'categorize_paper_advanced'):
                    category_name, confidence = nlp_service.categorize_paper_advanced(
                        title, abstract, keywords
                    )
                else:
                    category_name, confidence = 'General', 0.5
            except Exception as nlp_error:
                app.logger.warning(f"NLP categorization failed: {nlp_error}")
                category_name, confidence = 'General', 0.5
            
            # Get category
            category = CategoryRepository.get_category_by_name(category_name)
            category_id = category.id if category else None
            
            # Create paper with validation
            paper = PaperRepository.create_paper(
                title=title,
                authors=authors,
                abstract=abstract,
                publication_year=pub_year,
                journal=paper_data.get('journal', '')[:255] if paper_data.get('journal') else '',  # Limit journal field
                keywords=keywords,
                doi=paper_data.get('doi', '')[:255] if paper_data.get('doi') else '',  # Limit DOI field
                source_library=paper_data.get('source_library', paper_data.get('source', 'Search'))[:100],  # Limit source field
                category_id=category_id,
                user_id=current_user.id
            )
            
            added_count += 1
            app.logger.info(f"Successfully added paper: {title[:50]}...")
            
        except Exception as e:
            app.logger.error(f"Error adding paper {i+1} to library: {e}")
            app.logger.error(f"Paper data: {paper_json[:200] if paper_json else 'None'}...")
            continue
    
    if added_count > 0:
        flash(f'Successfully added {added_count} paper(s) to your library!', 'success')
    else:
        if selected_papers:
            flash('Could not add papers due to data format issues. Please try searching again.', 'error')
        else:
            flash('No papers were selected.', 'error')
    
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
                # Extract text and metadata using PDF service
                extracted_data = pdf_service.extract_paper_data(file_path)
                
                if not extracted_data or not extracted_data.get('title'):
                    flash('Could not extract paper information from PDF. Please check the file.', 'error')
                    return render_template('upload.html')
                
                # Use extracted data from PDF service
                title = extracted_data.get('title', '')
                abstract = extracted_data.get('abstract', '')
                methodology = extracted_data.get('methodology', '')
                conclusion = extracted_data.get('conclusion', '')
                keywords = extracted_data.get('keywords', [])
                authors = extracted_data.get('authors', [])
                full_text = extracted_data.get('full_text', '')
                
                # If NLP service is available, try to enhance the extraction
                try:
                    if hasattr(nlp_service, 'categorize_paper_advanced') and full_text:
                        # Enhance extraction using NLP service if available
                        if not title:
                            title = nlp_service.extract_title_advanced(full_text)
                        if not abstract:
                            abstract = nlp_service.extract_abstract_advanced(full_text)
                        if not keywords:
                            keywords = nlp_service.extract_keywords_advanced(full_text, title, abstract)
                        # Skip automatic author extraction to prevent false positives
                        # Users can manually add authors if needed
                        # if not authors:
                        #     authors = nlp_service.extract_authors_advanced(full_text)
                        
                        # Categorize paper
                        category_name, confidence = nlp_service.categorize_paper_advanced(
                            title, abstract, keywords
                        )
                    else:
                        # Fallback categorization
                        category_name = 'General'
                        confidence = 0.5
                except Exception as nlp_error:
                    app.logger.warning(f"NLP enhancement failed: {nlp_error}")
                    category_name = 'General'
                    confidence = 0.5
                
                # Prepare data for template
                paper_data = {
                    'title': title or 'Untitled Paper',
                    'authors': authors,
                    'abstract': abstract or 'No abstract available',
                    'methodology': methodology or 'No methodology section found',
                    'conclusion': conclusion or 'No conclusion section found',
                    'keywords': keywords,
                    'category': category_name,
                    'confidence': confidence,
                    'file_path': file_path,
                    'extracted_text': full_text[:1000] + ('...' if len(full_text) > 1000 else '') if full_text else 'No text extracted'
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
        methodology = request.form.get('methodology', '').strip()
        conclusion = request.form.get('conclusion', '').strip()
        keywords_str = request.form.get('keywords', '')
        category_name = request.form.get('category', '')
        file_path = request.form.get('file_path', '')
        extracted_text = request.form.get('extracted_text', '')
        
        if not title:
            flash('Title is required', 'error')
            return redirect(url_for('upload_pdf'))
        
        # Validate and limit field lengths to match database schema
        title = title[:1000] if len(title) > 1000 else title  # String(1000) in DB
        abstract = abstract[:10000] if len(abstract) > 10000 else abstract  # Reasonable limit for Text field
        methodology = methodology[:10000] if len(methodology) > 10000 else methodology  # Reasonable limit for Text field
        conclusion = conclusion[:10000] if len(conclusion) > 10000 else conclusion  # Reasonable limit for Text field
        extracted_text = extracted_text[:50000] if len(extracted_text) > 50000 else extracted_text  # Limit for performance
        
        # Parse authors and keywords
        authors = [a.strip() for a in authors_str.split(',') if a.strip()]
        keywords = [k.strip() for k in keywords_str.split(',') if k.strip()]
        
        # Limit the number of authors and keywords to prevent JSON size issues
        authors = authors[:10]  # Max 10 authors
        keywords = keywords[:20]  # Max 20 keywords
        
        # Get category
        category = CategoryRepository.get_category_by_name(category_name)
        category_id = category.id if category else None
        
        # Create paper record with additional validation
        try:
            paper = PaperRepository.create_paper(
                title=title,
                authors=authors,
                abstract=abstract,
                methodology=methodology,
                conclusion=conclusion,
                keywords=keywords,
                category_id=category_id,
                pdf_path=file_path,
                extracted_text=extracted_text,
                source_library='Upload',
                user_id=current_user.id if current_user.is_authenticated else None
            )
            
            flash('Paper successfully added to your library!', 'success')
            return redirect(url_for('library'))
            
        except Exception as db_error:
            # Handle specific database errors
            error_msg = str(db_error)
            if 'Data too long' in error_msg:
                if 'title' in error_msg:
                    flash('Paper title is too long. Please shorten the title and try again.', 'error')
                else:
                    flash('Some of the paper data is too long for the database. Please shorten the content and try again.', 'error')
            elif 'Duplicate entry' in error_msg:
                flash('This paper already exists in your library.', 'error')
            else:
                flash('Error saving paper to database. Please try again.', 'error')
            
            app.logger.error(f"Database error saving paper: {db_error}")
            return redirect(url_for('upload_pdf'))
        
    except Exception as e:
        app.logger.error(f"Error saving uploaded paper: {e}")
        flash('Error processing paper upload. Please try again.', 'error')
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

@app.route('/api/save_to_library', methods=['POST'])
@login_required_with_message
def api_save_to_library():
    """API endpoint to save a single paper to user's library"""
    if not current_user.is_authenticated:
        return jsonify({'success': False, 'message': 'You must be logged in to save papers'}), 401
        
    try:
        paper_data = request.get_json()
        if not paper_data or not isinstance(paper_data, dict):
            return jsonify({'success': False, 'message': 'Invalid paper data provided'}), 400
            
        app.logger.debug(f"Processing paper data: {str(paper_data)[:200]}...")
        
        # Extract and validate title
        title = paper_data.get('title', '').strip()
        if not title:
            return jsonify({'success': False, 'message': 'Paper title is required'}), 400
            
        # Limit title length to fit database
        title = title[:1000] if len(title) > 1000 else title
        
        # Extract and clean other fields
        abstract = paper_data.get('abstract', '').strip()[:10000]  # Limit abstract length
        keywords = paper_data.get('keywords', [])
        if not isinstance(keywords, list):
            keywords = []
        keywords = keywords[:20]  # Limit number of keywords
        
        authors = paper_data.get('authors', [])
        if not isinstance(authors, list):
            authors = []
        authors = authors[:10]  # Limit number of authors
        
        # Handle publication year
        pub_year = paper_data.get('publication_year') or paper_data.get('year')
        if pub_year and isinstance(pub_year, str):
            try:
                pub_year = int(pub_year)
            except ValueError:
                pub_year = None
        
        # Use NLP service for enhanced categorization with error handling
        try:
            if hasattr(nlp_service, 'categorize_paper_advanced'):
                category_name, confidence = nlp_service.categorize_paper_advanced(
                    title, abstract, keywords
                )
            else:
                category_name, confidence = 'General', 0.5
        except Exception as nlp_error:
            app.logger.warning(f"NLP categorization failed: {nlp_error}")
            category_name, confidence = 'General', 0.5
        
        # Get category
        category = CategoryRepository.get_category_by_name(category_name)
        category_id = category.id if category else None
        
        # Check if paper with same title already exists for this user
        existing_paper = ResearchPaper.query.filter(
            ResearchPaper.title == title,
            ResearchPaper.user_id == current_user.id
        ).first()
        
        if existing_paper:
            return jsonify({
                'success': False, 
                'message': 'This paper is already in your library',
                'paper_id': existing_paper.id
            }), 200
        
        # Create paper with validation
        paper = PaperRepository.create_paper(
            title=title,
            authors=authors,
            abstract=abstract,
            publication_year=pub_year,
            journal=paper_data.get('journal', '')[:255] if paper_data.get('journal') else '',
            keywords=keywords,
            doi=paper_data.get('doi', '')[:255] if paper_data.get('doi') else '',
            source_library=paper_data.get('source_library', paper_data.get('source', 'Search'))[:100],
            category_id=category_id,
            user_id=current_user.id
        )
        
        app.logger.info(f"Successfully saved paper to library: {title[:50]}...")
        
        return jsonify({
            'success': True, 
            'message': 'Paper successfully saved to your library',
            'paper_id': paper.id
        })
        
    except Exception as e:
        app.logger.error(f"Error saving paper to library: {e}")
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500

@app.route('/api/check_library_status', methods=['POST'])
@login_required_with_message
def api_check_library_status():
    """API endpoint to check which papers are already in user's library"""
    if not current_user.is_authenticated:
        return jsonify({'error': 'Authentication required'}), 401
    
    try:
        papers_data = request.get_json()
        if not papers_data or not isinstance(papers_data, list):
            return jsonify({'error': 'Invalid paper data provided'}), 400
        
        # Get user's existing papers
        user_papers = ResearchPaper.query.filter_by(user_id=current_user.id).all()
        user_titles = {paper.title.lower().strip() for paper in user_papers}
        
        # Check each paper
        status_results = []
        for i, paper in enumerate(papers_data):
            title = paper.get('title', '').lower().strip()
            is_in_library = title in user_titles
            status_results.append({
                'index': i,
                'title': paper.get('title', ''),
                'in_library': is_in_library
            })
        
        return jsonify({'results': status_results})
        
    except Exception as e:
        app.logger.error(f"Error checking library status: {e}")
        return jsonify({'error': 'Failed to check library status'}), 500

@app.route('/api/detect_duplicates', methods=['POST'])
def api_detect_duplicates():
    """API endpoint to detect duplicates in provided paper data"""
    try:
        papers_data = request.get_json()
        if not papers_data or not isinstance(papers_data, list):
            return jsonify({'error': 'Invalid paper data provided'}), 400
        
        # Enhanced duplicate detection using multiple criteria
        duplicate_groups = detect_duplicates_advanced(papers_data)
        
        return jsonify({
            'duplicate_groups': duplicate_groups,
            'total_duplicates': sum(len(group) - 1 for group in duplicate_groups),
            'groups_count': len(duplicate_groups)
        })
        
    except Exception as e:
        app.logger.error(f"Error detecting duplicates: {e}")
        return jsonify({'error': 'Failed to detect duplicates'}), 500

def detect_duplicates_advanced(papers_data):
    """Advanced duplicate detection using multiple criteria"""
    import re
    from difflib import SequenceMatcher
    
    def normalize_title(title):
        """Normalize title for comparison"""
        if not title:
            return ''
        # Remove punctuation, convert to lowercase, normalize spaces
        normalized = re.sub(r'[^\w\s]', ' ', title.lower())
        normalized = re.sub(r'\s+', ' ', normalized).strip()
        return normalized
    
    def calculate_similarity(str1, str2):
        """Calculate Jaccard similarity between two strings"""
        if not str1 or not str2:
            return 0.0
        set1 = set(str1.split())
        set2 = set(str2.split())
        intersection = len(set1.intersection(set2))
        union = len(set1.union(set2))
        return intersection / union if union > 0 else 0.0
    
    def sequence_similarity(str1, str2):
        """Calculate sequence similarity using SequenceMatcher"""
        return SequenceMatcher(None, str1, str2).ratio()
    
    # Process papers and normalize data
    processed_papers = []
    for i, paper in enumerate(papers_data):
        processed_papers.append({
            'index': i,
            'original': paper,
            'title': paper.get('title', ''),
            'title_normalized': normalize_title(paper.get('title', '')),
            'authors': [author.strip().lower() for author in paper.get('authors', []) if author],
            'doi': paper.get('doi', '').strip(),
            'year': paper.get('year') or paper.get('publication_year'),
            'journal': paper.get('journal', '').strip().lower()
        })
    
    # Find duplicate groups
    duplicate_groups = []
    processed_indices = set()
    
    for i, paper1 in enumerate(processed_papers):
        if i in processed_indices:
            continue
        
        group = [paper1]
        processed_indices.add(i)
        
        for j, paper2 in enumerate(processed_papers[i+1:], i+1):
            if j in processed_indices:
                continue
            
            is_duplicate = False
            
            # Criteria 1: Exact DOI match (highest confidence)
            if paper1['doi'] and paper2['doi'] and paper1['doi'] == paper2['doi']:
                is_duplicate = True
                app.logger.info(f"DOI match: {paper1['doi']}")
            
            # Criteria 2: Exact normalized title match
            elif paper1['title_normalized'] and paper2['title_normalized'] and \
                 paper1['title_normalized'] == paper2['title_normalized']:
                is_duplicate = True
                app.logger.info(f"Exact title match: {paper1['title_normalized'][:50]}...")
            
            # Criteria 3: High title similarity with Jaccard + sequence similarity
            elif paper1['title_normalized'] and paper2['title_normalized']:
                jaccard_sim = calculate_similarity(paper1['title_normalized'], paper2['title_normalized'])
                sequence_sim = sequence_similarity(paper1['title_normalized'], paper2['title_normalized'])
                
                if jaccard_sim > 0.8 or sequence_sim > 0.9:
                    is_duplicate = True
                    app.logger.info(f"High similarity match: J={jaccard_sim:.2f}, S={sequence_sim:.2f}")
                
                # Criteria 4: Moderate title similarity + author overlap
                elif jaccard_sim > 0.6 and paper1['authors'] and paper2['authors']:
                    author_overlap = len(set(paper1['authors']).intersection(set(paper2['authors'])))
                    total_authors = len(set(paper1['authors']).union(set(paper2['authors'])))
                    author_similarity = author_overlap / total_authors if total_authors > 0 else 0
                    
                    if author_similarity > 0.5:
                        is_duplicate = True
                        app.logger.info(f"Title + author match: T={jaccard_sim:.2f}, A={author_similarity:.2f}")
                
                # Criteria 5: Same title + year + journal combination
                elif jaccard_sim > 0.7 and paper1['year'] and paper2['year'] and \
                     paper1['year'] == paper2['year'] and paper1['journal'] and paper2['journal'] and \
                     calculate_similarity(paper1['journal'], paper2['journal']) > 0.8:
                    is_duplicate = True
                    app.logger.info(f"Title + year + journal match")
            
            if is_duplicate:
                group.append(paper2)
                processed_indices.add(j)
        
        # Only add groups with actual duplicates
        if len(group) > 1:
            # Convert back to original format with indices
            duplicate_groups.append([
                {
                    'index': paper['index'],
                    'title': paper['title'],
                    'authors': paper['original'].get('authors', []),
                    'doi': paper['doi'],
                    'confidence': 'high' if any(p['doi'] == paper['doi'] and p['doi'] for p in group if p != paper) else 'medium'
                } for paper in group
            ])
    
    return duplicate_groups

@app.route('/find_duplicates')
@login_required_with_message
def find_duplicates():
    """Find duplicate papers in user's library"""
    try:
        if current_user.is_authenticated:
            user_papers = PaperRepository.get_all_papers(user_id=current_user.id)
            duplicate_groups = PaperRepository.find_duplicates(user_id=current_user.id)
            
            # Convert to format expected by frontend
            duplicates = []
            for group in duplicate_groups:
                # Keep first paper, mark others as duplicates
                for paper in group[1:]:
                    duplicates.append({
                        'id': paper.id,
                        'title': paper.title,
                        'authors': paper.authors
                    })
            
            return jsonify({
                'duplicates': duplicates,
                'total_papers': len(user_papers),
                'duplicate_count': len(duplicates)
            })
        else:
            return jsonify({'error': 'Authentication required'}), 401
    
    except Exception as e:
        app.logger.error(f"Error finding duplicates: {e}")
        return jsonify({'error': 'Failed to find duplicates'}), 500

@app.route('/export_selected', methods=['POST'])
@login_required_with_message
def export_selected():
    """Export selected papers from user's library"""
    try:
        selected_paper_ids = request.form.getlist('selected_papers')
        format_type = request.form.get('format', 'csv')
        
        if not selected_paper_ids:
            flash('No papers selected for export', 'error')
            return redirect(url_for('library'))
        
        # Get selected papers
        papers = []
        for paper_id in selected_paper_ids:
            paper = PaperRepository.get_paper(int(paper_id))
            if paper and paper.user_id == current_user.id:
                papers.append(paper)
        
        if not papers:
            flash('No valid papers found for export', 'error')
            return redirect(url_for('library'))
        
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
        
        # Export using export service
        if format_type == 'excel':
            file_path = export_service.export_to_excel(papers_data)
            return send_file(file_path, as_attachment=True, 
                           download_name=f'selected_papers_{current_user.username}.xlsx')
        else:  # CSV
            file_path = export_service.export_to_csv(papers_data)
            return send_file(file_path, as_attachment=True, 
                           download_name=f'selected_papers_{current_user.username}.csv')
        
    except Exception as e:
        app.logger.error(f"Error exporting selected papers: {e}")
        flash('Error exporting selected papers. Please try again.', 'error')
        return redirect(url_for('library'))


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

@app.route('/remove_papers', methods=['POST'])
@login_required_with_message
def remove_papers():
    """Remove multiple selected papers from user's library"""
    selected_papers = request.form.getlist('selected_papers')
    
    if not selected_papers:
        flash('No papers selected', 'error')
        return redirect(url_for('library'))
    
    removed_count = 0
    for paper_id in selected_papers:
        try:
            paper = PaperRepository.get_paper(int(paper_id))
            if paper and paper.user_id == current_user.id:
                # Delete associated PDF file if exists
                if paper.pdf_path and os.path.exists(paper.pdf_path):
                    try:
                        os.remove(paper.pdf_path)
                    except Exception as e:
                        app.logger.warning(f"Could not delete PDF file: {e}")
                
                # Delete paper from database
                if PaperRepository.delete_paper(int(paper_id)):
                    removed_count += 1
        except Exception as e:
            app.logger.error(f"Error removing paper {paper_id}: {e}")
            continue
    
    if removed_count > 0:
        flash(f'Successfully removed {removed_count} paper(s) from your library', 'success')
    else:
        flash('No papers could be removed', 'error')
    
    return redirect(url_for('library'))

# Error handlers
@app.errorhandler(404)
def page_not_found(e):
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('errors/500.html'), 500
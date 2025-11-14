"""
API routes specifically for React frontend integration
These routes return JSON responses instead of rendering templates
"""

import json
import os
from flask import Blueprint, request, jsonify, current_app
from flask_login import current_user, login_required
from models import PaperRepository, CategoryRepository, Category, ResearchPaper
from services.digital_libraries import DigitalLibraryManager
from services.pdf_service import PDFExtractionService

# Create blueprint for API routes
api_bp = Blueprint('api', __name__, url_prefix='/api')

# Initialize services
library_manager = DigitalLibraryManager()
pdf_service = PDFExtractionService()

@api_bp.route('/user', methods=['GET'])
@login_required
def get_current_user():
    """Get current user information"""
    try:
        user_data = {
            'id': current_user.id,
            'username': current_user.username,
            'email': current_user.email,
            'first_name': current_user.first_name,
            'last_name': current_user.last_name,
            'created_at': current_user.created_at.isoformat() if current_user.created_at else None
        }
        return jsonify({'success': True, 'user': user_data})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@api_bp.route('/dashboard-stats', methods=['GET'])
def get_dashboard_stats():
    """Get dashboard statistics"""
    try:
        if current_user.is_authenticated:
            all_papers = PaperRepository.get_all_papers(user_id=current_user.id)
            from models import Category, ResearchPaper
            
            # Get database from current app context to avoid circular import
            db = current_app.extensions['sqlalchemy']
            user_categories = db.session.query(Category).join(
                ResearchPaper, Category.id == ResearchPaper.category_id
            ).filter(ResearchPaper.user_id == current_user.id).distinct().all()
        else:
            all_papers = []
            user_categories = []
        
        # Transform recent papers for JSON response
        recent_papers_data = []
        for paper in all_papers[:5]:
            recent_papers_data.append({
                'id': paper.id,
                'title': paper.title,
                'authors': paper.authors or [],
                'journal': paper.journal,
                'category': paper.category.name if paper.category else 'Uncategorized',
                'source': paper.source_library,
                'date': paper.created_at.strftime('%Y-%m-%d') if paper.created_at else None
            })
        
        stats = {
            'total_papers': len(all_papers),
            'categories': len(user_categories),
            'recent_papers': recent_papers_data
        }
        
        return jsonify({'success': True, 'stats': stats})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@api_bp.route('/search', methods=['POST'])
def api_search_papers():
    """API endpoint for paper search"""
    try:
        data = request.get_json()
        query = data.get('query', '').strip()
        selected_libraries = data.get('libraries', [])
        
        # Debug logging
        current_app.logger.info(f"Search API called with query: '{query}', libraries: {selected_libraries}")
        
        if not query:
            return jsonify({'success': False, 'error': 'Please enter search keywords'}), 400
        
        if not selected_libraries:
            return jsonify({'success': False, 'error': 'Please select at least one digital library'}), 400
        
        # Search papers using real APIs
        current_app.logger.info(f"Starting search across {len(selected_libraries)} libraries")
        results = library_manager.search_multiple_libraries(query, selected_libraries)
        current_app.logger.info(f"Search completed. Found {len(results)} total results.")
        
        # Debug: Print first result if available
        if results:
            first_result = results[0]
            current_app.logger.info(f"First result sample: {first_result}")
        
        if not results:
            current_app.logger.warning(f"No results found for query '{query}' across libraries {selected_libraries}")
            return jsonify({'success': True, 'results': [], 'message': 'No papers found'})
        
        # Store search in session if user is logged in
        if current_user.is_authenticated:
            from models import SearchHistory
            
            # Get database from current app context to avoid circular import
            db = current_app.extensions['sqlalchemy']
            
            search_history = SearchHistory(
                query=query,
                libraries=selected_libraries,
                results_count=len(results),
                user_id=current_user.id
            )
            db.session.add(search_history)
            db.session.commit()
        
        return jsonify({'success': True, 'results': results})
        
    except Exception as e:
        current_app.logger.error(f"Search error: {str(e)}")
        return jsonify({'success': False, 'error': 'Search failed. Please try again.'}), 500

@api_bp.route('/library', methods=['GET'])
def api_get_library():
    """Get user's library with filtering"""
    try:
        if not current_user.is_authenticated:
            return jsonify({'success': False, 'error': 'Authentication required'}), 401
        
        # Get filter parameters
        category_filter = request.args.get('category', '')
        search_query = request.args.get('search', '')
        
        # Get user's papers
        if search_query:
            papers = PaperRepository.search_papers(search_query, user_id=current_user.id)
        else:
            papers = PaperRepository.get_all_papers(user_id=current_user.id)
        
        # Filter by category if specified
        if category_filter:
            papers = [p for p in papers if p.category and p.category.name == category_filter]
        
        # Transform papers for JSON response
        papers_data = []
        for paper in papers:
            papers_data.append({
                'id': paper.id,
                'title': paper.title,
                'authors': paper.authors or [],
                'abstract': paper.abstract,
                'publication_year': paper.publication_year,
                'journal': paper.journal,
                'keywords': paper.keywords or [],
                'doi': paper.doi,
                'source_library': paper.source_library,
                'category': {'name': paper.category.name} if paper.category else None,
                'created_at': paper.created_at.isoformat() if paper.created_at else None,
                'pdf_path': paper.pdf_path
            })
        
        # Get categories
        categories = CategoryRepository.get_all_categories()
        categories_data = [{'name': cat.name, 'id': cat.id} for cat in categories]
        
        return jsonify({
            'success': True,
            'papers': papers_data,
            'categories': categories_data
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@api_bp.route('/library-status', methods=['GET'])
def api_check_library_status():
    """Check the status of all digital library APIs"""
    try:
        # Get API status from library manager
        status_info = library_manager.check_api_status()
        
        # Add environment variable info
        env_info = {
            'SERPAPI_KEY': 'Set' if os.getenv('SERPAPI_KEY') else 'Not set',
            'GOOGLE_SCHOLAR_API_KEY': 'Set' if os.getenv('GOOGLE_SCHOLAR_API_KEY') else 'Not set',
            'IEEE_API_KEY': 'Set' if os.getenv('IEEE_API_KEY') else 'Not set',
            'PUBMED_API_KEY': 'Set' if os.getenv('PUBMED_API_KEY') else 'Not set'
        }
        
        return jsonify({
            'success': True,
            'library_status': status_info,
            'environment_variables': env_info,
            'available_libraries': library_manager.get_available_libraries()
        })
        
    except Exception as e:
        current_app.logger.error(f"Library status check error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@api_bp.route('/save_to_library', methods=['POST'])
@login_required
def api_save_paper_to_library():
    """Save a single paper to user's library"""
    try:
        paper_data = request.get_json()
        if not paper_data or not isinstance(paper_data, dict):
            return jsonify({'success': False, 'message': 'Invalid paper data'}), 400
            
        title = paper_data.get('title', '').strip()
        if not title:
            return jsonify({'success': False, 'message': 'Paper title is required'}), 400
            
        # Limit field lengths
        title = title[:1000] if len(title) > 1000 else title
        abstract = paper_data.get('abstract', '').strip()[:10000]
        keywords = paper_data.get('keywords', [])[:20]
        authors = paper_data.get('authors', [])[:10]
        
        # Handle publication year
        pub_year = paper_data.get('publication_year') or paper_data.get('year')
        if pub_year and isinstance(pub_year, str):
            try:
                pub_year = int(pub_year)
            except ValueError:
                pub_year = None
        
        # Use NLP service for intelligent categorization
        category_name = 'Computer Science'  # Default category
        category_id = None
        
        try:
            # Try to use NLP service for automatic categorization
            from services.nlp_service import AdvancedNLPService
            nlp_service = AdvancedNLPService()
            
            if hasattr(nlp_service, 'categorize_paper_advanced'):
                detected_category, confidence = nlp_service.categorize_paper_advanced(
                    title, abstract, keywords
                )
                
                # Use detected category if confidence is reasonable
                if confidence > 0.2:
                    category_name = detected_category
                    current_app.logger.info(f"Auto-categorized paper '{title[:50]}...' as '{category_name}' (confidence: {confidence:.2f})")
                else:
                    current_app.logger.info(f"Low confidence categorization for '{title[:50]}...', using default: {category_name}")
        except Exception as e:
            current_app.logger.warning(f"NLP categorization failed: {e}, using default category")
        
        # Get or create category
        category = CategoryRepository.get_category_by_name(category_name)
        if not category:
            # Fallback to a category that definitely exists
            category = CategoryRepository.get_category_by_name('Computer Science')
            if not category:
                # Last resort - get any category
                all_categories = CategoryRepository.get_all_categories()
                category = all_categories[0] if all_categories else None
        
        category_id = category.id if category else None
        
        # Create paper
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
        
        return jsonify({'success': True, 'message': 'Paper saved to library'})
        
    except Exception as e:
        current_app.logger.error(f"Error saving paper: {e}")
        return jsonify({'success': False, 'message': 'Failed to save paper'}), 500

@api_bp.route('/add_to_library', methods=['POST'])
@login_required
def api_add_papers_to_library():
    """Add multiple papers to user's library"""
    try:
        data = request.get_json()
        selected_papers = data.get('selected_papers', [])
        
        if not selected_papers:
            return jsonify({'success': False, 'message': 'No papers selected'}), 400
        
        added_count = 0
        for paper_json in selected_papers:
            try:
                if isinstance(paper_json, str):
                    paper_data = json.loads(paper_json)
                else:
                    paper_data = paper_json
                
                # Use the same logic as the single paper save
                title = paper_data.get('title', '').strip()
                if not title:
                    continue
                
                title = title[:1000] if len(title) > 1000 else title
                abstract = paper_data.get('abstract', '').strip()[:10000]
                keywords = paper_data.get('keywords', [])[:20] if isinstance(paper_data.get('keywords', []), list) else []
                authors = paper_data.get('authors', [])[:10] if isinstance(paper_data.get('authors', []), list) else []
                
                pub_year = paper_data.get('publication_year') or paper_data.get('year')
                if pub_year and isinstance(pub_year, str):
                    try:
                        pub_year = int(pub_year)
                    except ValueError:
                        pub_year = None
                
                # Use NLP service for intelligent categorization
                category_name = 'Computer Science'  # Default category
                category_id = None
                
                try:
                    # Try to use NLP service for automatic categorization
                    from services.nlp_service import AdvancedNLPService
                    nlp_service = AdvancedNLPService()
                    
                    if hasattr(nlp_service, 'categorize_paper_advanced'):
                        detected_category, confidence = nlp_service.categorize_paper_advanced(
                            title, abstract, keywords
                        )
                        
                        # Use detected category if confidence is reasonable
                        if confidence > 0.2:
                            category_name = detected_category
                            current_app.logger.info(f"Auto-categorized paper '{title[:50]}...' as '{category_name}' (confidence: {confidence:.2f})")
                        else:
                            current_app.logger.info(f"Low confidence categorization for '{title[:50]}...', using default: {category_name}")
                except Exception as e:
                    current_app.logger.warning(f"NLP categorization failed: {e}, using default category")
                
                # Get or create category
                category = CategoryRepository.get_category_by_name(category_name)
                if not category:
                    # Fallback to a category that definitely exists
                    category = CategoryRepository.get_category_by_name('Computer Science')
                    if not category:
                        # Last resort - get any category
                        all_categories = CategoryRepository.get_all_categories()
                        category = all_categories[0] if all_categories else None
                
                category_id = category.id if category else None
                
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
                
                added_count += 1
                
            except Exception as e:
                current_app.logger.error(f"Error adding paper to library: {e}")
                continue
        
        if added_count > 0:
            return jsonify({'success': True, 'message': f'Successfully added {added_count} paper(s) to library'})
        else:
            return jsonify({'success': False, 'message': 'No papers could be added'}), 400
            
    except Exception as e:
        return jsonify({'success': False, 'message': 'Failed to add papers to library'}), 500


@api_bp.route('/upload', methods=['POST'])
def api_upload_pdf():
    """API endpoint for PDF upload that returns JSON"""
    try:
        if 'pdf_file' not in request.files:
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        file = request.files['pdf_file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        if not (file and file.filename.lower().endswith('.pdf')):
            return jsonify({'success': False, 'error': 'Please upload a PDF file'}), 400
        
        from werkzeug.utils import secure_filename
        import os
        filename = secure_filename(file.filename)
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        try:
            # Extract text and metadata using PDF service
            extracted_data = pdf_service.extract_paper_data(file_path)
            
            if not extracted_data or not extracted_data.get('title'):
                return jsonify({
                    'success': False, 
                    'error': 'Could not extract paper information from PDF. Please check the file.'
                }), 400
            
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
                from services.nlp_service import AdvancedNLPService
                nlp_service = AdvancedNLPService()
                if hasattr(nlp_service, 'categorize_paper_advanced') and full_text:
                    # Enhance extraction using NLP service if available
                    if not title:
                        title = nlp_service.extract_title_advanced(full_text)
                    if not abstract:
                        abstract = nlp_service.extract_abstract_advanced(full_text)
                    if not keywords:
                        keywords = nlp_service.extract_keywords_advanced(full_text, title, abstract)
                    
                    # Categorize paper
                    category_name, confidence = nlp_service.categorize_paper_advanced(
                        title, abstract, keywords
                    )
                else:
                    # Fallback categorization
                    category_name = 'Computer Science'
                    confidence = 0.5
            except Exception as nlp_error:
                current_app.logger.warning(f"NLP enhancement failed: {nlp_error}")
                category_name = 'Computer Science'
                confidence = 0.5
            
            # Prepare data for JSON response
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
            
            # Debug logging
            current_app.logger.info(f"API Upload - Extracted data: Title={len(title) if title else 0} chars, Abstract={len(abstract) if abstract else 0} chars, Methodology={len(methodology) if methodology else 0} chars, Conclusion={len(conclusion) if conclusion else 0} chars")
            current_app.logger.info(f"API Upload - Methodology preview: {methodology[:100] if methodology else 'None'}...")
            current_app.logger.info(f"API Upload - Conclusion preview: {conclusion[:100] if conclusion else 'None'}...")
            
            return jsonify({
                'success': True,
                'paper_data': paper_data
            })
            
        except Exception as e:
            current_app.logger.error(f"PDF processing error: {e}")
            # Clean up file
            if os.path.exists(file_path):
                os.remove(file_path)
            return jsonify({
                'success': False, 
                'error': 'Error processing PDF file. Please try a different file.'
            }), 500
        
    except Exception as e:
        current_app.logger.error(f"Upload error: {e}")
        return jsonify({'success': False, 'error': 'Upload failed. Please try again.'}), 500

@api_bp.route('/save_uploaded_paper', methods=['POST'])
def api_save_uploaded_paper():
    """API endpoint to save uploaded and processed paper to library"""
    try:
        if not current_user.is_authenticated:
            return jsonify({'success': False, 'error': 'Authentication required'}), 401
        
        data = request.get_json()
        title = data.get('title', '').strip()
        authors_str = data.get('authors', '')
        abstract = data.get('abstract', '').strip()
        methodology = data.get('methodology', '').strip()
        conclusion = data.get('conclusion', '').strip()
        keywords_str = data.get('keywords', '')
        category_name = data.get('category', '')
        file_path = data.get('file_path', '')
        extracted_text = data.get('extracted_text', '')
        
        if not title:
            return jsonify({'success': False, 'error': 'Title is required'}), 400
        
        # Validate and limit field lengths to match database schema
        title = title[:1000] if len(title) > 1000 else title
        abstract = abstract[:10000] if len(abstract) > 10000 else abstract
        methodology = methodology[:10000] if len(methodology) > 10000 else methodology
        conclusion = conclusion[:10000] if len(conclusion) > 10000 else conclusion
        extracted_text = extracted_text[:50000] if len(extracted_text) > 50000 else extracted_text
        
        # Parse authors and keywords
        if isinstance(authors_str, str):
            authors = [a.strip() for a in authors_str.split(',') if a.strip()]
        else:
            authors = authors_str or []
        
        if isinstance(keywords_str, str):
            keywords = [k.strip() for k in keywords_str.split(',') if k.strip()]
        else:
            keywords = keywords_str or []
        
        # Limit the number of authors and keywords
        authors = authors[:10]  # Max 10 authors
        keywords = keywords[:20]  # Max 20 keywords
        
        # Get category
        category = CategoryRepository.get_category_by_name(category_name)
        category_id = category.id if category else None
        
        # Create paper record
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
            user_id=current_user.id
        )
        
        return jsonify({
            'success': True,
            'message': 'Paper successfully added to your library!',
            'paper_id': paper.id
        })
        
    except Exception as e:
        current_app.logger.error(f"Error saving uploaded paper: {e}")
        return jsonify({
            'success': False, 
            'error': 'Error processing paper upload. Please try again.'
        }), 500

@api_bp.route('/export', methods=['GET'])
@login_required
def api_export_library():
    """API endpoint to export user's library data"""
    try:
        # Get format parameter (default to CSV)
        format_type = request.args.get('format', 'csv').lower()
        
        # Get user's papers
        papers = PaperRepository.get_all_papers(user_id=current_user.id)
        
        if not papers:
            return jsonify({
                'success': False, 
                'error': 'No papers found in your library to export'
            }), 400
        
        # Initialize export service
        from services.export_service import ExportService
        export_service = ExportService()
        
        try:
            # Generate export file based on format
            if format_type == 'excel':
                file_path = export_service.export_to_excel(papers)
                filename = f"research_papers_export.xlsx"
                mimetype = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            else:  # Default to CSV
                file_path = export_service.export_to_csv(papers)
                filename = f"research_papers_export.csv"
                mimetype = 'text/csv'
            
            # Check if file was created successfully
            import os
            if not os.path.exists(file_path):
                return jsonify({
                    'success': False, 
                    'error': 'Failed to generate export file'
                }), 500
            
            # Read file content
            with open(file_path, 'rb') as f:
                file_content = f.read()
            
            # Clean up temporary file
            os.remove(file_path)
            
            # Return file as download
            from flask import make_response
            response = make_response(file_content)
            response.headers['Content-Type'] = mimetype
            response.headers['Content-Disposition'] = f'attachment; filename="{filename}"'
            response.headers['Content-Length'] = len(file_content)
            
            return response
            
        except Exception as e:
            current_app.logger.error(f"Export generation error: {e}")
            return jsonify({
                'success': False, 
                'error': f'Failed to generate {format_type} export: {str(e)}'
            }), 500
        
    except Exception as e:
        current_app.logger.error(f"Export API error: {e}")
        return jsonify({
            'success': False, 
            'error': 'Export failed. Please try again.'
        }), 500

@api_bp.route('/categories', methods=['GET'])
def api_get_categories():
    """Get all available categories"""
    try:
        categories = CategoryRepository.get_all_categories()
        categories_data = []
        
        for category in categories:
            categories_data.append({
                'id': category.id,
                'name': category.name,
                'description': category.description,
                'color': category.color,
                'is_system': category.is_system,
                'created_at': category.created_at.isoformat() if category.created_at else None
            })
        
        return jsonify({
            'success': True,
            'categories': categories_data
        })
        
    except Exception as e:
        current_app.logger.error(f"Error fetching categories: {e}")
        return jsonify({'success': False, 'error': 'Failed to fetch categories'}), 500

@api_bp.route('/categories', methods=['POST'])
@login_required
def api_create_category():
    """Create a new category"""
    try:
        data = request.get_json()
        name = data.get('name', '').strip()
        description = data.get('description', '').strip()
        color = data.get('color', '#6c757d')
        
        if not name:
            return jsonify({'success': False, 'error': 'Category name is required'}), 400
        
        # Check if category already exists
        existing = CategoryRepository.get_category_by_name(name)
        if existing:
            return jsonify({'success': False, 'error': 'Category already exists'}), 400
        
        # Create the category
        category = CategoryRepository.create_category(
            name=name,
            description=description,
            color=color
        )
        
        category_data = {
            'id': category.id,
            'name': category.name,
            'description': category.description,
            'color': category.color,
            'is_system': category.is_system,
            'created_at': category.created_at.isoformat() if category.created_at else None
        }
        
        return jsonify({
            'success': True,
            'category': category_data,
            'message': 'Category created successfully'
        })
        
    except Exception as e:
        current_app.logger.error(f"Error creating category: {e}")
        return jsonify({'success': False, 'error': 'Failed to create category'}), 500

@api_bp.route('/categories/<int:category_id>', methods=['PUT'])
@login_required
def api_update_category(category_id):
    """Update an existing category"""
    try:
        category = Category.query.get(category_id)
        if not category:
            return jsonify({'success': False, 'error': 'Category not found'}), 404
        
        # Don't allow updating system categories
        if category.is_system:
            return jsonify({'success': False, 'error': 'Cannot modify system categories'}), 403
        
        data = request.get_json()
        name = data.get('name', '').strip()
        description = data.get('description', '').strip()
        color = data.get('color', category.color)
        
        if not name:
            return jsonify({'success': False, 'error': 'Category name is required'}), 400
        
        # Check if name already exists (excluding current category)
        existing = Category.query.filter(Category.name == name, Category.id != category_id).first()
        if existing:
            return jsonify({'success': False, 'error': 'Category name already exists'}), 400
        
        # Update category
        category.name = name
        category.description = description
        category.color = color
        
        db.session.commit()
        
        category_data = {
            'id': category.id,
            'name': category.name,
            'description': category.description,
            'color': category.color,
            'is_system': category.is_system,
            'created_at': category.created_at.isoformat() if category.created_at else None
        }
        
        return jsonify({
            'success': True,
            'category': category_data,
            'message': 'Category updated successfully'
        })
        
    except Exception as e:
        current_app.logger.error(f"Error updating category: {e}")
        return jsonify({'success': False, 'error': 'Failed to update category'}), 500

@api_bp.route('/categories/<int:category_id>', methods=['DELETE'])
@login_required
def api_delete_category(category_id):
    """Delete a category"""
    try:
        category = Category.query.get(category_id)
        if not category:
            return jsonify({'success': False, 'error': 'Category not found'}), 404
        
        # Don't allow deleting system categories
        if category.is_system:
            return jsonify({'success': False, 'error': 'Cannot delete system categories'}), 403
        
        # Check if category has papers
        paper_count = ResearchPaper.query.filter_by(category_id=category_id).count()
        if paper_count > 0:
            return jsonify({
                'success': False, 
                'error': f'Cannot delete category. It has {paper_count} paper(s) assigned to it.'
            }), 400
        
        # Delete category
        db.session.delete(category)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Category deleted successfully'
        })
        
    except Exception as e:
        current_app.logger.error(f"Error deleting category: {e}")
        return jsonify({'success': False, 'error': 'Failed to delete category'}), 500

@api_bp.route('/papers/assign-category', methods=['POST'])
@login_required
def api_assign_category():
    """Assign category to papers"""
    try:
        data = request.get_json()
        paper_ids = data.get('paper_ids', [])
        category_id = data.get('category_id')
        
        if not paper_ids:
            return jsonify({'success': False, 'error': 'No papers selected'}), 400
        
        if category_id:
            category = Category.query.get(category_id)
            if not category:
                return jsonify({'success': False, 'error': 'Category not found'}), 404
        
        # Update papers
        updated_count = 0
        for paper_id in paper_ids:
            paper = ResearchPaper.query.filter_by(id=paper_id, user_id=current_user.id).first()
            if paper:
                paper.category_id = category_id
                updated_count += 1
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Successfully updated {updated_count} paper(s)',
            'updated_count': updated_count
        })
        
    except Exception as e:
        current_app.logger.error(f"Error assigning category: {e}")
        return jsonify({'success': False, 'error': 'Failed to assign category'}), 500

@api_bp.route('/papers/<int:paper_id>', methods=['DELETE'])
@login_required
def api_delete_paper(paper_id):
    """Delete a single paper from user's library"""
    try:
        # Check if paper belongs to current user
        paper = ResearchPaper.query.filter_by(id=paper_id, user_id=current_user.id).first()
        if not paper:
            return jsonify({'success': False, 'error': 'Paper not found'}), 404
        
        # Delete PDF file if it exists
        import os
        if paper.pdf_path and os.path.exists(paper.pdf_path):
            try:
                os.remove(paper.pdf_path)
            except Exception as e:
                current_app.logger.warning(f"Could not delete PDF file: {e}")
        
        # Delete paper from database
        success = PaperRepository.delete_paper(paper_id)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Paper deleted successfully'
            })
        else:
            return jsonify({'success': False, 'error': 'Failed to delete paper'}), 500
            
    except Exception as e:
        current_app.logger.error(f"Error deleting paper: {e}")
        return jsonify({'success': False, 'error': 'Failed to delete paper'}), 500

@api_bp.route('/papers/bulk-delete', methods=['POST'])
@login_required
def api_bulk_delete_papers():
    """Delete multiple papers from user's library"""
    try:
        data = request.get_json()
        paper_ids = data.get('paper_ids', [])
        
        if not paper_ids:
            return jsonify({'success': False, 'error': 'No paper IDs provided'}), 400
        
        removed_count = 0
        errors = []
        
        for paper_id in paper_ids:
            try:
                # Check if paper belongs to current user
                paper = ResearchPaper.query.filter_by(id=paper_id, user_id=current_user.id).first()
                if paper:
                    # Delete PDF file if it exists
                    import os
                    if paper.pdf_path and os.path.exists(paper.pdf_path):
                        try:
                            os.remove(paper.pdf_path)
                        except Exception as e:
                            current_app.logger.warning(f"Could not delete PDF file for paper {paper_id}: {e}")
                    
                    # Delete paper from database
                    if PaperRepository.delete_paper(paper_id):
                        removed_count += 1
                    else:
                        errors.append(f"Failed to delete paper {paper_id}")
                else:
                    errors.append(f"Paper {paper_id} not found or access denied")
                    
            except Exception as e:
                current_app.logger.error(f"Error deleting paper {paper_id}: {e}")
                errors.append(f"Error deleting paper {paper_id}: {str(e)}")
        
        response_data = {
            'success': removed_count > 0,
            'removed_count': removed_count,
            'total_requested': len(paper_ids)
        }
        
        if errors:
            response_data['errors'] = errors
        
        if removed_count > 0:
            response_data['message'] = f'Successfully deleted {removed_count} paper(s)'
        else:
            response_data['message'] = 'No papers could be deleted'
            return jsonify(response_data), 400
        
        return jsonify(response_data)
        
    except Exception as e:
        current_app.logger.error(f"Error in bulk delete: {e}")
        return jsonify({'success': False, 'error': 'Bulk delete failed'}), 500

@api_bp.route('/papers/detect-duplicates', methods=['POST'])
@login_required  
def api_detect_library_duplicates():
    """Detect duplicate papers in user's library"""
    try:
        # Get all user's papers
        user_papers = PaperRepository.get_all_papers(user_id=current_user.id)
        
        if not user_papers:
            return jsonify({
                'success': True,
                'duplicate_groups': [],
                'total_duplicates': 0,
                'message': 'No papers in library to check'
            })
        
        # Find duplicates
        duplicate_groups = PaperRepository.find_duplicates(user_id=current_user.id)
        
        # Transform to API response format
        duplicate_data = []
        total_duplicates = 0
        
        for group in duplicate_groups:
            if len(group) > 1:
                # Keep first paper, mark others as duplicates
                duplicates_in_group = []
                for i, paper in enumerate(group[1:], 1):  # Skip first paper
                    duplicates_in_group.append({
                        'id': paper.id,
                        'title': paper.title,
                        'authors': paper.authors or [],
                        'similarity_reason': 'Similar title detected'
                    })
                    total_duplicates += 1
                
                if duplicates_in_group:
                    duplicate_data.append({
                        'original': {
                            'id': group[0].id,
                            'title': group[0].title,
                            'authors': group[0].authors or []
                        },
                        'duplicates': duplicates_in_group
                    })
        
        return jsonify({
            'success': True,
            'duplicate_groups': duplicate_data,
            'total_duplicates': total_duplicates,
            'message': f'Found {len(duplicate_data)} groups with {total_duplicates} duplicate papers' if total_duplicates > 0 else 'No duplicates found'
        })
        
    except Exception as e:
        current_app.logger.error(f"Error detecting duplicates: {e}")
        return jsonify({'success': False, 'error': 'Failed to detect duplicates'}), 500

@api_bp.route('/papers/remove-duplicates', methods=['POST'])
@login_required
def api_remove_duplicates():
    """Remove detected duplicate papers from user's library"""
    try:
        data = request.get_json()
        duplicate_paper_ids = data.get('duplicate_ids', [])
        
        if not duplicate_paper_ids:
            # Auto-detect and remove duplicates
            duplicate_groups = PaperRepository.find_duplicates(user_id=current_user.id)
            duplicate_paper_ids = []
            
            # Collect IDs of duplicate papers (keep first in each group)
            for group in duplicate_groups:
                if len(group) > 1:
                    # Add all but the first paper in each group
                    duplicate_paper_ids.extend([paper.id for paper in group[1:]])
        
        if not duplicate_paper_ids:
            return jsonify({
                'success': True,
                'removed_count': 0,
                'message': 'No duplicates found to remove'
            })
        
        # Remove the duplicate papers
        removed_count = 0
        errors = []
        
        for paper_id in duplicate_paper_ids:
            try:
                # Verify paper belongs to current user
                paper = ResearchPaper.query.filter_by(id=paper_id, user_id=current_user.id).first()
                if paper:
                    # Delete PDF file if it exists
                    import os
                    if paper.pdf_path and os.path.exists(paper.pdf_path):
                        try:
                            os.remove(paper.pdf_path)
                        except Exception as e:
                            current_app.logger.warning(f"Could not delete PDF file: {e}")
                    
                    # Delete from database
                    if PaperRepository.delete_paper(paper_id):
                        removed_count += 1
                    else:
                        errors.append(f"Failed to delete paper {paper_id}")
                        
            except Exception as e:
                current_app.logger.error(f"Error removing duplicate {paper_id}: {e}")
                errors.append(f"Error removing paper {paper_id}")
        
        response_data = {
            'success': removed_count > 0,
            'removed_count': removed_count,
            'total_processed': len(duplicate_paper_ids)
        }
        
        if errors:
            response_data['errors'] = errors
        
        if removed_count > 0:
            response_data['message'] = f'Successfully removed {removed_count} duplicate paper(s)'
        else:
            response_data['message'] = 'No duplicates could be removed'
        
        return jsonify(response_data)
        
    except Exception as e:
        current_app.logger.error(f"Error removing duplicates: {e}")
        return jsonify({'success': False, 'error': 'Failed to remove duplicates'}), 500

# Blueprint is already defined above as api_bp
# Import this blueprint in app.py with: from api_routes import api_bp

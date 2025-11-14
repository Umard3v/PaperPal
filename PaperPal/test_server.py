#!/usr/bin/env python3
"""
Simple test Flask server for debugging search functionality
This bypasses the circular import issues in the main app
"""

from flask import Flask, jsonify, request
import logging

# Set up logging
logging.basicConfig(level=logging.DEBUG)

# Create Flask app
app = Flask(__name__)

# Add basic CORS headers
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

# Test the digital libraries service directly
@app.route('/api/search', methods=['POST'])
def test_search():
    """Test search endpoint"""
    try:
        data = request.get_json()
        query = data.get('query', '').strip()
        selected_libraries = data.get('libraries', [])
        
        print(f"Search request: query='{query}', libraries={selected_libraries}")
        
        if not query:
            return jsonify({'success': False, 'error': 'Please enter search keywords'}), 400
        
        if not selected_libraries:
            return jsonify({'success': False, 'error': 'Please select at least one digital library'}), 400
        
        # Import and use digital libraries service
        from services.digital_libraries import DigitalLibraryManager
        
        library_manager = DigitalLibraryManager()
        results = library_manager.search_multiple_libraries(query, selected_libraries)
        
        print(f"Search results: {len(results)} papers found")
        
        return jsonify({
            'success': True,
            'results': results,
            'message': f'Found {len(results)} papers'
        })
        
    except Exception as e:
        print(f"Search error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': f'Search failed: {str(e)}'}), 500

@app.route('/api/dashboard-stats', methods=['GET'])
def test_dashboard():
    """Test dashboard endpoint"""
    return jsonify({
        'success': True,
        'stats': {
            'total_papers': 0,
            'categories': 0,
            'recent_papers': []
        }
    })

@app.route('/api/library-status', methods=['GET'])
def test_library_status():
    """Test library status endpoint"""
    try:
        from services.digital_libraries import DigitalLibraryManager
        library_manager = DigitalLibraryManager()
        
        # Get API status
        status_info = library_manager.check_api_status()
        
        return jsonify({
            'success': True,
            'library_status': status_info,
            'available_libraries': library_manager.get_available_libraries()
        })
        
    except Exception as e:
        print(f"Library status error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'message': 'Test server running'})

if __name__ == '__main__':
    print("=" * 60)
    print("🔍 PaperPal Test Server")
    print("   This is a simplified server for testing search functionality")
    print("   Available endpoints:")
    print("   - GET  /health")
    print("   - POST /api/search")
    print("   - GET  /api/dashboard-stats")  
    print("   - GET  /api/library-status")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5000, debug=True)
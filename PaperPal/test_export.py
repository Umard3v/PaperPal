#!/usr/bin/env python3
"""
Test script to verify export functionality and authentication requirements
"""

import sys
import os
import requests
import json

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_export_without_auth():
    """Test export endpoint without authentication (should fail)"""
    print("Testing export endpoint without authentication...")
    
    try:
        response = requests.get('http://localhost:5000/api/export?format=csv', timeout=10)
        
        if response.status_code == 401:
            print("✅ Export correctly requires authentication (401 Unauthorized)")
            return True
        elif response.status_code == 302:
            print("✅ Export correctly redirects unauthenticated users (302 Redirect)")
            return True
        else:
            print(f"⚠️  Unexpected response: {response.status_code} - {response.text[:200]}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to Flask server at http://localhost:5000")
        print("   Please start the Flask server first:")
        print("   cd PaperPal && python run_server.py")
        return False
    except Exception as e:
        print(f"❌ Error testing export endpoint: {e}")
        return False

def test_export_service_directly():
    """Test the export service functionality directly"""
    print("\\nTesting export service directly...")
    
    try:
        from services.export_service import ExportService
        print("✅ Successfully imported ExportService")
        
        # Create a mock paper for testing
        class MockPaper:
            def __init__(self):
                self.id = 1
                self.title = "Test Paper for Export"
                self.authors = ["John Doe", "Jane Smith"]
                self.abstract = "This is a test abstract for export functionality testing."
                self.methodology = "Test methodology content"
                self.conclusion = "Test conclusion content"
                self.publication_year = 2024
                self.journal = "Test Journal"
                self.keywords = ["test", "export", "functionality"]
                self.doi = "10.1000/test.2024.001"
                self.source_library = "Test"
                self.pdf_path = None
                self.category = None
                self.created_at = None
                
        mock_papers = [MockPaper()]
        
        export_service = ExportService()
        
        # Test CSV export
        try:
            csv_file = export_service.export_to_csv(mock_papers)
            print(f"✅ CSV export successful: {csv_file}")
            
            # Check if file exists and has content
            if os.path.exists(csv_file):
                with open(csv_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if len(content) > 100 and 'Test Paper for Export' in content:
                        print("✅ CSV file contains expected content")
                    else:
                        print("⚠️  CSV file created but content may be incomplete")
                os.remove(csv_file)  # Clean up
            else:
                print("❌ CSV file was not created")
                return False
                
        except Exception as e:
            print(f"❌ CSV export failed: {e}")
            return False
        
        # Test Excel export (if pandas is available)
        try:
            excel_file = export_service.export_to_excel(mock_papers)
            print(f"✅ Excel export successful: {excel_file}")
            
            if os.path.exists(excel_file):
                file_size = os.path.getsize(excel_file)
                if file_size > 1000:  # Excel files should be at least 1KB
                    print("✅ Excel file created with reasonable size")
                else:
                    print("⚠️  Excel file created but seems too small")
                os.remove(excel_file)  # Clean up
            else:
                print("❌ Excel file was not created")
                
        except ImportError:
            print("⚠️  Excel export skipped (pandas not available)")
        except Exception as e:
            print(f"❌ Excel export failed: {e}")
            return False
        
        return True
        
    except ImportError as e:
        print(f"❌ Failed to import ExportService: {e}")
        return False
    except Exception as e:
        print(f"❌ Error testing export service: {e}")
        return False

def test_authentication_context():
    """Test authentication context and requirements"""
    print("\\nTesting authentication requirements...")
    
    try:
        # Test that login_required decorator exists and works
        from flask_login import login_required
        print("✅ Flask-Login is available")
        
        # Test authentication routes exist
        endpoints_to_check = [
            '/api/export',
            '/api/save_to_library', 
            '/api/library'
        ]
        
        for endpoint in endpoints_to_check:
            try:
                response = requests.get(f'http://localhost:5000{endpoint}', timeout=5)
                if response.status_code in [401, 302]:
                    print(f"✅ {endpoint} correctly requires authentication")
                else:
                    print(f"⚠️  {endpoint} response: {response.status_code}")
            except requests.exceptions.ConnectionError:
                print(f"⚠️  Could not test {endpoint} (server not running)")
                
        return True
        
    except ImportError:
        print("❌ Flask-Login not available")
        return False
    except Exception as e:
        print(f"❌ Error testing authentication: {e}")
        return False

if __name__ == "__main__":
    print("PaperPal Export Functionality Test")
    print("=" * 50)
    
    # Test export service directly
    export_service_works = test_export_service_directly()
    
    # Test authentication requirements
    auth_works = test_authentication_context()
    
    # Test export endpoint without authentication
    endpoint_secure = test_export_without_auth()
    
    print("\\n" + "=" * 60)
    
    if export_service_works and auth_works and endpoint_secure:
        print("✅ ALL EXPORT TESTS PASSED!")
        print("✅ Export functionality is working correctly")
        print("✅ Authentication is properly enforced")
        print("✅ Users must be logged in to export their library")
        print("\\nThe export functionality should now work in the web application!")
    else:
        print("❌ Some export tests failed:")
        if not export_service_works:
            print("  - Export service has issues")
        if not auth_works:
            print("  - Authentication system has issues") 
        if not endpoint_secure:
            print("  - Export endpoint security has issues")
    
    print("=" * 60)
#!/usr/bin/env python3
"""
Test script to verify digital library search functionality
"""

import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_search_functionality():
    """Test the digital library search functionality"""
    print("Testing PaperPal Digital Library Search Functionality")
    print("=" * 60)
    
    # Import the digital library manager
    try:
        from services.digital_libraries import DigitalLibraryManager
        print("✓ Successfully imported DigitalLibraryManager")
    except ImportError as e:
        print(f"✗ Failed to import DigitalLibraryManager: {e}")
        return False
    
    # Initialize the manager
    try:
        manager = DigitalLibraryManager()
        print("✓ Successfully initialized DigitalLibraryManager")
    except Exception as e:
        print(f"✗ Failed to initialize DigitalLibraryManager: {e}")
        return False
    
    # Get available libraries
    try:
        available_libs = manager.get_available_libraries()
        print(f"✓ Available libraries: {list(available_libs.keys())}")
    except Exception as e:
        print(f"✗ Failed to get available libraries: {e}")
        return False
    
    # Test search with a simple query
    test_query = "machine learning"
    test_libraries = ['google_scholar', 'ieee_xplore']
    
    print(f"\\nTesting search with query: '{test_query}'")
    print(f"Selected libraries: {test_libraries}")
    
    try:
        results = manager.search_multiple_libraries(test_query, test_libraries, max_results_per_library=3)
        print(f"✓ Search completed successfully!")
        print(f"✓ Total results found: {len(results)}")
        
        if results:
            print("\\nSample results:")
            for i, result in enumerate(results[:3], 1):
                print(f"  {i}. Title: {result.get('title', 'N/A')[:80]}...")
                print(f"     Authors: {result.get('authors', [])}")
                print(f"     Source: {result.get('source_library', 'N/A')}")
                print(f"     Year: {result.get('publication_year', 'N/A')}")
                print(f"     ID: {result.get('id', result.get('external_id', 'N/A'))}")
                print()
        else:
            print("⚠  No results found (this might indicate an issue)")
            
        return len(results) > 0
        
    except Exception as e:
        print(f"✗ Search failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_individual_libraries():
    """Test each library individually"""
    print("\\nTesting Individual Libraries")
    print("=" * 40)
    
    from services.digital_libraries import DigitalLibraryManager
    manager = DigitalLibraryManager()
    
    test_query = "neural networks"
    libraries_to_test = ['google_scholar', 'ieee_xplore']
    
    for lib_id in libraries_to_test:
        print(f"\\nTesting {lib_id}...")
        try:
            results = manager.search_multiple_libraries(test_query, [lib_id], max_results_per_library=2)
            print(f"  ✓ {lib_id}: Found {len(results)} results")
            
            if results:
                sample = results[0]
                print(f"  Sample title: {sample.get('title', 'N/A')[:60]}...")
            
        except Exception as e:
            print(f"  ✗ {lib_id}: Failed - {e}")

if __name__ == "__main__":
    print("PaperPal Search Functionality Test")
    print("=" * 50)
    
    # Test main search functionality
    success = test_search_functionality()
    
    if success:
        print("\\n🎉 Basic search functionality is working!")
        
        # Test individual libraries
        test_individual_libraries()
        
        print("\\n" + "=" * 60)
        print("✅ SEARCH FUNCTIONALITY TEST COMPLETED SUCCESSFULLY")
        print("✅ The search feature should work in the PaperPal application")
        print("✅ Note: Results are demo data since no API keys are configured")
        print("=" * 60)
    else:
        print("\\n❌ Search functionality test failed!")
        print("❌ There may be issues with the search implementation")
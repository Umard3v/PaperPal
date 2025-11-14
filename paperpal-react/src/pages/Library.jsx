import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { 
  FaBook, 
  FaCopy, 
  FaDownload, 
  FaFilter, 
  FaTimes, 
  FaTrash, 
  FaTag, 
  FaEye, 
  FaFilePdf,
  FaUser,
  FaJournalWhills,
  FaExternalLinkAlt,
  FaTags,
  FaBookOpen,
  FaSearch,
  FaUpload,
  FaFileCsv,
  FaFileExcel,
  FaCog,
  FaCheckDouble,
  FaPlus
} from 'react-icons/fa';
import { useAlerts } from '../context/AlertContext';
import { useAuth } from '../context/AuthContext';
import apiService from '../services/api';
import CategoryModal from '../components/CategoryModal';
import CategoryManagement from '../components/CategoryManagement';

const PaperItem = ({ paper, isSelected, onSelect, onView, onCategorize, onViewPDF }) => {
  return (
    <div className={`border-b border-gray-200 dark:border-gray-700 p-4 last:border-b-0 paper-item ${isSelected ? 'selected' : ''}`}>
      <div className="flex items-start space-x-4">
        <div className="flex-shrink-0 pt-1">
          <input
            type="checkbox"
            checked={isSelected}
            onChange={onSelect}
            className="w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
          />
        </div>
        
        <div className="flex-1 min-w-0">
          <div className="flex justify-between items-start mb-2">
            <h5 className="text-lg font-medium text-gray-900 dark:text-white leading-tight">
              {paper.title}
            </h5>
            <small className="text-gray-500 ml-4 flex-shrink-0">{paper.date}</small>
          </div>
          
          {paper.authors && paper.authors.length > 0 && (
            <p className="text-gray-600 dark:text-gray-300 text-sm mb-2 flex items-center">
              <FaUser className="mr-2 text-xs" />
              {paper.authors.join(', ')}
            </p>
          )}
          
          {paper.abstract && (
            <p className="text-gray-700 dark:text-gray-300 text-sm mb-3">
              {paper.abstract.length > 300 
                ? `${paper.abstract.substring(0, 300)}...` 
                : paper.abstract
              }
            </p>
          )}
          
          <div className="flex flex-wrap gap-2 mb-3">
            <span className="bg-gray-100 dark:bg-gray-700 text-gray-800 dark:text-gray-200 px-2 py-1 rounded text-xs">
              {paper.category || 'Uncategorized'}
            </span>
            <span className="bg-blue-100 dark:bg-blue-900 text-blue-800 dark:text-blue-200 px-2 py-1 rounded text-xs">
              {paper.source}
            </span>
            {paper.pdfAvailable && (
              <span className="bg-green-100 dark:bg-green-900 text-green-800 dark:text-green-200 px-2 py-1 rounded text-xs flex items-center">
                <FaFilePdf className="mr-1" />
                PDF Available
              </span>
            )}
            {paper.year && (
              <span className="bg-yellow-100 dark:bg-yellow-900 text-yellow-800 dark:text-yellow-200 px-2 py-1 rounded text-xs">
                {paper.year}
              </span>
            )}
          </div>
          
          {paper.keywords && paper.keywords.length > 0 && (
            <div className="mb-3">
              <div className="text-sm text-gray-500 dark:text-gray-400 flex items-center flex-wrap">
                <FaTags className="mr-2" />
                {paper.keywords.slice(0, 5).map((keyword, index) => (
                  <span key={index} className="keyword-tag">
                    {keyword}
                  </span>
                ))}
                {paper.keywords.length > 5 && (
                  <span className="text-gray-500 text-xs ml-1">
                    +{paper.keywords.length - 5} more
                  </span>
                )}
              </div>
            </div>
          )}
          
          {paper.journal && (
            <div className="text-sm text-gray-600 dark:text-gray-400 mb-3 flex items-center">
              <FaJournalWhills className="mr-2" />
              {paper.journal}
            </div>
          )}
          
          {paper.doi && (
            <div className="text-sm mb-3">
              <a 
                href={`https://doi.org/${paper.doi}`}
                target="_blank"
                rel="noopener noreferrer"
                className="text-blue-600 hover:text-blue-700 flex items-center"
              >
                <FaExternalLinkAlt className="mr-1" />
                DOI: {paper.doi}
              </a>
            </div>
          )}
        </div>
        
        <div className="flex-shrink-0">
          <div className="flex flex-col space-y-2">
            <button
              onClick={() => onCategorize(paper.id)}
              className="flex items-center px-3 py-1 text-sm border border-blue-500 text-blue-600 rounded hover:bg-blue-50 dark:hover:bg-blue-900 transition-colors"
            >
              <FaTag className="mr-1" />
              Categorize
            </button>
            <button
              onClick={() => onView(paper.id)}
              className="flex items-center px-3 py-1 text-sm border border-blue-500 text-blue-600 rounded hover:bg-blue-50 dark:hover:bg-blue-900 transition-colors"
            >
              <FaEye className="mr-1" />
              View Details
            </button>
            {paper.pdfAvailable && (
              <button
                onClick={() => onViewPDF(paper.pdfPath)}
                className="flex items-center px-3 py-1 text-sm border border-green-500 text-green-600 rounded hover:bg-green-50 dark:hover:bg-green-900 transition-colors"
              >
                <FaFilePdf className="mr-1" />
                View PDF
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

const Library = () => {
  const [papers, setPapers] = useState([]);
  const [filteredPapers, setFilteredPapers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('');
  const [selectedPapers, setSelectedPapers] = useState(new Set());
  const [selectAll, setSelectAll] = useState(false);
  const [categories, setCategories] = useState([]);
  
  // Modal states
  const [categoryModal, setCategoryModal] = useState({
    isOpen: false,
    paperId: null,
    paperIds: [],
    currentCategory: null
  });
  const [categoryManagementOpen, setCategoryManagementOpen] = useState(false);
  
  const { showSuccess, showError, showWarning, showInfo } = useAlerts();
  const { user, isAuthenticated } = useAuth();

  // Load library data from API
  useEffect(() => {
    const loadLibraryData = async () => {
      try {
        const result = await apiService.getLibrary({
          search: searchQuery,
          category: selectedCategory
        });
        
        if (result.success) {
          // Transform Flask paper data to React format
          const transformedPapers = result.papers.map(paper => ({
            id: paper.id,
            title: paper.title,
            authors: paper.authors || [],
            abstract: paper.abstract || '',
            category: paper.category?.name || 'Uncategorized',
            source: paper.source_library || 'Unknown',
            date: paper.created_at ? new Date(paper.created_at).toISOString().split('T')[0] : '',
            journal: paper.journal || '',
            keywords: paper.keywords || [],
            year: paper.publication_year,
            doi: paper.doi || '',
            pdfAvailable: !!paper.pdf_path,
            pdfPath: paper.pdf_path || ''
          }));
          
          setPapers(transformedPapers);
          setCategories(result.categories || []);
        } else {
          showError(result.error || 'Failed to load library data');
        }
      } catch (error) {
        showError('Failed to load library data');
      } finally {
        setLoading(false);
      }
    };
    
    loadLibraryData();
  }, [searchQuery, selectedCategory]);

  // Filter papers based on search and category
  useEffect(() => {
    let filtered = papers;

    if (searchQuery) {
      const query = searchQuery.toLowerCase();
      filtered = filtered.filter(paper => 
        paper.title.toLowerCase().includes(query) ||
        paper.abstract.toLowerCase().includes(query) ||
        paper.authors.some(author => author.toLowerCase().includes(query))
      );
    }

    if (selectedCategory) {
      filtered = filtered.filter(paper => paper.category === selectedCategory);
    }

    setFilteredPapers(filtered);
  }, [papers, searchQuery, selectedCategory]);

  const handleSelectAll = () => {
    if (selectAll) {
      setSelectedPapers(new Set());
    } else {
      setSelectedPapers(new Set(filteredPapers.map(paper => paper.id)));
    }
    setSelectAll(!selectAll);
  };

  const handlePaperSelect = (paperId) => {
    const newSelected = new Set(selectedPapers);
    if (newSelected.has(paperId)) {
      newSelected.delete(paperId);
    } else {
      newSelected.add(paperId);
    }
    setSelectedPapers(newSelected);
    setSelectAll(newSelected.size === filteredPapers.length && filteredPapers.length > 0);
  };

  const handleRemoveSelected = async () => {
    if (selectedPapers.size === 0) {
      showWarning('Please select papers to remove');
      return;
    }

    if (confirm(`Are you sure you want to remove ${selectedPapers.size} selected paper(s) from your library? This action cannot be undone.`)) {
      try {
        const paperIds = Array.from(selectedPapers);
        const result = await apiService.bulkDeletePapers(paperIds);
        
        if (result.success) {
          // Reload library data to reflect changes
          const libraryResult = await apiService.getLibrary({
            search: searchQuery,
            category: selectedCategory
          });
          
          if (libraryResult.success) {
            const transformedPapers = libraryResult.papers.map(paper => ({
              id: paper.id,
              title: paper.title,
              authors: paper.authors || [],
              abstract: paper.abstract || '',
              category: paper.category?.name || 'Uncategorized',
              source: paper.source_library || 'Unknown',
              date: paper.created_at ? new Date(paper.created_at).toISOString().split('T')[0] : '',
              journal: paper.journal || '',
              keywords: paper.keywords || [],
              year: paper.publication_year,
              doi: paper.doi || '',
              pdfAvailable: !!paper.pdf_path,
              pdfPath: paper.pdf_path || ''
            }));
            
            setPapers(transformedPapers);
          }
          
          setSelectedPapers(new Set());
          setSelectAll(false);
          showSuccess(result.data.message || `Removed ${result.data.removed_count} paper(s) from your library`);
        } else {
          showError(result.error || 'Failed to remove papers');
        }
      } catch (error) {
        showError('Error removing papers');
      }
    }
  };

  const handleRemoveDuplicates = async () => {
    if (papers.length === 0) {
      showInfo('No papers to check for duplicates');
      return;
    }

    showInfo('🔍 Checking for duplicate papers...');
    
    try {
      // Detect duplicates using real API
      const duplicateResult = await apiService.detectLibraryDuplicates();
      
      if (duplicateResult.success) {
        const totalDuplicates = duplicateResult.data.total_duplicates;
        
        if (totalDuplicates === 0) {
          showSuccess('✅ No duplicates found in your library');
          return;
        }
        
        // Ask user for confirmation before removing
        const duplicateGroups = duplicateResult.data.duplicate_groups;
        let duplicateDetails = 'Duplicates found:\n';
        duplicateGroups.slice(0, 3).forEach((group, index) => {
          duplicateDetails += `\n${index + 1}. "${group.original.title}" has ${group.duplicates.length} duplicate(s)`;
        });
        if (duplicateGroups.length > 3) {
          duplicateDetails += `\n... and ${duplicateGroups.length - 3} more groups`;
        }
        duplicateDetails += `\n\nTotal: ${totalDuplicates} duplicate papers will be removed.\nOriginal papers will be kept.`;
        
        if (confirm(duplicateDetails + '\n\nProceed with removal?')) {
          showInfo('🗑️ Removing duplicate papers...');
          
          // Remove the duplicates
          const removeResult = await apiService.removeLibraryDuplicates();
          
          if (removeResult.success) {
            // Reload library data to reflect changes
            const libraryResult = await apiService.getLibrary({
              search: searchQuery,
              category: selectedCategory
            });
            
            if (libraryResult.success) {
              const transformedPapers = libraryResult.papers.map(paper => ({
                id: paper.id,
                title: paper.title,
                authors: paper.authors || [],
                abstract: paper.abstract || '',
                category: paper.category?.name || 'Uncategorized',
                source: paper.source_library || 'Unknown',
                date: paper.created_at ? new Date(paper.created_at).toISOString().split('T')[0] : '',
                journal: paper.journal || '',
                keywords: paper.keywords || [],
                year: paper.publication_year,
                doi: paper.doi || '',
                pdfAvailable: !!paper.pdf_path,
                pdfPath: paper.pdf_path || ''
              }));
              
              setPapers(transformedPapers);
            }
            
            showSuccess(removeResult.data.message || `Removed ${removeResult.data.removed_count} duplicate paper(s) from your library`);
          } else {
            showError(removeResult.error || 'Failed to remove duplicates');
          }
        }
      } else {
        showError(duplicateResult.error || 'Failed to detect duplicates');
      }
    } catch (error) {
      showError('Error checking for duplicates');
    }
  };

  const handleCategorize = (paperId) => {
    const paper = papers.find(p => p.id === paperId);
    setCategoryModal({
      isOpen: true,
      paperId: paperId,
      paperIds: [],
      currentCategory: paper?.category || null
    });
  };

  const handleBulkCategorize = () => {
    if (selectedPapers.size === 0) {
      showWarning('Please select papers to categorize');
      return;
    }
    setCategoryModal({
      isOpen: true,
      paperId: null,
      paperIds: Array.from(selectedPapers),
      currentCategory: null
    });
  };

  const handleCategoryUpdated = (categoryId, updatedPaperIds) => {
    // Reload library data to reflect changes
    const loadLibraryData = async () => {
      try {
        const result = await apiService.getLibrary({
          search: searchQuery,
          category: selectedCategory
        });
        
        if (result.success) {
          const transformedPapers = result.papers.map(paper => ({
            id: paper.id,
            title: paper.title,
            authors: paper.authors || [],
            abstract: paper.abstract || '',
            category: paper.category?.name || 'Uncategorized',
            source: paper.source_library || 'Unknown',
            date: paper.created_at ? new Date(paper.created_at).toISOString().split('T')[0] : '',
            journal: paper.journal || '',
            keywords: paper.keywords || [],
            year: paper.publication_year,
            doi: paper.doi || '',
            pdfAvailable: !!paper.pdf_path,
            pdfPath: paper.pdf_path || ''
          }));
          
          setPapers(transformedPapers);
          setCategories(result.categories || []);
        }
      } catch (error) {
        console.error('Error reloading library data:', error);
      }
    };
    
    loadLibraryData();
    
    // Clear selected papers after bulk operation
    if (updatedPaperIds.length > 1) {
      setSelectedPapers(new Set());
      setSelectAll(false);
    }
  };

  const handleViewPaper = (paperId) => {
    // Navigate to paper details page
    showInfo(`Navigating to paper details for ID: ${paperId}`);
  };

  const handleViewPDF = (pdfPath) => {
    // Open PDF in new tab
    window.open(`/static/uploads/${pdfPath}`, '_blank');
  };

  const handleExportSelected = async (format) => {
    // Check if user is authenticated
    if (!isAuthenticated) {
      showError('You must be logged in to export your library. Please sign in first.');
      return;
    }

    if (papers.length === 0) {
      showWarning('No papers in your library to export.');
      return;
    }

    let exportMessage = '';
    if (selectedPapers.size === 0) {
      if (confirm(`No papers selected. Export all ${papers.length} papers as ${format.toUpperCase()}?`)) {
        exportMessage = `all ${papers.length} papers`;
      } else {
        return;
      }
    } else {
      exportMessage = `${selectedPapers.size} selected papers`;
    }

    try {
      showInfo(`🔄 Exporting ${exportMessage} as ${format.toUpperCase()}...`);
      
      const result = await apiService.exportLibrary(format);
      
      if (result.success) {
        showSuccess(`✅ Successfully exported ${exportMessage} as ${format.toUpperCase()}!`);
      } else {
        showError(result.error || `Failed to export as ${format.toUpperCase()}. Please try again.`);
      }
    } catch (error) {
      console.error('Export error:', error);
      showError(`Export failed: ${error.message}`);
    }
  };

  const clearFilters = () => {
    setSearchQuery('');
    setSelectedCategory('');
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-lg">
        <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
          <div>
            <h1 className="text-3xl font-bold mb-2 flex items-center text-gray-900 dark:text-white">
              <FaBook className="mr-3 text-blue-500" />
              My Research Library
            </h1>
            <p className="text-gray-600 dark:text-gray-300">
              {filteredPapers.length} paper(s) in your collection
            </p>
          </div>
          <div className="flex flex-wrap gap-3">
            <button
              onClick={() => setCategoryManagementOpen(true)}
              className="flex items-center px-4 py-2 bg-purple-600 text-white rounded-md hover:bg-purple-700 font-medium"
            >
              <FaCog className="mr-2" />
              Manage Categories
            </button>
            <button
              onClick={handleBulkCategorize}
              disabled={selectedPapers.size === 0}
              className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 font-medium disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <FaCheckDouble className="mr-2" />
              Categorize Selected ({selectedPapers.size})
            </button>
            <button
              onClick={handleRemoveDuplicates}
              className="flex items-center px-4 py-2 bg-yellow-600 text-white rounded-md hover:bg-yellow-700 font-medium"
            >
              <FaCopy className="mr-2" />
              Remove Duplicates
            </button>
            {isAuthenticated && (
              <div className="relative group">
                <button className="flex items-center px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 font-medium">
                  <FaDownload className="mr-2" />
                  Export
                </button>
                <div className="absolute right-0 mt-2 w-48 bg-white dark:bg-gray-800 rounded-md shadow-lg py-1 z-10 opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all">
                  <button
                    onClick={() => handleExportSelected('csv')}
                    className="flex items-center w-full px-4 py-2 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700"
                  >
                    <FaFileCsv className="mr-2" />
                    Export as CSV
                  </button>
                  <button
                    onClick={() => handleExportSelected('excel')}
                    className="flex items-center w-full px-4 py-2 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700"
                  >
                    <FaFileExcel className="mr-2" />
                    Export as Excel
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Filters */}
      <div className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-lg">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="md:col-span-2">
            <label htmlFor="search" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Search Papers
            </label>
            <input
              type="text"
              id="search"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search by title, author, or abstract..."
              className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-700 dark:text-white"
            />
          </div>
          <div>
            <label htmlFor="category" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Filter by Category
            </label>
            <select
              id="category"
              value={selectedCategory}
              onChange={(e) => setSelectedCategory(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-700 dark:text-white"
            >
              <option value="">All Categories</option>
              {categories.map((category) => (
                <option key={category.name} value={category.name}>
                  {category.name}
                </option>
              ))}
            </select>
          </div>
          <div className="flex items-end gap-2">
            <button
              onClick={() => {/* Apply filters logic can go here */}}
              className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 font-medium"
            >
              <FaFilter className="mr-2" />
              Filter
            </button>
            <button
              onClick={clearFilters}
              className="flex items-center px-4 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700 font-medium"
            >
              <FaTimes className="mr-2" />
              Clear
            </button>
          </div>
        </div>
      </div>

      {/* Papers List */}
      {filteredPapers.length > 0 ? (
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow-lg">
          <div className="p-6 border-b border-gray-200 dark:border-gray-700">
            <div className="flex justify-between items-center">
              <label className="flex items-center">
                <input
                  type="checkbox"
                  checked={selectAll}
                  onChange={handleSelectAll}
                  className="w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
                />
                <span className="ml-2 font-medium text-gray-900 dark:text-white">Select All Papers</span>
              </label>
              <button
                onClick={handleRemoveSelected}
                className="flex items-center px-3 py-2 bg-red-600 text-white text-sm rounded-md hover:bg-red-700"
              >
                <FaTrash className="mr-1" />
                Remove Selected
              </button>
            </div>
          </div>
          
          <div>
            {filteredPapers.map((paper) => (
              <PaperItem
                key={paper.id}
                paper={paper}
                isSelected={selectedPapers.has(paper.id)}
                onSelect={() => handlePaperSelect(paper.id)}
                onView={handleViewPaper}
                onCategorize={handleCategorize}
                onViewPDF={handleViewPDF}
              />
            ))}
          </div>
        </div>
      ) : (
        /* Empty State */
        <div className="bg-white dark:bg-gray-800 rounded-lg p-12 text-center shadow-lg">
          <FaBookOpen className="text-6xl text-gray-300 dark:text-gray-600 mb-4 mx-auto" />
          <h3 className="text-xl font-semibold mb-3 text-gray-900 dark:text-white">
            {(searchQuery || selectedCategory) ? 'No Papers Match Your Filters' : 'No Papers in Library'}
          </h3>
          {(searchQuery || selectedCategory) ? (
            <>
              <p className="text-gray-600 dark:text-gray-300 mb-4">
                No papers match your current search or filter criteria.
              </p>
              <button
                onClick={clearFilters}
                className="inline-flex items-center px-4 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700"
              >
                <FaTimes className="mr-2" />
                Clear Filters
              </button>
            </>
          ) : (
            <>
              <p className="text-gray-600 dark:text-gray-300 mb-6">
                Your research library is empty. Start by searching for papers or uploading PDF files.
              </p>
              <div className="space-x-4">
                <Link
                  to="/search"
                  className="inline-flex items-center px-6 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
                >
                  <FaSearch className="mr-2" />
                  Search Papers
                </Link>
                <Link
                  to="/upload"
                  className="inline-flex items-center px-6 py-2 bg-green-600 text-white rounded-md hover:bg-green-700"
                >
                  <FaUpload className="mr-2" />
                  Upload PDFs
                </Link>
              </div>
            </>
          )}
        </div>
      )}
      
      {/* Category Modal */}
      <CategoryModal
        isOpen={categoryModal.isOpen}
        onClose={() => setCategoryModal({ isOpen: false, paperId: null, paperIds: [], currentCategory: null })}
        paperId={categoryModal.paperId}
        paperIds={categoryModal.paperIds}
        currentCategory={categoryModal.currentCategory}
        onCategoryUpdated={handleCategoryUpdated}
      />
      
      {/* Category Management Modal */}
      <CategoryManagement
        isOpen={categoryManagementOpen}
        onClose={() => setCategoryManagementOpen(false)}
        onCategoryUpdated={() => {
          // Reload library data when categories are updated
          const loadLibraryData = async () => {
            try {
              const result = await apiService.getLibrary({
                search: searchQuery,
                category: selectedCategory
              });
              
              if (result.success) {
                const transformedPapers = result.papers.map(paper => ({
                  id: paper.id,
                  title: paper.title,
                  authors: paper.authors || [],
                  abstract: paper.abstract || '',
                  category: paper.category?.name || 'Uncategorized',
                  source: paper.source_library || 'Unknown',
                  date: paper.created_at ? new Date(paper.created_at).toISOString().split('T')[0] : '',
                  journal: paper.journal || '',
                  keywords: paper.keywords || [],
                  year: paper.publication_year,
                  doi: paper.doi || '',
                  pdfAvailable: !!paper.pdf_path,
                  pdfPath: paper.pdf_path || ''
                }));
                
                setPapers(transformedPapers);
                setCategories(result.categories || []);
              }
            } catch (error) {
              console.error('Error reloading library data:', error);
            }
          };
          loadLibraryData();
        }}
      />
    </div>
  );
};

export default Library;

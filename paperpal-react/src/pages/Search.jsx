import React, { useState, useEffect } from 'react';
import { 
  FaSearch, 
  FaFilter, 
  FaCheckDouble, 
  FaPlus, 
  FaCopy, 
  FaTrash, 
  FaUser, 
  FaCalendar, 
  FaJournalWhills, 
  FaExternalLinkAlt, 
  FaBookmark, 
  FaCheck, 
  FaSpinner,
  FaLightbulb,
  FaDatabase,
  FaQuestionCircle,
  FaTag
} from 'react-icons/fa';
import { useAuth } from '../context/AuthContext';
import { useAlerts } from '../context/AlertContext';
import apiService from '../services/api';
import CategoryModal from '../components/CategoryModal';

const SearchTips = () => (
  <div className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-lg">
    <h5 className="text-lg font-semibold mb-4 flex items-center text-gray-900 dark:text-white">
      <FaQuestionCircle className="mr-2 text-blue-500" />
      Search Tips
    </h5>
    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
      <div>
        <h6 className="font-medium mb-3 flex items-center text-gray-900 dark:text-white">
          <FaLightbulb className="mr-2 text-yellow-500" />
          Effective Keywords
        </h6>
        <ul className="text-sm text-gray-600 dark:text-gray-300 space-y-1">
          <li>• Use specific technical terms</li>
          <li>• Include synonyms and variations</li>
          <li>• Try different combinations</li>
          <li>• Use quotes for exact phrases</li>
        </ul>
      </div>
      <div>
        <h6 className="font-medium mb-3 flex items-center text-gray-900 dark:text-white">
          <FaDatabase className="mr-2 text-blue-500" />
          Library Coverage
        </h6>
        <ul className="text-sm text-gray-600 dark:text-gray-300 space-y-1">
          <li><strong>Google Scholar:</strong> Broad academic coverage</li>
          <li><strong>IEEE Xplore:</strong> Engineering and technology</li>
          <li><strong>ACM:</strong> Computer science and computing</li>
          <li><strong>ScienceDirect:</strong> Sciences and medicine</li>
          <li><strong>PubMed:</strong> Life sciences and biomedicine</li>
        </ul>
      </div>
    </div>
  </div>
);

const PaperCard = ({ paper, onSave, onSelect, isSelected, isSaving }) => {
  const { user } = useAuth();

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-lg hover:shadow-xl transition-all duration-200 search-result-card">
      <div className="flex items-start space-x-3 mb-4">
        <input
          type="checkbox"
          checked={isSelected}
          onChange={onSelect}
          className="mt-1 w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
        />
        <div className="flex-1">
          <h5 className="font-semibold text-gray-900 dark:text-white mb-2 leading-tight">
            {paper.title}
          </h5>
          
          {paper.authors && paper.authors.length > 0 && (
            <p className="text-gray-600 dark:text-gray-400 text-sm mb-2 flex items-center">
              <FaUser className="mr-1 text-xs" />
              {paper.authors.join(', ')}
            </p>
          )}
          
          {paper.abstract && (
            <p className="text-gray-700 dark:text-gray-300 text-sm mb-3">
              {paper.abstract.length > 200 
                ? `${paper.abstract.substring(0, 200)}...` 
                : paper.abstract
              }
            </p>
          )}
          
          <div className="flex flex-wrap items-center gap-4 text-sm text-gray-500 dark:text-gray-400 mb-3">
            {paper.year && (
              <span className="flex items-center">
                <FaCalendar className="mr-1" />
                {paper.year}
              </span>
            )}
            <span className="bg-blue-100 dark:bg-blue-900 text-blue-800 dark:text-blue-200 px-2 py-1 rounded text-xs">
              {paper.source}
            </span>
          </div>
          
          {paper.journal && (
            <div className="text-sm text-gray-600 dark:text-gray-400 mb-3 flex items-center">
              <FaJournalWhills className="mr-1" />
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
          
          <div className="flex justify-between items-center">
            <div className="flex-1" />
            {user && (
              <button
                onClick={() => onSave(paper)}
                disabled={isSaving}
                className={`flex items-center px-3 py-2 text-sm font-medium rounded-md transition-colors ${
                  isSaving
                    ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                    : paper.inLibrary
                    ? 'bg-green-100 text-green-800 border border-green-300'
                    : 'bg-blue-100 text-blue-800 border border-blue-300 hover:bg-blue-200'
                }`}
              >
                {isSaving ? (
                  <FaSpinner className="mr-1 animate-spin" />
                ) : paper.inLibrary ? (
                  <FaCheck className="mr-1" />
                ) : (
                  <FaBookmark className="mr-1" />
                )}
                {isSaving ? 'Saving...' : paper.inLibrary ? 'Saved' : 'Save to Library'}
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

const Search = () => {
  const [query, setQuery] = useState('');
  const [selectedLibraries, setSelectedLibraries] = useState([]);
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selectedPapers, setSelectedPapers] = useState(new Set());
  const [selectAll, setSelectAll] = useState(false);
  const [savingPapers, setSavingPapers] = useState(new Set());
  const [categoryModal, setCategoryModal] = useState({
    isOpen: false,
    paperIds: [],
    savedPapers: []
  });
  
  const { user } = useAuth();
  const { showSuccess, showError, showInfo, showWarning } = useAlerts();

  const libraries = {
    'google_scholar': 'Google Scholar',
    'ieee_xplore': 'IEEE Xplore',
    'acm': 'ACM Digital Library',
    'sciencedirect': 'ScienceDirect',
    'pubmed': 'PubMed',
    'arxiv': 'ArXiv'
  };

  const handleSearch = async (e) => {
    e.preventDefault();
    
    if (!query.trim()) {
      showError('Please enter search keywords');
      return;
    }
    
    if (selectedLibraries.length === 0) {
      showError('Please select at least one library to search');
      return;
    }

    setLoading(true);
    try {
      const result = await apiService.searchPapers(query, selectedLibraries);
      
      if (result.success) {
        setResults(result.results || []);
        showSuccess(`Found ${result.results?.length || 0} papers matching your search`);
      } else {
        showError(result.error || 'Search failed. Please try again.');
      }
    } catch (error) {
      showError('Search failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const selectAllLibraries = () => {
    setSelectedLibraries(Object.keys(libraries));
  };

  const handleLibraryChange = (libraryId) => {
    setSelectedLibraries(prev => 
      prev.includes(libraryId)
        ? prev.filter(id => id !== libraryId)
        : [...prev, libraryId]
    );
  };

  const handleSelectAll = () => {
    if (selectAll) {
      setSelectedPapers(new Set());
    } else {
      setSelectedPapers(new Set(results.map(paper => paper.id)));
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
    setSelectAll(newSelected.size === results.length);
  };

  const handleSavePaper = async (paper) => {
    if (!user) {
      showError('Please log in to save papers');
      return;
    }

    setSavingPapers(prev => new Set(prev).add(paper.id));
    
    try {
      const result = await apiService.savePaperToLibrary(paper);
      
      if (result.success) {
        // Update paper in results
        setResults(prev => prev.map(p => 
          p.id === paper.id ? { ...p, inLibrary: true } : p
        ));
        showSuccess(`"${paper.title.substring(0, 50)}..." saved to library`);
        
        // Show category assignment modal
        setCategoryModal({
          isOpen: true,
          paperIds: [paper.id],
          savedPapers: [paper]
        });
      } else {
        showError(result.error || 'Failed to save paper. Please try again.');
      }
    } catch (error) {
      showError('Failed to save paper. Please try again.');
    } finally {
      setSavingPapers(prev => {
        const newSet = new Set(prev);
        newSet.delete(paper.id);
        return newSet;
      });
    }
  };

  const handleAddSelectedToLibrary = async () => {
    if (selectedPapers.size === 0) {
      showWarning('Please select papers to add to library');
      return;
    }

    const selectedPaperObjects = results.filter(paper => selectedPapers.has(paper.id));
    
    try {
      // Convert papers to JSON strings as expected by Flask
      const papersToSave = selectedPaperObjects.map(paper => JSON.stringify(paper));
      const result = await apiService.addPapersToLibrary(papersToSave);
      
      if (result.success) {
        // Update papers in results
        setResults(prev => prev.map(paper => 
          selectedPapers.has(paper.id) ? { ...paper, inLibrary: true } : paper
        ));
        
        showSuccess(`Added ${selectedPaperObjects.length} papers to library`);
        
        // Show category assignment modal
        setCategoryModal({
          isOpen: true,
          paperIds: Array.from(selectedPapers),
          savedPapers: selectedPaperObjects
        });
        
        setSelectedPapers(new Set());
        setSelectAll(false);
      } else {
        showError(result.error || 'Failed to add papers to library');
      }
    } catch (error) {
      showError('Failed to add papers to library');
    }
  };

  const handleRemoveDuplicates = async () => {
    if (results.length === 0) {
      showInfo('No papers to check for duplicates');
      return;
    }

    showInfo('🔍 Analyzing papers for duplicates...');
    
    try {
      // Use real duplicate detection for search results
      const result = await apiService.detectDuplicates({
        papers: results.map(paper => ({
          title: paper.title,
          authors: paper.authors || [],
          abstract: paper.abstract || '',
          doi: paper.doi || '',
          year: paper.year
        }))
      });
      
      if (result.success) {
        const duplicateGroups = result.data.duplicate_groups || [];
        let totalDuplicates = 0;
        let duplicateIds = new Set();
        
        // Identify duplicate papers to remove (keep first in each group)
        duplicateGroups.forEach(group => {
          if (group.length > 1) {
            // Mark all but the first paper as duplicates
            for (let i = 1; i < group.length; i++) {
              const duplicateTitle = group[i].title;
              const duplicateIndex = results.findIndex(r => r.title === duplicateTitle);
              if (duplicateIndex !== -1) {
                duplicateIds.add(duplicateIndex);
                totalDuplicates++;
              }
            }
          }
        });
        
        if (totalDuplicates === 0) {
          showSuccess('✅ No duplicate papers found. All papers appear to be unique.');
        } else {
          // Remove duplicates from results
          const newResults = results.filter((_, index) => !duplicateIds.has(index));
          setResults(newResults);
          showSuccess(`🗑️ Removed ${totalDuplicates} duplicate paper(s). ${newResults.length} unique papers remain.`);
        }
      } else {
        showError(result.error || 'Failed to detect duplicates');
      }
    } catch (error) {
      showError('Error checking for duplicates');
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-lg">
        <h1 className="text-3xl font-bold mb-2 flex items-center text-gray-900 dark:text-white">
          <FaSearch className="mr-3 text-blue-500" />
          Search Research Papers
        </h1>
        <p className="text-gray-600 dark:text-gray-300">
          Search for research papers across multiple digital libraries
        </p>
      </div>

      {/* Search Form */}
      <div className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-lg">
        <h5 className="text-lg font-semibold mb-4 flex items-center text-gray-900 dark:text-white">
          <FaFilter className="mr-2 text-blue-500" />
          Search Parameters
        </h5>
        
        <form onSubmit={handleSearch}>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
            <div className="md:col-span-2">
              <label htmlFor="query" className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                Search Keywords *
              </label>
              <input
                type="text"
                id="query"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Enter keywords (e.g., machine learning, neural networks)"
                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-700 dark:text-white"
                required
              />
              <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
                Use specific keywords related to your research topic
              </p>
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                Digital Libraries *
              </label>
              <div className="border border-gray-300 dark:border-gray-600 rounded-md p-3 max-h-48 overflow-y-auto bg-white dark:bg-gray-700">
                {Object.entries(libraries).map(([id, name]) => (
                  <div key={id} className="flex items-center mb-2 last:mb-0">
                    <input
                      type="checkbox"
                      id={id}
                      checked={selectedLibraries.includes(id)}
                      onChange={() => handleLibraryChange(id)}
                      className="w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
                    />
                    <label htmlFor={id} className="ml-2 text-sm text-gray-900 dark:text-white">
                      {name}
                    </label>
                  </div>
                ))}
              </div>
              <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
                Select at least one library to search
              </p>
            </div>
          </div>
          
          <div className="flex flex-wrap gap-3">
            <button
              type="submit"
              disabled={loading}
              className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed font-medium"
            >
              {loading ? <FaSpinner className="mr-2 animate-spin" /> : <FaSearch className="mr-2" />}
              {loading ? 'Searching...' : 'Search Papers'}
            </button>
            
            <button
              type="button"
              onClick={selectAllLibraries}
              className="flex items-center px-4 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700 font-medium"
            >
              <FaCheckDouble className="mr-2" />
              Select All Libraries
            </button>
          </div>
        </form>
      </div>

      {/* Search Results */}
      {results.length > 0 && (
        <div className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-lg">
          <div className="flex justify-between items-center mb-6">
            <h5 className="text-lg font-semibold flex items-center text-gray-900 dark:text-white">
              <FaSearch className="mr-2 text-blue-500" />
              Search Results ({results.length} papers found)
            </h5>
            <div className="flex gap-3">
              <button
                onClick={handleRemoveDuplicates}
                className="flex items-center px-3 py-2 bg-yellow-600 text-white text-sm rounded-md hover:bg-yellow-700"
              >
                <FaCopy className="mr-1" />
                Remove Duplicates
              </button>
              <button
                onClick={handleAddSelectedToLibrary}
                className="flex items-center px-3 py-2 bg-green-600 text-white text-sm rounded-md hover:bg-green-700"
              >
                <FaPlus className="mr-1" />
                Add Selected to Library
              </button>
            </div>
          </div>

          <div className="mb-4">
            <label className="flex items-center">
              <input
                type="checkbox"
                checked={selectAll}
                onChange={handleSelectAll}
                className="w-4 h-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
              />
              <span className="ml-2 font-medium text-gray-900 dark:text-white">Select All Results</span>
            </label>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {results.map((paper) => (
              <PaperCard
                key={paper.id}
                paper={paper}
                onSave={handleSavePaper}
                onSelect={() => handlePaperSelect(paper.id)}
                isSelected={selectedPapers.has(paper.id)}
                isSaving={savingPapers.has(paper.id)}
              />
            ))}
          </div>

          <div className="text-center mt-6 space-x-4">
            <button
              onClick={handleAddSelectedToLibrary}
              className="inline-flex items-center px-6 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 font-medium"
            >
              <FaPlus className="mr-2" />
              Add Selected Papers to Library
            </button>
            <button
              onClick={() => {
                const selectedPaperObjects = results.filter(paper => selectedPapers.has(paper.id));
                if (selectedPaperObjects.length === 0) {
                  showWarning('Please select papers to remove');
                  return;
                }
                const newResults = results.filter(paper => !selectedPapers.has(paper.id));
                setResults(newResults);
                setSelectedPapers(new Set());
                setSelectAll(false);
                showSuccess(`Removed ${selectedPaperObjects.length} papers from results`);
              }}
              className="inline-flex items-center px-6 py-2 bg-red-600 text-white rounded-md hover:bg-red-700 font-medium"
            >
              <FaTrash className="mr-2" />
              Remove Selected from Results
            </button>
          </div>
        </div>
      )}

      {/* Search Tips */}
      <SearchTips />
      
      {/* Category Assignment Modal */}
      <CategoryModal
        isOpen={categoryModal.isOpen}
        onClose={() => setCategoryModal({ isOpen: false, paperIds: [], savedPapers: [] })}
        paperIds={categoryModal.paperIds}
        onCategoryUpdated={(categoryId, updatedPaperIds) => {
          const paperTitles = categoryModal.savedPapers
            .filter(paper => updatedPaperIds.includes(paper.id))
            .map(paper => paper.title.substring(0, 30) + '...')
            .join(', ');
          
          if (updatedPaperIds.length === 1) {
            showSuccess(`Paper categorized successfully`);
          } else {
            showSuccess(`${updatedPaperIds.length} papers categorized successfully`);
          }
        }}
      />
    </div>
  );
};

export default Search;

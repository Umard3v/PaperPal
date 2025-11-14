import React, { useState, useCallback } from 'react';
import { 
  FaUpload, 
  FaFilePdf, 
  FaCloudUploadAlt, 
  FaFolderOpen, 
  FaTrash,
  FaCheck,
  FaSpinner,
  FaTimes,
  FaTag
} from 'react-icons/fa';
import { useAlerts } from '../context/AlertContext';
import apiService from '../services/api';
import CategoryModal from '../components/CategoryModal';

const FilePreviewItem = ({ file, onRemove, isValid, uploadProgress, uploadStatus }) => {
  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  return (
    <div className={`flex items-center justify-between p-4 border rounded-lg ${
      !isValid ? 'border-red-300 bg-red-50 dark:bg-red-900' : 
      uploadStatus === 'success' ? 'border-green-300 bg-green-50 dark:bg-green-900' :
      uploadStatus === 'error' ? 'border-red-300 bg-red-50 dark:bg-red-900' :
      'border-gray-300 bg-white dark:bg-gray-800'
    }`}>
      <div className="flex items-center space-x-3">
        <FaFilePdf className={`text-2xl ${
          !isValid ? 'text-red-500' :
          uploadStatus === 'success' ? 'text-green-500' :
          uploadStatus === 'error' ? 'text-red-500' :
          'text-red-600'
        }`} />
        <div>
          <p className="font-medium text-gray-900 dark:text-white">{file.name}</p>
          <p className="text-sm text-gray-500">{formatFileSize(file.size)}</p>
          {uploadProgress > 0 && uploadProgress < 100 && (
            <div className="mt-2">
              <div className="w-32 bg-gray-200 rounded-full h-2">
                <div 
                  className="bg-blue-600 h-2 rounded-full transition-all duration-300" 
                  style={{ width: `${uploadProgress}%` }}
                ></div>
              </div>
              <p className="text-xs text-gray-500 mt-1">{uploadProgress}%</p>
            </div>
          )}
        </div>
      </div>
      <div className="flex items-center space-x-2">
        {uploadStatus === 'uploading' ? (
          <FaSpinner className="animate-spin text-blue-500" />
        ) : uploadStatus === 'success' ? (
          <FaCheck className="text-green-500" />
        ) : uploadStatus === 'error' ? (
          <FaTimes className="text-red-500" />
        ) : (
          <span className={`px-2 py-1 text-xs rounded ${
            isValid 
              ? 'bg-green-100 text-green-800' 
              : 'bg-red-100 text-red-800'
          }`}>
            {isValid ? 'Ready' : 'Invalid'}
          </span>
        )}
        {uploadStatus !== 'uploading' && (
          <button
            onClick={onRemove}
            className="p-1 text-red-500 hover:text-red-700 hover:bg-red-100 rounded"
          >
            <FaTrash />
          </button>
        )}
      </div>
    </div>
  );
};

const Upload = () => {
  const [files, setFiles] = useState([]);
  const [dragOver, setDragOver] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState({});
  const [uploadStatus, setUploadStatus] = useState({});
  const [extractedPaperData, setExtractedPaperData] = useState(null);
  const [categories, setCategories] = useState([]);
  const [editingData, setEditingData] = useState({});
  const [categoryModal, setCategoryModal] = useState({
    isOpen: false,
    paperId: null,
    savedPaper: null
  });
  
  const { showSuccess, showError, showWarning } = useAlerts();

  const validateFile = (file) => {
    const maxSize = 16 * 1024 * 1024; // 16MB
    const allowedTypes = ['application/pdf'];
    
    return {
      isValid: file.size <= maxSize && (allowedTypes.includes(file.type) || file.name.toLowerCase().endsWith('.pdf')),
      error: file.size > maxSize ? 'File too large (max 16MB)' : 
             (!allowedTypes.includes(file.type) && !file.name.toLowerCase().endsWith('.pdf')) ? 'Not a valid PDF file' : null
    };
  };

  const handleFiles = useCallback((newFiles) => {
    const fileArray = Array.from(newFiles);
    const validatedFiles = fileArray.map(file => ({
      file,
      id: Date.now() + Math.random(),
      ...validateFile(file)
    }));

    setFiles(prev => [...prev, ...validatedFiles]);
    
    // Show validation warnings
    const invalidFiles = validatedFiles.filter(f => !f.isValid);
    if (invalidFiles.length > 0) {
      showWarning(`${invalidFiles.length} file(s) are invalid and won't be uploaded`);
    }
  }, [showWarning]);

  const handleDrop = useCallback((e) => {
    e.preventDefault();
    setDragOver(false);
    
    const droppedFiles = e.dataTransfer.files;
    handleFiles(droppedFiles);
  }, [handleFiles]);

  const handleDragOver = useCallback((e) => {
    e.preventDefault();
    setDragOver(true);
  }, []);

  const handleDragLeave = useCallback((e) => {
    e.preventDefault();
    setDragOver(false);
  }, []);

  const handleFileInput = (e) => {
    handleFiles(e.target.files);
  };

  const removeFile = (id) => {
    setFiles(prev => prev.filter(f => f.id !== id));
    setUploadProgress(prev => {
      const newProgress = { ...prev };
      delete newProgress[id];
      return newProgress;
    });
    setUploadStatus(prev => {
      const newStatus = { ...prev };
      delete newStatus[id];
      return newStatus;
    });
  };

  const uploadFile = async (fileData) => {
    // Simulate progress updates
    const progressInterval = setInterval(() => {
      setUploadProgress(prev => {
        const current = prev[fileData.id] || 0;
        const next = Math.min(current + Math.random() * 20, 90);
        return { ...prev, [fileData.id]: Math.round(next) };
      });
    }, 200);

    try {
      console.log('Starting PDF upload for file:', fileData.file.name);
      const result = await apiService.uploadPDF(fileData.file);
      
      console.log('Upload API response:', result);
      
      clearInterval(progressInterval);
      setUploadProgress(prev => ({ ...prev, [fileData.id]: 100 }));
      
      if (result.success && result.data) {
        console.log('Upload successful, paper data:', result.data.paper_data);
        // If we have extracted paper data, show the editing form
        if (result.data.paper_data) {
          console.log('Setting extracted paper data');
          setExtractedPaperData(result.data.paper_data);
          setEditingData(result.data.paper_data);
        } else {
          console.log('No paper_data in response');
        }
        return result;
      } else {
        console.error('Upload failed with result:', result);
        throw new Error(result.error || 'Upload failed');
      }
    } catch (error) {
      console.error('Upload error:', error);
      clearInterval(progressInterval);
      throw error;
    }
  };

  const handleUpload = async () => {
    const validFiles = files.filter(f => f.isValid);
    
    if (validFiles.length === 0) {
      showError('No valid files to upload');
      return;
    }

    setUploading(true);
    
    // Set all files to uploading status
    const uploadingStatus = {};
    validFiles.forEach(f => {
      uploadingStatus[f.id] = 'uploading';
    });
    setUploadStatus(uploadingStatus);

    try {
      const uploadPromises = validFiles.map(async (fileData) => {
        try {
          await uploadFile(fileData);
          setUploadStatus(prev => ({
            ...prev,
            [fileData.id]: 'success'
          }));
          return { success: true, file: fileData };
        } catch (error) {
          setUploadStatus(prev => ({
            ...prev,
            [fileData.id]: 'error'
          }));
          return { success: false, file: fileData, error };
        }
      });

      const results = await Promise.all(uploadPromises);
      const successCount = results.filter(r => r.success).length;
      const failCount = results.filter(r => !r.success).length;

      if (successCount > 0) {
        showSuccess(`Successfully uploaded ${successCount} file(s)`);
      }
      if (failCount > 0) {
        showError(`Failed to upload ${failCount} file(s)`);
      }

      // Remove successfully uploaded files after a delay
      setTimeout(() => {
        setFiles(prev => prev.filter(f => 
          !results.find(r => r.success && r.file.id === f.id)
        ));
      }, 2000);

    } catch (error) {
      showError('Upload failed. Please try again.');
    } finally {
      setUploading(false);
    }
  };

  const clearAll = () => {
    setFiles([]);
    setUploadProgress({});
    setUploadStatus({});
    setExtractedPaperData(null);
    setEditingData({});
  };

  const handleEditChange = (field, value) => {
    setEditingData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const savePaperToLibrary = async () => {
    try {
      const result = await apiService.saveUploadedPaper(editingData);
      if (result.success) {
        showSuccess('Paper successfully saved to your library!');
        
        // Show category assignment modal
        setCategoryModal({
          isOpen: true,
          paperId: result.data.paper_id || result.data.id,
          savedPaper: editingData
        });
        
        setExtractedPaperData(null);
        setEditingData({});
        setFiles([]);
      } else {
        showError(result.error || 'Failed to save paper');
      }
    } catch (error) {
      showError('Error saving paper to library');
    }
  };

  const uploadAnotherFile = () => {
    setExtractedPaperData(null);
    setEditingData({});
    setFiles([]);
    setUploadProgress({});
    setUploadStatus({});
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-lg">
        <h1 className="text-3xl font-bold mb-2 flex items-center text-gray-900 dark:text-white">
          <FaUpload className="mr-3 text-green-500" />
          Upload PDF Files
        </h1>
        <p className="text-gray-600 dark:text-gray-300">
          Upload research paper PDFs for automatic text extraction and analysis
        </p>
      </div>

      {/* Upload Area */}
      <div className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-lg">
        <div
          onDrop={handleDrop}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          className={`file-drop-zone cursor-pointer transition-all duration-300 ${
            dragOver ? 'dragover border-green-500 bg-green-50 dark:bg-green-900' : ''
          }`}
          onClick={() => document.getElementById('fileInput').click()}
        >
          <FaCloudUploadAlt className="text-6xl text-gray-400 mb-4 mx-auto" />
          <h3 className="text-xl font-semibold mb-2 text-gray-900 dark:text-white">
            Drag & Drop PDF Files Here
          </h3>
          <p className="text-gray-600 dark:text-gray-300 mb-4">
            Or click to browse files
          </p>
          <button
            type="button"
            className="inline-flex items-center px-4 py-2 border border-blue-500 text-blue-600 rounded-md hover:bg-blue-50 dark:hover:bg-blue-900 transition-colors"
          >
            <FaFolderOpen className="mr-2" />
            Browse Files
          </button>
          <input
            id="fileInput"
            type="file"
            multiple
            accept=".pdf,application/pdf"
            onChange={handleFileInput}
            className="hidden"
          />
        </div>

        {/* Upload Guidelines */}
        <div className="mt-4 grid grid-cols-1 md:grid-cols-3 gap-4 text-sm text-gray-500 dark:text-gray-400">
          <div className="text-center">
            <FaFilePdf className="mx-auto mb-2 text-red-500" />
            <p><strong>PDF Only</strong><br />Supported file format</p>
          </div>
          <div className="text-center">
            <FaUpload className="mx-auto mb-2 text-blue-500" />
            <p><strong>Max 16MB</strong><br />Per file size limit</p>
          </div>
          <div className="text-center">
            <FaCloudUploadAlt className="mx-auto mb-2 text-green-500" />
            <p><strong>Auto Extract</strong><br />Text and metadata</p>
          </div>
        </div>
      </div>

      {/* File List */}
      {files.length > 0 && (
        <div className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-lg">
          <div className="flex justify-between items-center mb-4">
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
              Selected Files ({files.length})
            </h3>
            <div className="space-x-3">
              <button
                onClick={clearAll}
                className="px-3 py-2 text-sm text-gray-600 hover:text-gray-800 border border-gray-300 rounded-md hover:bg-gray-50"
              >
                <FaTrash className="inline mr-1" />
                Clear All
              </button>
              <button
                onClick={handleUpload}
                disabled={uploading || files.filter(f => f.isValid).length === 0}
                className="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {uploading ? (
                  <>
                    <FaSpinner className="inline mr-2 animate-spin" />
                    Uploading...
                  </>
                ) : (
                  <>
                    <FaUpload className="inline mr-2" />
                    Upload Files
                  </>
                )}
              </button>
            </div>
          </div>

          <div className="space-y-3">
            {files.map((fileData) => (
              <FilePreviewItem
                key={fileData.id}
                file={fileData.file}
                isValid={fileData.isValid}
                onRemove={() => removeFile(fileData.id)}
                uploadProgress={uploadProgress[fileData.id] || 0}
                uploadStatus={uploadStatus[fileData.id]}
              />
            ))}
          </div>

          {files.filter(f => f.isValid).length > 0 && (
            <div className="mt-4 p-4 bg-blue-50 dark:bg-blue-900 rounded-lg">
              <p className="text-sm text-blue-800 dark:text-blue-200">
                <strong>What happens after upload:</strong>
              </p>
              <ul className="text-sm text-blue-700 dark:text-blue-300 mt-2 space-y-1">
                <li>• Text extraction from PDF content</li>
                <li>• Automatic title and abstract detection</li>
                <li>• Keyword and metadata extraction</li>
                <li>• Addition to your research library</li>
              </ul>
            </div>
          )}
        </div>
      )}

      {/* Extracted Paper Data Form */}
      {extractedPaperData && (
        <div className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-lg">
          <h3 className="text-lg font-semibold mb-4 text-gray-900 dark:text-white">
            Review and Edit Extracted Information
          </h3>
          <p className="text-gray-600 dark:text-gray-300 mb-6">
            Please review the automatically extracted information and make any necessary edits before saving to your library.
          </p>
          
          <div className="space-y-6">
            {/* Title Field */}
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                Title *
              </label>
              <input
                type="text"
                value={editingData.title || ''}
                onChange={(e) => handleEditChange('title', e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-700 dark:text-white"
                placeholder="Enter paper title"
              />
            </div>

            {/* Authors Field */}
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                Authors
              </label>
              <input
                type="text"
                value={Array.isArray(editingData.authors) ? editingData.authors.join(', ') : (editingData.authors || '')}
                onChange={(e) => handleEditChange('authors', e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-700 dark:text-white"
                placeholder="Separate multiple authors with commas"
              />
              <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">Separate multiple authors with commas</p>
            </div>

            {/* Abstract Field */}
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                Abstract
              </label>
              <textarea
                rows={4}
                value={editingData.abstract || ''}
                onChange={(e) => handleEditChange('abstract', e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-700 dark:text-white"
                placeholder="Enter paper abstract"
              />
            </div>

            {/* Methodology Field */}
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                Methodology
              </label>
              <textarea
                rows={4}
                value={editingData.methodology || ''}
                onChange={(e) => handleEditChange('methodology', e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-700 dark:text-white"
                placeholder="Enter methodology section"
              />
            </div>

            {/* Conclusion Field */}
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                Conclusion
              </label>
              <textarea
                rows={4}
                value={editingData.conclusion || ''}
                onChange={(e) => handleEditChange('conclusion', e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-700 dark:text-white"
                placeholder="Enter conclusion section"
              />
            </div>

            {/* Keywords Field */}
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                Keywords
              </label>
              <input
                type="text"
                value={Array.isArray(editingData.keywords) ? editingData.keywords.join(', ') : (editingData.keywords || '')}
                onChange={(e) => handleEditChange('keywords', e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-700 dark:text-white"
                placeholder="Separate keywords with commas"
              />
              <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">Separate keywords with commas</p>
            </div>

            {/* Action Buttons */}
            <div className="flex space-x-4">
              <button
                onClick={savePaperToLibrary}
                className="flex items-center px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 focus:ring-2 focus:ring-green-500"
              >
                <FaCheck className="mr-2" />
                Save to My Library
              </button>
              <button
                onClick={uploadAnotherFile}
                className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 focus:ring-2 focus:ring-blue-500"
              >
                <FaUpload className="mr-2" />
                Upload Another PDF
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Features Section */}
      <div className="bg-white dark:bg-gray-800 rounded-lg p-6 shadow-lg">
        <h3 className="text-lg font-semibold mb-4 text-gray-900 dark:text-white">
          PDF Processing Features
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <h4 className="font-medium mb-2 text-gray-900 dark:text-white">Automatic Extraction</h4>
            <ul className="text-sm text-gray-600 dark:text-gray-300 space-y-1">
              <li>• Paper title and subtitle</li>
              <li>• Author names and affiliations</li>
              <li>• Abstract and keywords</li>
              <li>• Publication information</li>
            </ul>
          </div>
          <div>
            <h4 className="font-medium mb-2 text-gray-900 dark:text-white">Smart Organization</h4>
            <ul className="text-sm text-gray-600 dark:text-gray-300 space-y-1">
              <li>• Automatic categorization</li>
              <li>• Duplicate detection</li>
              <li>• Searchable content indexing</li>
              <li>• Metadata enrichment</li>
            </ul>
          </div>
        </div>
      </div>
      
      {/* Category Assignment Modal */}
      <CategoryModal
        isOpen={categoryModal.isOpen}
        onClose={() => setCategoryModal({ isOpen: false, paperId: null, savedPaper: null })}
        paperId={categoryModal.paperId}
        onCategoryUpdated={(categoryId, updatedPaperIds) => {
          showSuccess('Paper categorized successfully!');
        }}
      />
    </div>
  );
};

export default Upload;

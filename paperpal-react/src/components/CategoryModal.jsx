import React, { useState, useEffect } from 'react';
import {
  FaTags,
  FaTimes,
  FaPlus,
  FaCheck,
  FaSave,
  FaTrash,
  FaEdit,
  FaPalette,
  FaSpinner
} from 'react-icons/fa';
import { useAlerts } from '../context/AlertContext';
import apiService from '../services/api';

const CategoryModal = ({ 
  isOpen, 
  onClose, 
  paperId = null, 
  paperIds = [], 
  currentCategory = null,
  onCategoryUpdated 
}) => {
  const [categories, setCategories] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('');
  const [newCategoryName, setNewCategoryName] = useState('');
  const [newCategoryColor, setNewCategoryColor] = useState('#3B82F6');
  const [newCategoryDescription, setNewCategoryDescription] = useState('');
  const [isCreatingCategory, setIsCreatingCategory] = useState(false);
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  
  const { showSuccess, showError } = useAlerts();
  
  const colorOptions = [
    '#3B82F6', // Blue
    '#10B981', // Green
    '#F59E0B', // Yellow
    '#EF4444', // Red
    '#8B5CF6', // Purple
    '#06B6D4', // Cyan
    '#F97316', // Orange
    '#84CC16', // Lime
    '#EC4899', // Pink
    '#6B7280'  // Gray
  ];

  useEffect(() => {
    if (isOpen) {
      loadCategories();
      if (currentCategory) {
        // Ensure currentCategory is the right type (number or empty string)
        setSelectedCategory(typeof currentCategory === 'string' && currentCategory !== '' ? parseInt(currentCategory) : currentCategory);
      }
    }
  }, [isOpen, currentCategory]);

  const loadCategories = async () => {
    setLoading(true);
    try {
      const result = await apiService.getCategories();
      if (result.success) {
        setCategories(result.categories || []);
      } else {
        showError('Failed to load categories');
      }
    } catch (error) {
      showError('Error loading categories');
    } finally {
      setLoading(false);
    }
  };

  const handleCreateCategory = async () => {
    if (!newCategoryName.trim()) {
      showError('Please enter a category name');
      return;
    }

    try {
      const categoryData = {
        name: newCategoryName.trim(),
        description: newCategoryDescription.trim(),
        color: newCategoryColor
      };

      const result = await apiService.createCategory(categoryData);
      if (result.success) {
        showSuccess(`Category "${newCategoryName}" created successfully`);
        setCategories(prev => [...prev, result.category]);
        setSelectedCategory(result.category.id);
        setNewCategoryName('');
        setNewCategoryDescription('');
        setNewCategoryColor('#3B82F6');
        setIsCreatingCategory(false);
      } else {
        showError(result.error || 'Failed to create category');
      }
    } catch (error) {
      showError('Error creating category');
    }
  };

  const handleAssignCategory = async () => {
    if (!selectedCategory && selectedCategory !== '' && !isCreatingCategory) {
      showError('Please select a category or create a new one');
      return;
    }

    setSaving(true);
    try {
      const targetPaperIds = paperIds.length > 0 ? paperIds : [paperId];
      const result = await apiService.assignCategory({
        paperIds: targetPaperIds,
        categoryId: selectedCategory === '' ? null : selectedCategory
      });

      if (result.success) {
        const paperCount = targetPaperIds.length;
        showSuccess(
          paperCount === 1 
            ? 'Paper category updated successfully'
            : `${paperCount} papers categorized successfully`
        );
        if (onCategoryUpdated) {
          onCategoryUpdated(selectedCategory, targetPaperIds);
        }
        onClose();
      } else {
        showError(result.error || 'Failed to assign category');
      }
    } catch (error) {
      showError('Error assigning category');
    } finally {
      setSaving(false);
    }
  };

  const handleDeleteCategory = async (categoryId) => {
    if (!confirm('Are you sure you want to delete this category? Papers with this category will become uncategorized.')) {
      return;
    }

    try {
      const result = await apiService.deleteCategory(categoryId);
      if (result.success) {
        showSuccess('Category deleted successfully');
        setCategories(prev => prev.filter(cat => cat.id !== categoryId));
        if (selectedCategory === categoryId) {
          setSelectedCategory('');
        }
      } else {
        showError(result.error || 'Failed to delete category');
      }
    } catch (error) {
      showError('Error deleting category');
    }
  };

  if (!isOpen) return null;

  const isBulkOperation = paperIds.length > 1;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow-xl max-w-2xl w-full mx-4 max-h-[90vh] overflow-y-auto">
        <div className="p-6 border-b border-gray-200 dark:border-gray-700">
          <div className="flex items-center justify-between">
            <h3 className="text-xl font-semibold text-gray-900 dark:text-white flex items-center">
              <FaTags className="mr-3 text-blue-500" />
              {isBulkOperation 
                ? `Categorize ${paperIds.length} Papers` 
                : 'Categorize Paper'
              }
            </h3>
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600 transition-colors"
            >
              <FaTimes className="text-xl" />
            </button>
          </div>
        </div>

        <div className="p-6 space-y-6">
          {loading ? (
            <div className="flex justify-center items-center py-8">
              <FaSpinner className="animate-spin text-2xl text-blue-500" />
            </div>
          ) : (
            <>
              {/* Existing Categories */}
              <div>
                <h4 className="text-lg font-medium mb-4 text-gray-900 dark:text-white">
                  Select Category
                </h4>
                <div className="space-y-2 max-h-60 overflow-y-auto">
                  <label className="flex items-center p-3 border border-gray-200 dark:border-gray-600 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer">
                    <input
                      type="radio"
                      name="category"
                      value=""
                      checked={selectedCategory === '' || selectedCategory === null}
                      onChange={(e) => setSelectedCategory('')}
                      className="w-4 h-4 text-blue-600 border-gray-300 focus:ring-blue-500"
                    />
                    <span className="ml-3 text-gray-900 dark:text-white">
                      <span className="bg-gray-100 dark:bg-gray-700 px-2 py-1 rounded text-sm">
                        Uncategorized
                      </span>
                    </span>
                  </label>
                  
                  {categories.map((category) => (
                    <label
                      key={category.id}
                      className="flex items-center justify-between p-3 border border-gray-200 dark:border-gray-600 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer"
                    >
                      <div className="flex items-center">
                        <input
                          type="radio"
                          name="category"
                          value={category.id}
                          checked={selectedCategory == category.id}
                          onChange={(e) => setSelectedCategory(parseInt(e.target.value))}
                          className="w-4 h-4 text-blue-600 border-gray-300 focus:ring-blue-500"
                        />
                        <div className="ml-3">
                          <div className="flex items-center">
                            <div
                              className="w-4 h-4 rounded-full mr-2"
                              style={{ backgroundColor: category.color || '#3B82F6' }}
                            />
                            <span className="font-medium text-gray-900 dark:text-white">
                              {category.name}
                            </span>
                          </div>
                          {category.description && (
                            <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
                              {category.description}
                            </p>
                          )}
                        </div>
                      </div>
                      <button
                        onClick={(e) => {
                          e.preventDefault();
                          e.stopPropagation();
                          handleDeleteCategory(category.id);
                        }}
                        className="text-red-500 hover:text-red-700 p-1"
                        title="Delete category"
                      >
                        <FaTrash className="text-sm" />
                      </button>
                    </label>
                  ))}
                </div>
              </div>

              {/* Create New Category */}
              <div className="border-t border-gray-200 dark:border-gray-700 pt-6">
                <button
                  onClick={() => setIsCreatingCategory(!isCreatingCategory)}
                  className="flex items-center text-blue-600 hover:text-blue-700 font-medium mb-4"
                >
                  <FaPlus className="mr-2" />
                  Create New Category
                </button>

                {isCreatingCategory && (
                  <div className="space-y-4 p-4 bg-gray-50 dark:bg-gray-700 rounded-lg">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                        Category Name *
                      </label>
                      <input
                        type="text"
                        value={newCategoryName}
                        onChange={(e) => setNewCategoryName(e.target.value)}
                        placeholder="Enter category name"
                        className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-800 dark:text-white"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                        Description (Optional)
                      </label>
                      <input
                        type="text"
                        value={newCategoryDescription}
                        onChange={(e) => setNewCategoryDescription(e.target.value)}
                        placeholder="Brief description of this category"
                        className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-800 dark:text-white"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                        Color
                      </label>
                      <div className="flex flex-wrap gap-2">
                        {colorOptions.map((color) => (
                          <button
                            key={color}
                            onClick={() => setNewCategoryColor(color)}
                            className={`w-8 h-8 rounded-full border-2 ${
                              newCategoryColor === color
                                ? 'border-gray-900 dark:border-white'
                                : 'border-gray-300 dark:border-gray-600'
                            }`}
                            style={{ backgroundColor: color }}
                          />
                        ))}
                      </div>
                    </div>

                    <div className="flex gap-2">
                      <button
                        onClick={handleCreateCategory}
                        className="flex items-center px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700"
                      >
                        <FaCheck className="mr-2" />
                        Create Category
                      </button>
                      <button
                        onClick={() => setIsCreatingCategory(false)}
                        className="px-4 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700"
                      >
                        Cancel
                      </button>
                    </div>
                  </div>
                )}
              </div>
            </>
          )}
        </div>

        {/* Footer */}
        <div className="p-6 border-t border-gray-200 dark:border-gray-700 flex justify-end space-x-3">
          <button
            onClick={onClose}
            className="px-4 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700"
          >
            Cancel
          </button>
          <button
            onClick={handleAssignCategory}
            disabled={saving || (!selectedCategory && !isCreatingCategory)}
            className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {saving ? (
              <>
                <FaSpinner className="mr-2 animate-spin" />
                Saving...
              </>
            ) : (
              <>
                <FaSave className="mr-2" />
                {isBulkOperation ? `Categorize ${paperIds.length} Papers` : 'Save Category'}
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
};

export default CategoryModal;
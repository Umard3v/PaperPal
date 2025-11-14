import React, { useState, useEffect } from 'react';
import {
  FaTags,
  FaPlus,
  FaEdit,
  FaTrash,
  FaSave,
  FaTimes,
  FaPalette,
  FaSpinner,
  FaEye,
  FaCheck
} from 'react-icons/fa';
import { useAlerts } from '../context/AlertContext';
import apiService from '../services/api';

const CategoryManagement = ({ isOpen, onClose, onCategoryUpdated }) => {
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [newCategory, setNewCategory] = useState({
    name: '',
    description: '',
    color: '#3B82F6'
  });
  const [editData, setEditData] = useState({});
  const [isCreating, setIsCreating] = useState(false);
  
  const { showSuccess, showError } = useAlerts();
  
  const colorOptions = [
    { color: '#3B82F6', name: 'Blue' },
    { color: '#10B981', name: 'Green' },
    { color: '#F59E0B', name: 'Yellow' },
    { color: '#EF4444', name: 'Red' },
    { color: '#8B5CF6', name: 'Purple' },
    { color: '#06B6D4', name: 'Cyan' },
    { color: '#F97316', name: 'Orange' },
    { color: '#84CC16', name: 'Lime' },
    { color: '#EC4899', name: 'Pink' },
    { color: '#6B7280', name: 'Gray' }
  ];

  useEffect(() => {
    if (isOpen) {
      loadCategories();
    }
  }, [isOpen]);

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
    if (!newCategory.name.trim()) {
      showError('Please enter a category name');
      return;
    }

    try {
      const result = await apiService.createCategory(newCategory);
      if (result.success) {
        showSuccess(`Category "${newCategory.name}" created successfully`);
        setCategories(prev => [...prev, result.category]);
        setNewCategory({ name: '', description: '', color: '#3B82F6' });
        setIsCreating(false);
        if (onCategoryUpdated) onCategoryUpdated();
      } else {
        showError(result.error || 'Failed to create category');
      }
    } catch (error) {
      showError('Error creating category');
    }
  };

  const handleEditCategory = (category) => {
    setEditingId(category.id);
    setEditData({
      name: category.name,
      description: category.description || '',
      color: category.color || '#3B82F6'
    });
  };

  const handleSaveEdit = async (categoryId) => {
    if (!editData.name.trim()) {
      showError('Please enter a category name');
      return;
    }

    try {
      const result = await apiService.updateCategory(categoryId, editData);
      if (result.success) {
        showSuccess('Category updated successfully');
        setCategories(prev => prev.map(cat => 
          cat.id === categoryId ? result.category : cat
        ));
        setEditingId(null);
        setEditData({});
        if (onCategoryUpdated) onCategoryUpdated();
      } else {
        showError(result.error || 'Failed to update category');
      }
    } catch (error) {
      showError('Error updating category');
    }
  };

  const handleDeleteCategory = async (categoryId, categoryName) => {
    if (!confirm(`Are you sure you want to delete the category "${categoryName}"? Papers with this category will become uncategorized.`)) {
      return;
    }

    try {
      const result = await apiService.deleteCategory(categoryId);
      if (result.success) {
        showSuccess(`Category "${categoryName}" deleted successfully`);
        setCategories(prev => prev.filter(cat => cat.id !== categoryId));
        if (onCategoryUpdated) onCategoryUpdated();
      } else {
        showError(result.error || 'Failed to delete category');
      }
    } catch (error) {
      showError('Error deleting category');
    }
  };

  const cancelEdit = () => {
    setEditingId(null);
    setEditData({});
  };

  const cancelCreate = () => {
    setIsCreating(false);
    setNewCategory({ name: '', description: '', color: '#3B82F6' });
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow-xl max-w-4xl w-full mx-4 max-h-[90vh] overflow-hidden">
        <div className="p-6 border-b border-gray-200 dark:border-gray-700">
          <div className="flex items-center justify-between">
            <h3 className="text-2xl font-semibold text-gray-900 dark:text-white flex items-center">
              <FaTags className="mr-3 text-blue-500" />
              Category Management
            </h3>
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600 transition-colors"
            >
              <FaTimes className="text-xl" />
            </button>
          </div>
          <p className="text-gray-600 dark:text-gray-300 mt-2">
            Create and manage categories for organizing your research papers
          </p>
        </div>

        <div className="p-6 overflow-y-auto max-h-[70vh]">
          {loading ? (
            <div className="flex justify-center items-center py-12">
              <FaSpinner className="animate-spin text-3xl text-blue-500" />
            </div>
          ) : (
            <div className="space-y-6">
              {/* Create New Category Section */}
              <div className="bg-gray-50 dark:bg-gray-700 rounded-lg p-6">
                <div className="flex items-center justify-between mb-4">
                  <h4 className="text-lg font-medium text-gray-900 dark:text-white">
                    Create New Category
                  </h4>
                  <button
                    onClick={() => setIsCreating(!isCreating)}
                    className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 transition-colors"
                  >
                    <FaPlus className="mr-2" />
                    New Category
                  </button>
                </div>

                {isCreating && (
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                        Category Name *
                      </label>
                      <input
                        type="text"
                        value={newCategory.name}
                        onChange={(e) => setNewCategory({ ...newCategory, name: e.target.value })}
                        placeholder="Enter category name"
                        className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-800 dark:text-white"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                        Description
                      </label>
                      <input
                        type="text"
                        value={newCategory.description}
                        onChange={(e) => setNewCategory({ ...newCategory, description: e.target.value })}
                        placeholder="Brief description"
                        className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-800 dark:text-white"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                        Color
                      </label>
                      <div className="flex gap-2 flex-wrap">
                        {colorOptions.map(({ color, name }) => (
                          <button
                            key={color}
                            onClick={() => setNewCategory({ ...newCategory, color })}
                            className={`w-8 h-8 rounded-full border-2 ${
                              newCategory.color === color
                                ? 'border-gray-900 dark:border-white'
                                : 'border-gray-300 dark:border-gray-600'
                            }`}
                            style={{ backgroundColor: color }}
                            title={name}
                          />
                        ))}
                      </div>
                    </div>
                    <div className="md:col-span-3 flex gap-3">
                      <button
                        onClick={handleCreateCategory}
                        className="flex items-center px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700"
                      >
                        <FaCheck className="mr-2" />
                        Create Category
                      </button>
                      <button
                        onClick={cancelCreate}
                        className="px-4 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700"
                      >
                        Cancel
                      </button>
                    </div>
                  </div>
                )}
              </div>

              {/* Existing Categories */}
              <div>
                <h4 className="text-lg font-medium mb-4 text-gray-900 dark:text-white">
                  Existing Categories ({categories.length})
                </h4>

                {categories.length === 0 ? (
                  <div className="text-center py-12 text-gray-500 dark:text-gray-400">
                    <FaTags className="text-4xl mx-auto mb-4 opacity-50" />
                    <p>No categories created yet. Create your first category above.</p>
                  </div>
                ) : (
                  <div className="space-y-3">
                    {categories.map((category) => (
                      <div
                        key={category.id}
                        className="bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-600 rounded-lg p-4"
                      >
                        {editingId === category.id ? (
                          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                            <div>
                              <input
                                type="text"
                                value={editData.name}
                                onChange={(e) => setEditData({ ...editData, name: e.target.value })}
                                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-700 dark:text-white"
                              />
                            </div>
                            <div>
                              <input
                                type="text"
                                value={editData.description}
                                onChange={(e) => setEditData({ ...editData, description: e.target.value })}
                                placeholder="Description"
                                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-700 dark:text-white"
                              />
                            </div>
                            <div className="flex items-center gap-2">
                              <div className="flex gap-1">
                                {colorOptions.slice(0, 5).map(({ color }) => (
                                  <button
                                    key={color}
                                    onClick={() => setEditData({ ...editData, color })}
                                    className={`w-6 h-6 rounded-full border-2 ${
                                      editData.color === color
                                        ? 'border-gray-900 dark:border-white'
                                        : 'border-gray-300'
                                    }`}
                                    style={{ backgroundColor: color }}
                                  />
                                ))}
                              </div>
                              <button
                                onClick={() => handleSaveEdit(category.id)}
                                className="flex items-center px-3 py-1 bg-green-600 text-white rounded hover:bg-green-700 text-sm"
                              >
                                <FaSave className="mr-1" />
                                Save
                              </button>
                              <button
                                onClick={cancelEdit}
                                className="px-3 py-1 bg-gray-600 text-white rounded hover:bg-gray-700 text-sm"
                              >
                                Cancel
                              </button>
                            </div>
                          </div>
                        ) : (
                          <div className="flex items-center justify-between">
                            <div className="flex items-center flex-1">
                              <div
                                className="w-6 h-6 rounded-full mr-3 flex-shrink-0"
                                style={{ backgroundColor: category.color || '#3B82F6' }}
                              />
                              <div className="flex-1">
                                <h5 className="font-medium text-gray-900 dark:text-white">
                                  {category.name}
                                </h5>
                                {category.description && (
                                  <p className="text-sm text-gray-500 dark:text-gray-400">
                                    {category.description}
                                  </p>
                                )}
                                <p className="text-xs text-gray-400 mt-1">
                                  {category.paper_count || 0} papers
                                </p>
                              </div>
                            </div>
                            <div className="flex gap-2">
                              <button
                                onClick={() => handleEditCategory(category)}
                                className="p-2 text-blue-600 hover:text-blue-700 hover:bg-blue-50 dark:hover:bg-blue-900 rounded"
                                title="Edit category"
                              >
                                <FaEdit />
                              </button>
                              <button
                                onClick={() => handleDeleteCategory(category.id, category.name)}
                                className="p-2 text-red-600 hover:text-red-700 hover:bg-red-50 dark:hover:bg-red-900 rounded"
                                title="Delete category"
                              >
                                <FaTrash />
                              </button>
                            </div>
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="p-6 border-t border-gray-200 dark:border-gray-700 flex justify-end">
          <button
            onClick={onClose}
            className="px-6 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
};

export default CategoryManagement;
/**
 * API service for communicating with Flask backend
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000';

class ApiService {
  constructor() {
    this.baseURL = API_BASE_URL;
  }

  /**
   * Make HTTP request to Flask backend
   */
  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`;

    // Build headers safely. Do NOT set Content-Type for FormData bodies.
    const headers = { ...(options.headers || {}) };
    const isFormData = (typeof FormData !== 'undefined') && options.body instanceof FormData;
    if (!isFormData && !headers['Content-Type'] && !headers['content-type']) {
      headers['Content-Type'] = 'application/json';
    }

    const config = {
      headers,
      credentials: 'include', // Include cookies for session management
      ...options,
    };

    // Add auth token if available
    const token = localStorage.getItem('authToken');
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`;
    }

    try {
      console.log(`Making ${config.method || 'GET'} request to:`, url);
      console.log('Request config:', { ...config, body: config.body instanceof FormData ? '[FormData]' : config.body });
      
      const response = await fetch(url, config);
      
      console.log(`Response status: ${response.status} ${response.statusText}`);
      
      // Handle different response types
      const contentType = response.headers.get('content-type');
      let data;
      
      if (contentType && contentType.includes('application/json')) {
        data = await response.json();
      } else {
        data = await response.text();
      }

      console.log('Response data:', data);

      if (!response.ok) {
        throw new Error(data.message || data || 'Request failed');
      }

      return { data, status: response.status, headers: response.headers };
    } catch (error) {
      console.error('API Request failed:', error);
      throw error;
    }
  }

  /**
   * GET request
   */
  async get(endpoint, params = {}) {
    const queryString = new URLSearchParams(params).toString();
    const url = queryString ? `${endpoint}?${queryString}` : endpoint;
    
    return this.request(url, {
      method: 'GET',
    });
  }

  /**
   * POST request
   */
  async post(endpoint, data = null) {
    return this.request(endpoint, {
      method: 'POST',
      body: data ? JSON.stringify(data) : null,
    });
  }

  /**
   * PUT request
   */
  async put(endpoint, data = null) {
    return this.request(endpoint, {
      method: 'PUT',
      body: data ? JSON.stringify(data) : null,
    });
  }

  /**
   * DELETE request
   */
  async delete(endpoint) {
    return this.request(endpoint, {
      method: 'DELETE',
    });
  }

  /**
   * Upload file
   */
  async uploadFile(endpoint, file, additionalData = {}) {
    const formData = new FormData();
    formData.append('pdf_file', file);
    
    // Add additional data
    Object.keys(additionalData).forEach(key => {
      formData.append(key, additionalData[key]);
    });

    const token = localStorage.getItem('authToken');
    const headers = {};
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    return this.request(endpoint, {
      method: 'POST',
      body: formData,
      headers, // Don't set Content-Type for FormData
    });
  }

  // Authentication endpoints
  async login(credentials) {
    try {
      const response = await this.request('/auth/login', {
        method: 'POST',
        body: JSON.stringify(credentials),
      });
      return { success: true, data: response.data };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async register(userData) {
    try {
      const response = await this.request('/auth/register', {
        method: 'POST',
        body: JSON.stringify(userData),
      });
      return { success: true, data: response.data };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async logout() {
    try {
      await this.request('/auth/logout', {
        method: 'POST',
      });
      return { success: true };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async getCurrentUser() {
    try {
      const response = await this.get('/api/user');
      return { success: true, user: response.data };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  // Dashboard/Stats endpoints
  async getDashboardStats() {
    try {
      const response = await this.get('/');
      return { success: true, stats: response.data };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  // Search endpoints
  async searchPapers(query, libraries) {
    try {
      const response = await this.post('/api/search', {
        query,
        libraries,
      });
      return { success: true, results: response.data.results || [] };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async addPapersToLibrary(papers) {
    try {
      const response = await this.post('/add_to_library', {
        selected_papers: papers,
      });
      return { success: true, data: response.data };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async savePaperToLibrary(paperData) {
    try {
      const response = await this.post('/api/save_to_library', paperData);
      return { success: true, data: response.data };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  // Library endpoints
  async getLibrary(filters = {}) {
    try {
      const response = await this.get('/api/library', filters);
      return { success: true, papers: response.data.papers || [], categories: response.data.categories || [] };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async getPaper(paperId) {
    try {
      const response = await this.get(`/paper/${paperId}`);
      return { success: true, paper: response.data };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async deletePaper(paperId) {
    try {
      const response = await this.delete(`/api/papers/${paperId}`);
      return { success: true, data: response.data };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async bulkDeletePapers(paperIds) {
    try {
      const response = await this.post('/api/papers/bulk-delete', {
        paper_ids: paperIds
      });
      return { success: true, data: response.data };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  // Upload endpoints
  async uploadPDF(file) {
    try {
      console.log('API Service: uploadPDF called with file:', file.name);
      console.log('API Service: Making request to:', `${this.baseURL}/api/upload`);
      const response = await this.uploadFile('/api/upload', file);
      console.log('API Service: Upload response received:', response);
      return { success: true, data: response.data };
    } catch (error) {
      console.error('API Service: Upload failed:', error);
      return { success: false, error: error.message };
    }
  }

  async saveUploadedPaper(paperData) {
    try {
      const response = await this.request('/api/save_uploaded_paper', {
        method: 'POST',
        body: JSON.stringify(paperData),
      });
      return { success: true, data: response.data };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  // Export endpoints
  async exportLibrary(format = 'csv') {
    try {
      const url = `${this.baseURL}/api/export?format=${encodeURIComponent(format)}`;
      const response = await fetch(url, {
        method: 'GET',
        credentials: 'include',
      });

      if (!response.ok) {
        const contentType = response.headers.get('content-type') || '';
        let message = `Export failed with status ${response.status}`;
        if (contentType.includes('application/json')) {
          const data = await response.json();
          message = data.error || data.message || message;
        } else {
          const text = await response.text();
          if (text) message = text;
        }
        throw new Error(message);
      }

      const disposition = response.headers.get('content-disposition') || '';
      let filename = format === 'excel' ? 'research_papers_export.xlsx' : 'research_papers_export.csv';
      const match = disposition.match(/filename\s*=\s*"?([^";]+)"?/i);
      if (match && match[1]) filename = match[1];

      const blob = await response.blob();
      const downloadUrl = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = downloadUrl;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(downloadUrl);

      return { success: true };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  // Category endpoints
  async getCategories() {
    try {
      const response = await this.get('/api/categories');
      return { success: true, categories: response.data.categories || [] };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async createCategory(categoryData) {
    try {
      const response = await this.post('/api/categories', categoryData);
      return { success: true, category: response.data.category };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async updateCategory(categoryId, categoryData) {
    try {
      const response = await this.put(`/api/categories/${categoryId}`, categoryData);
      return { success: true, category: response.data.category };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async deleteCategory(categoryId) {
    try {
      const response = await this.delete(`/api/categories/${categoryId}`);
      return { success: true, data: response.data };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async assignCategory(assignmentData) {
    try {
      const response = await this.post('/api/papers/assign-category', assignmentData);
      return { success: true, data: response.data };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async addCategory(categoryData) {
    try {
      const response = await this.post('/add_category', categoryData);
      return { success: true, data: response.data };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  // API Status endpoints
  async getLibraryStatus() {
    try {
      const response = await this.get('/api/library_status');
      return { success: true, status: response.data };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  // Check library status for papers
  async checkLibraryStatus(papers) {
    try {
      const response = await this.post('/api/check_library_status', papers);
      return { success: true, results: response.data.results || [] };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  // Duplicate detection
  async detectDuplicates(papers) {
    try {
      const response = await this.post('/api/detect_duplicates', papers);
      return { success: true, data: response.data };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async detectLibraryDuplicates() {
    try {
      const response = await this.post('/api/papers/detect-duplicates', {});
      return { success: true, data: response.data };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }

  async removeLibraryDuplicates(duplicateIds = []) {
    try {
      const response = await this.post('/api/papers/remove-duplicates', {
        duplicate_ids: duplicateIds
      });
      return { success: true, data: response.data };
    } catch (error) {
      return { success: false, error: error.message };
    }
  }
}

// Create and export singleton instance
const apiService = new ApiService();
export default apiService;
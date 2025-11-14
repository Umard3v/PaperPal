/**
 * Main JavaScript file for Research Paper Analysis application
 * Provides interactive functionality and user experience enhancements
 */

// Global variables
let uploadProgress = null;
let searchTimeout = null;

// Initialize application when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeApplication();
});

/**
 * Initialize all application components
 */
function initializeApplication() {
    initializeTooltips();
    initializeFileUpload();
    initializeSearchFilters();
    initializePaperSelection();
    initializeKeyboardShortcuts();
    initializeResponsiveFeatures();
}

/**
 * Initialize Bootstrap tooltips
 */
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

/**
 * Enhanced file upload functionality
 */
function initializeFileUpload() {
    const fileInput = document.getElementById('files');
    const uploadForm = document.getElementById('uploadForm');
    
    if (!fileInput || !uploadForm) return;
    
    // Drag and drop functionality
    const dropZone = createDropZone();
    if (dropZone) {
        setupDragAndDrop(dropZone, fileInput);
    }
    
    // File validation
    fileInput.addEventListener('change', function(e) {
        validateFiles(e.target.files);
        updateFilePreview(e.target.files);
    });
    
    // Form submission with progress
    uploadForm.addEventListener('submit', function(e) {
        if (!validateFormSubmission(fileInput.files)) {
            e.preventDefault();
            return;
        }
        showUploadProgress();
    });
}

/**
 * Create drag and drop zone
 */
function createDropZone() {
    const fileInput = document.getElementById('files');
    if (!fileInput) return null;
    
    const dropZone = document.createElement('div');
    dropZone.className = 'file-drop-zone mb-3';
    dropZone.innerHTML = `
        <i class="fas fa-cloud-upload-alt fa-3x text-muted mb-3"></i>
        <h5>Drag & Drop PDF Files Here</h5>
        <p class="text-muted">Or click to browse files</p>
        <button type="button" class="btn btn-outline-primary">
            <i class="fas fa-folder-open me-2"></i>Browse Files
        </button>
    `;
    
    // Insert before file input
    fileInput.parentNode.insertBefore(dropZone, fileInput);
    
    // Click to open file dialog
    dropZone.addEventListener('click', () => fileInput.click());
    
    return dropZone;
}

/**
 * Setup drag and drop functionality
 */
function setupDragAndDrop(dropZone, fileInput) {
    // Prevent default drag behaviors
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, preventDefaults, false);
        document.body.addEventListener(eventName, preventDefaults, false);
    });
    
    // Highlight drop zone when item is dragged over it
    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.add('dragover'), false);
    });
    
    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, () => dropZone.classList.remove('dragover'), false);
    });
    
    // Handle dropped files
    dropZone.addEventListener('drop', function(e) {
        const files = e.dataTransfer.files;
        fileInput.files = files;
        validateFiles(files);
        updateFilePreview(files);
    }, false);
}

function preventDefaults(e) {
    e.preventDefault();
    e.stopPropagation();
}

/**
 * Validate uploaded files
 */
function validateFiles(files) {
    const maxSize = 16 * 1024 * 1024; // 16MB
    const allowedTypes = ['application/pdf'];
    let hasErrors = false;
    
    for (let file of files) {
        if (file.size > maxSize) {
            showAlert(`File "${file.name}" is too large. Maximum size is 16MB.`, 'error');
            hasErrors = true;
        }
        
        if (!allowedTypes.includes(file.type) && !file.name.toLowerCase().endsWith('.pdf')) {
            showAlert(`File "${file.name}" is not a valid PDF file.`, 'error');
            hasErrors = true;
        }
    }
    
    return !hasErrors;
}

/**
 * Update file preview display
 */
function updateFilePreview(files) {
    const filePreview = document.getElementById('filePreview');
    const fileList = document.getElementById('fileList');
    
    if (!filePreview || !fileList) return;
    
    if (files.length === 0) {
        filePreview.style.display = 'none';
        return;
    }
    
    fileList.innerHTML = '';
    
    for (let file of files) {
        const fileItem = createFilePreviewItem(file);
        fileList.appendChild(fileItem);
    }
    
    filePreview.style.display = 'block';
}

/**
 * Create file preview item
 */
function createFilePreviewItem(file) {
    const fileItem = document.createElement('div');
    fileItem.className = 'list-group-item d-flex justify-content-between align-items-center';
    
    const maxSize = 16 * 1024 * 1024; // 16MB
    const isValid = file.size <= maxSize && (file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf'));
    
    fileItem.innerHTML = `
        <div>
            <i class="fas fa-file-pdf text-danger me-2"></i>
            <strong>${file.name}</strong>
            <small class="text-muted ms-2">(${formatFileSize(file.size)})</small>
        </div>
        <span class="badge ${isValid ? 'bg-success' : 'bg-danger'}">
            ${isValid ? 'Ready' : 'Invalid'}
        </span>
    `;
    
    return fileItem;
}

/**
 * Format file size for display
 */
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

/**
 * Validate form submission
 */
function validateFormSubmission(files) {
    if (files.length === 0) {
        showAlert('Please select at least one PDF file.', 'error');
        return false;
    }
    
    return validateFiles(files);
}

/**
 * Show upload progress
 */
function showUploadProgress() {
    const progressDiv = document.getElementById('uploadProgress');
    const progressBar = document.getElementById('progressBar');
    const progressText = document.getElementById('progressText');
    const uploadBtn = document.getElementById('uploadBtn');
    
    if (!progressDiv || !progressBar || !progressText || !uploadBtn) return;
    
    progressDiv.style.display = 'block';
    uploadBtn.disabled = true;
    uploadBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Processing...';
    
    // Simulate realistic progress
    let progress = 0;
    const stages = [
        { max: 20, text: 'Uploading files...' },
        { max: 50, text: 'Validating PDF files...' },
        { max: 75, text: 'Extracting text content...' },
        { max: 90, text: 'Analyzing document structure...' },
        { max: 100, text: 'Finalizing processing...' }
    ];
    
    let currentStage = 0;
    
    const interval = setInterval(() => {
        progress += Math.random() * 5 + 1;
        
        if (currentStage < stages.length && progress >= stages[currentStage].max) {
            progress = stages[currentStage].max;
            progressText.textContent = stages[currentStage].text;
            currentStage++;
        }
        
        progressBar.style.width = progress + '%';
        progressBar.setAttribute('aria-valuenow', progress);
        
        if (progress >= 100) {
            clearInterval(interval);
            progressText.textContent = 'Processing complete!';
        }
    }, 200);
    
    uploadProgress = interval;
}

/**
 * Initialize search filters
 */
function initializeSearchFilters() {
    const searchInput = document.querySelector('input[name="search"]');
    const categorySelect = document.querySelector('select[name="category"]');
    
    if (searchInput) {
        // Debounced search
        searchInput.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(() => {
                // Auto-submit form for instant search (if desired)
                // this.form.submit();
            }, 500);
        });
    }
    
    if (categorySelect) {
        categorySelect.addEventListener('change', function() {
            this.form.submit();
        });
    }
}

/**
 * Initialize paper selection functionality
 */
function initializePaperSelection() {
    const selectAllCheckbox = document.getElementById('selectAll');
    const paperCheckboxes = document.querySelectorAll('.paper-checkbox');
    
    if (selectAllCheckbox && paperCheckboxes.length > 0) {
        // Select/deselect all functionality
        selectAllCheckbox.addEventListener('change', function() {
            paperCheckboxes.forEach(checkbox => {
                checkbox.checked = this.checked;
                updatePaperItemSelection(checkbox);
            });
            updateSelectionCount();
        });
        
        // Individual checkbox changes
        paperCheckboxes.forEach(checkbox => {
            checkbox.addEventListener('change', function() {
                updatePaperItemSelection(this);
                updateSelectAllState();
                updateSelectionCount();
            });
        });
        
        // Initialize selection count
        updateSelectionCount();
    }
}

/**
 * Update paper item visual selection state
 */
function updatePaperItemSelection(checkbox) {
    const paperItem = checkbox.closest('.list-group-item, .card');
    if (paperItem) {
        if (checkbox.checked) {
            paperItem.classList.add('selected');
        } else {
            paperItem.classList.remove('selected');
        }
    }
}

/**
 * Update select all checkbox state
 */
function updateSelectAllState() {
    const selectAllCheckbox = document.getElementById('selectAll');
    const paperCheckboxes = document.querySelectorAll('.paper-checkbox');
    
    if (!selectAllCheckbox || paperCheckboxes.length === 0) return;
    
    const checkedCount = document.querySelectorAll('.paper-checkbox:checked').length;
    
    selectAllCheckbox.checked = checkedCount === paperCheckboxes.length;
    selectAllCheckbox.indeterminate = checkedCount > 0 && checkedCount < paperCheckboxes.length;
}

/**
 * Update selection count display
 */
function updateSelectionCount() {
    const checkedCount = document.querySelectorAll('.paper-checkbox:checked').length;
    const countDisplays = document.querySelectorAll('.selection-count');
    
    countDisplays.forEach(display => {
        display.textContent = checkedCount;
    });
    
    // Update button states
    const bulkActionButtons = document.querySelectorAll('.bulk-action-btn');
    bulkActionButtons.forEach(button => {
        button.disabled = checkedCount === 0;
    });
}

/**
 * Initialize keyboard shortcuts
 */
function initializeKeyboardShortcuts() {
    document.addEventListener('keydown', function(e) {
        // Ctrl/Cmd + A: Select all papers
        if ((e.ctrlKey || e.metaKey) && e.key === 'a') {
            const selectAllCheckbox = document.getElementById('selectAll');
            if (selectAllCheckbox && document.activeElement.tagName !== 'INPUT') {
                e.preventDefault();
                selectAllCheckbox.checked = true;
                selectAllCheckbox.dispatchEvent(new Event('change'));
            }
        }
        
        // Escape: Clear selection
        if (e.key === 'Escape') {
            const selectAllCheckbox = document.getElementById('selectAll');
            if (selectAllCheckbox) {
                selectAllCheckbox.checked = false;
                selectAllCheckbox.dispatchEvent(new Event('change'));
            }
        }
        
        // Enter: Submit search form when focused on search input
        if (e.key === 'Enter' && e.target.name === 'search') {
            e.target.form.submit();
        }
    });
}

/**
 * Initialize responsive features
 */
function initializeResponsiveFeatures() {
    // Mobile menu handling
    const navbarToggler = document.querySelector('.navbar-toggler');
    const navbarCollapse = document.querySelector('.navbar-collapse');
    
    if (navbarToggler && navbarCollapse) {
        // Close mobile menu when clicking on nav links
        const navLinks = navbarCollapse.querySelectorAll('.nav-link');
        navLinks.forEach(link => {
            link.addEventListener('click', () => {
                if (window.innerWidth < 992) {
                    navbarToggler.click();
                }
            });
        });
    }
    
    // Responsive table handling
    const tables = document.querySelectorAll('table');
    tables.forEach(table => {
        if (!table.closest('.table-responsive')) {
            const wrapper = document.createElement('div');
            wrapper.className = 'table-responsive';
            table.parentNode.insertBefore(wrapper, table);
            wrapper.appendChild(table);
        }
    });
}

/**
 * Show alert message
 */
function showAlert(message, type = 'info', duration = 5000) {
    const alertContainer = document.querySelector('.container');
    if (!alertContainer) return;
    
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type === 'error' ? 'danger' : type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        <i class="fas fa-${getAlertIcon(type)} me-2"></i>
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Insert at the top of the container
    alertContainer.insertBefore(alertDiv, alertContainer.firstChild);
    
    // Auto-dismiss after duration
    if (duration > 0) {
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, duration);
    }
}

/**
 * Get appropriate icon for alert type
 */
function getAlertIcon(type) {
    const icons = {
        success: 'check-circle',
        error: 'exclamation-triangle',
        warning: 'exclamation-circle',
        info: 'info-circle'
    };
    return icons[type] || 'info-circle';
}

/**
 * Confirmation dialog helper
 */
function confirmAction(message, callback) {
    if (confirm(message)) {
        callback();
    }
}

/**
 * Format date for display
 */
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

/**
 * Scroll to top of page
 */
function scrollToTop() {
    window.scrollTo({
        top: 0,
        behavior: 'smooth'
    });
}

/**
 * Copy text to clipboard
 */
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showAlert('Copied to clipboard!', 'success', 2000);
    }).catch(() => {
        showAlert('Failed to copy to clipboard', 'error');
    });
}

/**
 * Export functions for global use
 */
window.ResearchPaperApp = {
    showAlert,
    confirmAction,
    formatDate,
    formatFileSize,
    copyToClipboard,
    scrollToTop
};

// Add scroll-to-top button
document.addEventListener('DOMContentLoaded', function() {
    const scrollButton = document.createElement('button');
    scrollButton.className = 'btn btn-primary position-fixed';
    scrollButton.style.cssText = 'bottom: 20px; right: 20px; z-index: 1000; border-radius: 50%; width: 50px; height: 50px; display: none;';
    scrollButton.innerHTML = '<i class="fas fa-arrow-up"></i>';
    scrollButton.onclick = scrollToTop;
    document.body.appendChild(scrollButton);
    
    window.addEventListener('scroll', function() {
        if (window.pageYOffset > 300) {
            scrollButton.style.display = 'block';
        } else {
            scrollButton.style.display = 'none';
        }
    });
});

// Console welcome message
console.log('🔬 Research Paper Analysis System Loaded');
console.log('📚 Ready for scientific discovery!');

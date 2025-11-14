import React, { useState, useEffect } from 'react';
import { Link, useLocation } from 'react-router-dom';
import apiService from '../services/api';
import { useAlerts } from '../context/AlertContext';
import { 
  FaFileAlt, 
  FaHome, 
  FaSearch, 
  FaUpload, 
  FaBook, 
  FaDownload,
  FaUser,
  FaSignInAlt,
  FaUserPlus,
  FaSignOutAlt,
  FaTachometerAlt,
  FaUserCircle,
  FaBars,
  FaTimes,
  FaFileCsv,
  FaFileExcel
} from 'react-icons/fa';
import { useAuth } from '../context/AuthContext';

const Navbar = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [isExportOpen, setIsExportOpen] = useState(false);
  const [isUserOpen, setIsUserOpen] = useState(false);
  const location = useLocation();
  const { user, logout } = useAuth();
  const { showSuccess, showError, showInfo } = useAlerts();
  const isExportAllowed = location.pathname === '/library';

  // Close export dropdown when navigating away from library page
  useEffect(() => {
    if (!isExportAllowed) {
      setIsExportOpen(false);
    }
  }, [isExportAllowed]);

  const isActive = (path) => location.pathname === path;

  const toggleMenu = () => setIsOpen(!isOpen);

  const handleExport = async (format) => {
    if (!user) {
      showError('You must be logged in to export your library. Please sign in first.');
      return;
    }

    try {
      showInfo(`🔄 Exporting your library as ${format.toUpperCase()}...`);
      
      const result = await apiService.exportLibrary(format);
      
      if (result.success) {
        showSuccess(`✅ Successfully exported your library as ${format.toUpperCase()}!`);
      } else {
        showError(result.error || `Failed to export as ${format.toUpperCase()}. Please try again.`);
      }
    } catch (error) {
      console.error('Export error:', error);
      showError(`Export failed: ${error.message}`);
    } finally {
      setIsExportOpen(false);
    }
  };

  return (
    <nav className="bg-gray-800 text-white shadow-lg">
      <div className="container mx-auto px-4">
        <div className="flex justify-between items-center h-16">
          {/* Logo */}
          <Link to="/" className="flex items-center space-x-2 font-semibold text-xl">
            <FaFileAlt className="text-blue-400" />
            <span>Research Paper Analysis</span>
          </Link>

          {/* Desktop Navigation */}
          <div className="hidden md:flex items-center space-x-4">
            <Link 
              to="/" 
              className={`flex items-center space-x-1 px-3 py-2 rounded-md transition-colors ${
                isActive('/') ? 'bg-blue-600 font-medium' : 'hover:bg-gray-700'
              }`}
            >
              <FaHome />
              <span>Home</span>
            </Link>
            
            <Link 
              to="/search" 
              className={`flex items-center space-x-1 px-3 py-2 rounded-md transition-colors ${
                isActive('/search') ? 'bg-blue-600 font-medium' : 'hover:bg-gray-700'
              }`}
            >
              <FaSearch />
              <span>Search Papers</span>
            </Link>
            
            <Link 
              to="/upload" 
              className={`flex items-center space-x-1 px-3 py-2 rounded-md transition-colors ${
                isActive('/upload') ? 'bg-blue-600 font-medium' : 'hover:bg-gray-700'
              }`}
            >
              <FaUpload />
              <span>Upload PDFs</span>
            </Link>
            
            <Link 
              to="/library" 
              className={`flex items-center space-x-1 px-3 py-2 rounded-md transition-colors ${
                isActive('/library') ? 'bg-blue-600 font-medium' : 'hover:bg-gray-700'
              }`}
            >
              <FaBook />
              <span>My Library</span>
            </Link>
          </div>

          {/* User Menu */}
          <div className="hidden md:flex items-center space-x-4">
            {user ? (
              <>
                {/* Export Dropdown */}
                {isExportAllowed && (
                <div className="relative">
                  <button
                    onClick={() => setIsExportOpen(!isExportOpen)}
                    className="flex items-center space-x-1 px-3 py-2 rounded-md hover:bg-gray-700 transition-colors"
                  >
                    <FaDownload />
                    <span>Export</span>
                  </button>
                  {isExportOpen && (
                    <div className="absolute right-0 mt-2 w-48 bg-white dark:bg-gray-800 rounded-md shadow-lg py-1 z-50">
                      <button
                        onClick={() => handleExport('csv')}
                        className="flex items-center space-x-2 w-full px-4 py-2 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 text-left"
                      >
                        <FaFileCsv />
                        <span>Export as CSV</span>
                      </button>
                      <button
                        onClick={() => handleExport('excel')}
                        className="flex items-center space-x-2 w-full px-4 py-2 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 text-left"
                      >
                        <FaFileExcel />
                        <span>Export as Excel</span>
                      </button>
                    </div>
                  )}
                </div>
                )}
                
                {/* User Dropdown */}
                <div className="relative">
                  <button
                    onClick={() => setIsUserOpen(!isUserOpen)}
                    className="flex items-center space-x-1 px-3 py-2 rounded-md hover:bg-gray-700 transition-colors"
                  >
                    <FaUser />
                    <span>{user.firstName || user.username}</span>
                  </button>
                  {isUserOpen && (
                    <div className="absolute right-0 mt-2 w-48 bg-white dark:bg-gray-800 rounded-md shadow-lg py-1 z-50">
                      <Link
                        to="/profile"
                        className="flex items-center space-x-2 px-4 py-2 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700"
                        onClick={() => setIsUserOpen(false)}
                      >
                        <FaUserCircle />
                        <span>Profile</span>
                      </Link>
                      <Link
                        to="/dashboard"
                        className="flex items-center space-x-2 px-4 py-2 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700"
                        onClick={() => setIsUserOpen(false)}
                      >
                        <FaTachometerAlt />
                        <span>Dashboard</span>
                      </Link>
                      <hr className="my-1 border-gray-200 dark:border-gray-600" />
                      <button
                        onClick={() => {
                          logout();
                          setIsUserOpen(false);
                        }}
                        className="flex items-center space-x-2 w-full px-4 py-2 text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700"
                      >
                        <FaSignOutAlt />
                        <span>Logout</span>
                      </button>
                    </div>
                  )}
                </div>
              </>
            ) : (
              <>
                <Link 
                  to="/login" 
                  className="flex items-center space-x-1 px-3 py-2 rounded-md hover:bg-gray-700 transition-colors"
                >
                  <FaSignInAlt />
                  <span>Login</span>
                </Link>
                <Link 
                  to="/register" 
                  className="flex items-center space-x-1 px-3 py-2 rounded-md hover:bg-gray-700 transition-colors"
                >
                  <FaUserPlus />
                  <span>Register</span>
                </Link>
              </>
            )}
          </div>

          {/* Mobile Menu Button */}
          <button
            onClick={toggleMenu}
            className="md:hidden p-2 rounded-md hover:bg-gray-700 transition-colors"
          >
            {isOpen ? <FaTimes /> : <FaBars />}
          </button>
        </div>

        {/* Mobile Navigation */}
        {isOpen && (
          <div className="md:hidden border-t border-gray-700 pt-4 pb-4">
            <div className="flex flex-col space-y-2">
              <Link 
                to="/" 
                className={`flex items-center space-x-2 px-3 py-2 rounded-md transition-colors ${
                  isActive('/') ? 'bg-blue-600' : 'hover:bg-gray-700'
                }`}
                onClick={() => setIsOpen(false)}
              >
                <FaHome />
                <span>Home</span>
              </Link>
              
              <Link 
                to="/search" 
                className={`flex items-center space-x-2 px-3 py-2 rounded-md transition-colors ${
                  isActive('/search') ? 'bg-blue-600' : 'hover:bg-gray-700'
                }`}
                onClick={() => setIsOpen(false)}
              >
                <FaSearch />
                <span>Search Papers</span>
              </Link>
              
              <Link 
                to="/upload" 
                className={`flex items-center space-x-2 px-3 py-2 rounded-md transition-colors ${
                  isActive('/upload') ? 'bg-blue-600' : 'hover:bg-gray-700'
                }`}
                onClick={() => setIsOpen(false)}
              >
                <FaUpload />
                <span>Upload PDFs</span>
              </Link>
              
              <Link 
                to="/library" 
                className={`flex items-center space-x-2 px-3 py-2 rounded-md transition-colors ${
                  isActive('/library') ? 'bg-blue-600' : 'hover:bg-gray-700'
                }`}
                onClick={() => setIsOpen(false)}
              >
                <FaBook />
                <span>My Library</span>
              </Link>

              {user ? (
                <>
                  <hr className="my-2 border-gray-600" />
                  <Link 
                    to="/profile" 
                    className="flex items-center space-x-2 px-3 py-2 rounded-md hover:bg-gray-700 transition-colors"
                    onClick={() => setIsOpen(false)}
                  >
                    <FaUserCircle />
                    <span>Profile</span>
                  </Link>
                  <Link 
                    to="/dashboard" 
                    className="flex items-center space-x-2 px-3 py-2 rounded-md hover:bg-gray-700 transition-colors"
                    onClick={() => setIsOpen(false)}
                  >
                    <FaTachometerAlt />
                    <span>Dashboard</span>
                  </Link>
                  <button
                    onClick={() => {
                      logout();
                      setIsOpen(false);
                    }}
                    className="flex items-center space-x-2 w-full px-3 py-2 rounded-md hover:bg-gray-700 transition-colors text-left"
                  >
                    <FaSignOutAlt />
                    <span>Logout</span>
                  </button>
                </>
              ) : (
                <>
                  <hr className="my-2 border-gray-600" />
                  <Link 
                    to="/login" 
                    className="flex items-center space-x-2 px-3 py-2 rounded-md hover:bg-gray-700 transition-colors"
                    onClick={() => setIsOpen(false)}
                  >
                    <FaSignInAlt />
                    <span>Login</span>
                  </Link>
                  <Link 
                    to="/register" 
                    className="flex items-center space-x-2 px-3 py-2 rounded-md hover:bg-gray-700 transition-colors"
                    onClick={() => setIsOpen(false)}
                  >
                    <FaUserPlus />
                    <span>Register</span>
                  </Link>
                </>
              )}
            </div>
          </div>
        )}
      </div>
    </nav>
  );
};

export default Navbar;
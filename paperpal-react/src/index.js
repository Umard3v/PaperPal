// Export all components
export { default as AlertContainer } from './components/AlertContainer';
export { default as Footer } from './components/Footer';
export { default as Layout } from './components/Layout';
export { default as Navbar } from './components/Navbar';
export { default as CategoryModal } from './components/CategoryModal';
export { default as CategoryManagement } from './components/CategoryManagement';

// Export all context providers and hooks
export { AlertProvider, useAlerts } from './context/AlertContext';
export { AuthProvider, useAuth } from './context/AuthContext';

// Export pages (if needed as library components)
export { default as Index } from './pages/Index';
export { default as Library } from './pages/Library';
export { default as Login } from './pages/Login';
export { default as Register } from './pages/Register';
export { default as Search } from './pages/Search';
export { default as Upload } from './pages/Upload';

// Export services
export { default as apiService } from './services/api';
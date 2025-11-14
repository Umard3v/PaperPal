import React, { createContext, useContext, useState, useCallback } from 'react';

const AlertContext = createContext();

export const useAlerts = () => {
  const context = useContext(AlertContext);
  if (!context) {
    throw new Error('useAlerts must be used within an AlertProvider');
  }
  return context;
};

export const AlertProvider = ({ children }) => {
  const [alerts, setAlerts] = useState([]);

  const addAlert = useCallback((message, type = 'info', duration = 5000) => {
    const id = Date.now() + Math.random();
    const alert = { id, message, type };
    
    setAlerts(prev => [...prev, alert]);

    // Auto-remove alert after duration
    if (duration > 0) {
      setTimeout(() => {
        removeAlert(id);
      }, duration);
    }

    return id;
  }, []);

  const removeAlert = useCallback((id) => {
    setAlerts(prev => prev.filter(alert => alert.id !== id));
  }, []);

  const clearAlerts = useCallback(() => {
    setAlerts([]);
  }, []);

  // Convenience methods for different alert types
  const showSuccess = useCallback((message, duration) => 
    addAlert(message, 'success', duration), [addAlert]);
  
  const showError = useCallback((message, duration) => 
    addAlert(message, 'error', duration), [addAlert]);
  
  const showWarning = useCallback((message, duration) => 
    addAlert(message, 'warning', duration), [addAlert]);
  
  const showInfo = useCallback((message, duration) => 
    addAlert(message, 'info', duration), [addAlert]);

  const value = {
    alerts,
    addAlert,
    removeAlert,
    clearAlerts,
    showSuccess,
    showError,
    showWarning,
    showInfo,
  };

  return (
    <AlertContext.Provider value={value}>
      {children}
    </AlertContext.Provider>
  );
};
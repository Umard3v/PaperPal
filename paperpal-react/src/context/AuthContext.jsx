import React, { createContext, useContext, useState, useEffect } from 'react';
import apiService from '../services/api';

const AuthContext = createContext();

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  // Check for existing authentication on app load
  useEffect(() => {
    const initAuth = async () => {
      const token = localStorage.getItem('authToken');
      const userData = localStorage.getItem('userData');
      
      if (token && userData) {
        try {
          setUser(JSON.parse(userData));
          // Optionally verify token with backend
          // const result = await apiService.getCurrentUser();
          // if (result.success) {
          //   setUser(result.user);
          // }
        } catch (error) {
          console.error('Error parsing user data:', error);
          localStorage.removeItem('authToken');
          localStorage.removeItem('userData');
        }
      }
      setLoading(false);
    };
    
    initAuth();
  }, []);

  const login = async (credentials) => {
    try {
      // Map React form fields to Flask expected fields
      const flaskCredentials = {
        username_or_email: credentials.usernameOrEmail,
        password: credentials.password,
        remember_me: credentials.rememberMe
      };
      
      const result = await apiService.login(flaskCredentials);
      
      if (result.success) {
        // Flask uses session-based auth, so we'll create a mock token
        const mockToken = btoa(`${Date.now()}-${Math.random()}`);
        const userData = {
          username: credentials.usernameOrEmail,
          firstName: result.data?.first_name || '',
          lastName: result.data?.last_name || '',
          email: result.data?.email || credentials.usernameOrEmail
        };
        
        localStorage.setItem('authToken', mockToken);
        localStorage.setItem('userData', JSON.stringify(userData));
        setUser(userData);
        
        return { success: true };
      } else {
        return { success: false, error: result.error };
      }
    } catch (error) {
      console.error('Login error:', error);
      return { success: false, error: error.message };
    }
  };

  const register = async (userData) => {
    try {
      // Map React form fields to Flask expected fields
      const flaskUserData = {
        username: userData.username,
        email: userData.email,
        password: userData.password,
        confirm_password: userData.password, // React handles confirmation client-side
        first_name: userData.firstName || '',
        last_name: userData.lastName || ''
      };
      
      const result = await apiService.register(flaskUserData);
      
      if (result.success) {
        // Flask registration doesn't auto-login, so we'll just return success
        // User will need to login after registration
        return { success: true };
      } else {
        return { success: false, error: result.error };
      }
    } catch (error) {
      console.error('Registration error:', error);
      return { success: false, error: error.message };
    }
  };

  const logout = async () => {
    try {
      await apiService.logout();
    } catch (error) {
      console.error('Logout error:', error);
      // Continue with local logout even if API call fails
    }
    
    localStorage.removeItem('authToken');
    localStorage.removeItem('userData');
    setUser(null);
  };

  const value = {
    user,
    login,
    register,
    logout,
    loading,
    isAuthenticated: !!user,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};
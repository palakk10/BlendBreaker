
import { createContext, useState, useEffect, useContext } from 'react';
import { api } from '../services/api';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);

  const [token, setToken] = useState(() => {
    return localStorage.getItem('token') || null;
  });

  const [authReady, setAuthReady] = useState(false);

  // Check whether a user is logged in
  useEffect(() => {
    const validateSession = async () => {
      if (!token) {
        setUser(null);
        setAuthReady(true);
        return;
      }

      try {
        api.defaults.headers.common['Authorization'] = `Bearer ${token}`;

        // Validate token using protected backend endpoint
        await api.get('/history');

        const savedUser = {
          name: localStorage.getItem('name') || '',
          email: localStorage.getItem('email') || '',
          role: localStorage.getItem('role') || 'user'
        };

        setUser(savedUser);

      } catch (error) {
        if (
          error.response?.status === 401 ||
          error.response?.status === 403
        ) {
          logout();
        } else {
          // Keep existing session if backend is temporarily unavailable
          const savedUser = {
            name: localStorage.getItem('name') || '',
            email: localStorage.getItem('email') || '',
            role: localStorage.getItem('role') || 'user'
          };

          setUser(savedUser);
        }
      } finally {
        setAuthReady(true);
      }
    };

    validateSession();
  }, [token]);

  // Login function
  const login = async (email, password) => {
    const formData = new URLSearchParams();

    formData.append('username', email);
    formData.append('password', password);

    const response = await api.post('/login', formData);

    const userData = {
      name: response.data.name,
      email: response.data.email,
      role: response.data.role || 'user'
    };

    const newToken = response.data.access_token;

    // Save login details
    localStorage.setItem('token', newToken);
    localStorage.setItem('name', userData.name);
    localStorage.setItem('email', userData.email);
    localStorage.setItem('role', userData.role);

    api.defaults.headers.common['Authorization'] =
      `Bearer ${newToken}`;

    setUser(userData);
    setToken(newToken);
    setAuthReady(true);

    return userData;
  };

  // Logout function
  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('name');
    localStorage.removeItem('email');
    localStorage.removeItem('role');

    delete api.defaults.headers.common['Authorization'];

    setToken(null);
    setUser(null);
    setAuthReady(true);
  };

  const isAdmin = user?.role === 'admin';

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        login,
        logout,
        authReady,
        isAdmin
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);

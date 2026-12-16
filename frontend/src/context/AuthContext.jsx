
import { createContext, useState, useEffect, useContext } from 'react';
import { api } from '../services/api';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(() => {
    return localStorage.getItem('token') || null;
  });
  const [authReady, setAuthReady] = useState(false);

  useEffect(() => {
    const validateSession = async () => {
      if (!token) {
        setUser(null);
        setAuthReady(true);
        return;
      }

      try {
        api.defaults.headers.common['Authorization'] = `Bearer ${token}`;

        // Protected endpoint se token validate karo.
        const response = await api.get('/history');

        setUser({
          name: localStorage.getItem('name'),
          email: localStorage.getItem('email'),
        });
      } catch (error) {
        if (error.response?.status === 401) {
          localStorage.removeItem('token');
          localStorage.removeItem('name');
          localStorage.removeItem('email');

          delete api.defaults.headers.common['Authorization'];

          setToken(null);
          setUser(null);
        }
      } finally {
        setAuthReady(true);
      }
    };

    validateSession();
  }, [token]);

  const login = async (email, password) => {
    const formData = new URLSearchParams();
    formData.append('username', email);
    formData.append('password', password);

    const res = await api.post('/login', formData);

    localStorage.setItem('token', res.data.access_token);
    localStorage.setItem('name', res.data.name);
    localStorage.setItem('email', res.data.email);

    api.defaults.headers.common['Authorization'] =
      `Bearer ${res.data.access_token}`;

    setUser({
      name: res.data.name,
      email: res.data.email,
    });

    setToken(res.data.access_token);
  };

  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('name');
    localStorage.removeItem('email');

    delete api.defaults.headers.common['Authorization'];

    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{ user, token, login, logout, authReady }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);

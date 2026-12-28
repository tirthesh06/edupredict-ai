import React, { createContext, useContext, useState, useEffect } from 'react';
import api from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem('edupredict_user');
      return saved ? JSON.parse(saved) : null;
    } catch {
      return null;
    }
  });
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem('edupredict_token');
    if (token && !user) {
      api.get('/auth/me')
        .then((res) => {
          setUser(res.data);
          localStorage.setItem('edupredict_user', JSON.stringify(res.data));
        })
        .catch(() => {
          localStorage.removeItem('edupredict_token');
          localStorage.removeItem('edupredict_user');
          setUser(null);
        });
    }
  }, []);

  const login = async (email, password) => {
    setLoading(true);
    try {
      const res = await api.post('/auth/login', { email, password });
      localStorage.setItem('edupredict_token', res.data.access_token);
      localStorage.setItem('edupredict_user', JSON.stringify(res.data.user));
      setUser(res.data.user);
      return res.data.user;
    } finally {
      setLoading(false);
    }
  };

  const register = async (payload) => {
    setLoading(true);
    try {
      const res = await api.post('/auth/register', payload);
      localStorage.setItem('edupredict_token', res.data.access_token);
      localStorage.setItem('edupredict_user', JSON.stringify(res.data.user));
      setUser(res.data.user);
      return res.data.user;
    } finally {
      setLoading(false);
    }
  };

  const logout = () => {
    localStorage.removeItem('edupredict_token');
    localStorage.removeItem('edupredict_user');
    setUser(null);
  };

  const getHomeRoute = (role) => {
    if (role === 'admin') return '/admin/overview';
    if (role === 'consultant') return '/consultant/dashboard';
    return '/student/dashboard';
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout, getHomeRoute }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}

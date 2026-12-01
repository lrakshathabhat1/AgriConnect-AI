import React from 'react';
import { Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function ProtectedRoute({ children, allowedRoles }) {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="container" style={{ padding: '48px 20px', textAlign: 'center' }}>
        Loading your AgriConnect AI session...
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  if (allowedRoles && !allowedRoles.includes(user.role)) {
    const fallback =
      user.role === 'farmer'
        ? '/farmer/dashboard'
        : user.role === 'buyer'
          ? '/buyer/dashboard'
          : '/admin';
    return <Navigate to={fallback} replace />;
  }

  return children;
}

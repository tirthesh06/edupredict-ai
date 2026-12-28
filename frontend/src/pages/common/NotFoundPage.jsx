import React from 'react';
import { Link } from 'react-router-dom';
import PublicLayout from '../../layouts/PublicLayout';

export default function NotFoundPage() {
  return (
    <PublicLayout>
      <div className="min-h-[70vh] flex flex-col items-center justify-center text-center px-4">
        <p className="text-6xl font-extrabold text-navy-900">404</p>
        <h1 className="text-xl font-bold text-slate-800 mt-3">Page Not Found</h1>
        <p className="text-sm text-slate-500 mt-1 max-w-md">
          The requested route does not exist in EduPredict AI.
        </p>
        <Link to="/" className="mt-6 px-5 py-2.5 rounded-lg bg-blue-600 text-white text-sm font-semibold hover:bg-blue-700">
          Return to Home
        </Link>
      </div>
    </PublicLayout>
  );
}

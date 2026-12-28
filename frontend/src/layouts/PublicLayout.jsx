import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Sun, Moon, Menu, X } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import BrandLogo from '../components/BrandLogo';

export default function PublicLayout({ children }) {
  const { user, getHomeRoute } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <div className="min-h-screen flex flex-col bg-white text-slate-900">
      <header className="border-b border-slate-200 bg-white/95 backdrop-blur sticky top-0 z-30">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-2">
          <Link to="/" className="flex items-center shrink-0">
            <BrandLogo subtitle="Research Platform" />
          </Link>

          <nav className="hidden md:flex items-center gap-7 text-sm font-medium text-slate-600">
            <Link to="/" className="hover:text-navy-900">Home</Link>
            <Link to="/about" className="hover:text-navy-900">About Project</Link>
            <Link to="/contact" className="hover:text-navy-900">Contact</Link>
          </nav>

          <div className="flex items-center gap-1.5 sm:gap-3 shrink-0">
            <button
              type="button"
              onClick={toggleTheme}
              aria-label="Toggle Dark/Light Mode"
              className={`p-1.5 sm:p-2 rounded-lg border transition-colors ${
                theme === 'dark'
                  ? 'border-slate-700 bg-slate-800 text-amber-400 hover:bg-slate-700'
                  : 'border-slate-300 bg-slate-100 text-slate-900 hover:bg-slate-200'
              }`}
              title={theme === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
            >
              {theme === 'dark' ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-slate-900" />}
            </button>
            {user ? (
              <Link
                to={getHomeRoute(user.role)}
                className="px-2.5 sm:px-4 py-1.5 sm:py-2 rounded-lg bg-blue-600 text-white text-xs sm:text-sm font-semibold hover:bg-blue-700 transition-colors"
              >
                Dashboard
              </Link>
            ) : (
              <>
                <Link
                  to="/login"
                  className="px-2.5 sm:px-4 py-1.5 sm:py-2 rounded-lg text-xs sm:text-sm font-semibold text-navy-900 hover:bg-slate-100 transition-colors"
                >
                  Login
                </Link>
                <Link
                  to="/register"
                  className="px-2.5 sm:px-4 py-1.5 sm:py-2 rounded-lg bg-blue-600 text-white text-xs sm:text-sm font-semibold hover:bg-blue-700 transition-colors"
                >
                  Register
                </Link>
              </>
            )}
            <button
              type="button"
              onClick={() => setMobileMenuOpen((v) => !v)}
              aria-label="Toggle Navigation Menu"
              className={`md:hidden p-1.5 rounded-lg border transition-colors ${
                theme === 'dark'
                  ? 'border-slate-700 bg-slate-800 text-slate-100 hover:bg-slate-700'
                  : 'border-slate-300 bg-slate-100 text-slate-900 hover:bg-slate-200'
              }`}
            >
              {mobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
          </div>
        </div>
        {mobileMenuOpen && (
          <nav className="md:hidden border-t border-slate-200 bg-white px-4 py-3 flex flex-col gap-2 text-sm font-medium text-slate-700">
            <Link to="/" onClick={() => setMobileMenuOpen(false)} className="py-1.5 hover:text-blue-600">Home</Link>
            <Link to="/about" onClick={() => setMobileMenuOpen(false)} className="py-1.5 hover:text-blue-600">About Project</Link>
            <Link to="/contact" onClick={() => setMobileMenuOpen(false)} className="py-1.5 hover:text-blue-600">Contact</Link>
          </nav>
        )}
      </header>

      <main className="flex-1">{children}</main>

      <footer className="bg-navy-900 text-slate-200 py-10 border-t border-slate-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col md:flex-row items-center justify-between gap-4 text-xs">
          <div>
            <BrandLogo darkBg />
            <p className="text-slate-300 mt-2">
              A Distributed Admission Consulting Analytics Platform for Indian Students Using Apache Spark.
            </p>
          </div>
          <div className="flex gap-6">
            <Link to="/about" className="hover:text-white">Methodology</Link>
            <Link to="/contact" className="hover:text-white">Contact</Link>
            <Link to="/login" className="hover:text-white">Portals</Link>
          </div>
        </div>
      </footer>
    </div>
  );
}

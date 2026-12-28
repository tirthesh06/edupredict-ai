import React, { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import {
  LayoutDashboard, Users, UserPlus, Building2, Database, BarChart3,
  FileText, Settings, Bell, HelpCircle, LogOut, Menu, X, Brain,
  Sparkles, Scale, TrendingUp, History, Bookmark, GraduationCap, UserCheck, Sun, Moon
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import BrandLogo from '../components/BrandLogo';

const NAV_BY_ROLE = {
  admin: [
    { to: '/admin/overview', label: 'Admin Overview', icon: LayoutDashboard },
    { to: '/admin/students', label: 'Student Management', icon: Users },
    { to: '/admin/consultants', label: 'Consultant Management', icon: UserCheck },
    { to: '/admin/colleges', label: 'College Management', icon: Building2 },
    { to: '/admin/datasets', label: 'Admission Datasets', icon: Database },
    { to: '/admin/cutoffs', label: 'Cutoff Datasets', icon: TrendingUp },
    { to: '/admin/analytics', label: 'Analytics & Spark', icon: BarChart3 },
    { to: '/admin/reports', label: 'Reports & Export', icon: FileText },
    { to: '/admin/settings', label: 'System Settings', icon: Settings },
  ],
  consultant: [
    { to: '/consultant/dashboard', label: 'Consultant Dashboard', icon: LayoutDashboard },
    { to: '/consultant/students', label: 'Student List', icon: Users },
    { to: '/consultant/students/new', label: 'Student Registration', icon: UserPlus },
    { to: '/consultant/prediction', label: 'Admission Prediction', icon: Brain },
    { to: '/consultant/recommendations', label: 'Recommendations', icon: Sparkles },
    { to: '/consultant/compare', label: 'Compare Colleges', icon: Scale },
    { to: '/consultant/cutoffs', label: 'Cutoff Analytics', icon: TrendingUp },
    { to: '/consultant/history', label: 'Counselling History', icon: History },
    { to: '/consultant/reports', label: 'Reports', icon: FileText },
  ],
  student: [
    { to: '/student/dashboard', label: 'Student Dashboard', icon: LayoutDashboard },
    { to: '/student/profile', label: 'My Profile', icon: Users },
    { to: '/student/academics', label: 'Academic Details', icon: GraduationCap },
    { to: '/student/prediction', label: 'Admission Prediction', icon: Brain },
    { to: '/student/recommendations', label: 'Recommended Colleges', icon: Sparkles },
    { to: '/student/compare', label: 'Compare Colleges', icon: Scale },
    { to: '/student/saved', label: 'Saved Colleges', icon: Bookmark },
    { to: '/student/history', label: 'Admission History', icon: History },
  ],
};

const COMMON_NAV = [
  { to: '/notifications', label: 'Notifications', icon: Bell },
  { to: '/settings', label: 'User Settings', icon: Settings },
  { to: '/support', label: 'Help & Support', icon: HelpCircle },
];

export default function DashboardLayout({ title, children }) {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const location = useLocation();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const navItems = NAV_BY_ROLE[user?.role] || NAV_BY_ROLE.student;

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="min-h-screen bg-slate-50 flex">
      {/* Mobile overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 bg-slate-900/50 z-30 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed lg:static inset-y-0 left-0 z-40 w-64 bg-navy-900 text-white flex flex-col transition-transform duration-200 ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
        }`}
      >
        <div className="h-16 px-5 flex items-center justify-between border-b border-white/10">
          <Link to="/" className="flex items-center">
            <BrandLogo darkBg subtitle={`${user?.role || 'user'} Portal`} />
          </Link>
          <button className="lg:hidden text-slate-300" onClick={() => setSidebarOpen(false)}>
            <X className="w-5 h-5" />
          </button>
        </div>

        <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1">
          <p className="px-3 text-[10px] font-semibold uppercase tracking-wider text-slate-400 mb-2">
            Portal Navigation
          </p>
          {navItems.map((item) => {
            const Icon = item.icon;
            const active = location.pathname === item.to;
            return (
              <Link
                key={item.to}
                to={item.to}
                onClick={() => setSidebarOpen(false)}
                className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                  active
                    ? 'bg-blue-600 text-white shadow-sm'
                    : 'text-slate-300 hover:bg-white/10 hover:text-white'
                }`}
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span>{item.label}</span>
              </Link>
            );
          })}

          <div className="pt-4 mt-4 border-t border-white/10">
            <p className="px-3 text-[10px] font-semibold uppercase tracking-wider text-slate-400 mb-2">
              General
            </p>
            {COMMON_NAV.map((item) => {
              const Icon = item.icon;
              const active = location.pathname === item.to;
              return (
                <Link
                  key={item.to}
                  to={item.to}
                  onClick={() => setSidebarOpen(false)}
                  className={`flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                    active
                      ? 'bg-blue-600 text-white'
                      : 'text-slate-300 hover:bg-white/10 hover:text-white'
                  }`}
                >
                  <Icon className="w-4 h-4 shrink-0" />
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </div>
        </nav>

        <div className="p-4 border-t border-white/10">
          <div className="flex items-center gap-3 mb-3">
            <div className="w-9 h-9 rounded-full bg-blue-500/20 border border-blue-400/30 flex items-center justify-center text-sm font-bold text-blue-200">
              {user?.full_name?.charAt(0) || 'U'}
            </div>
            <div className="min-w-0">
              <p className="text-xs font-semibold truncate">{user?.full_name}</p>
              <p className="text-[11px] text-slate-400 truncate">{user?.email}</p>
            </div>
          </div>
          <button
            onClick={handleLogout}
            className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-lg bg-white/10 hover:bg-red-500/20 text-xs font-medium text-slate-200 hover:text-red-200 transition-colors"
          >
            <LogOut className="w-3.5 h-3.5" />
            Sign Out
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-16 bg-white border-b border-slate-200 px-4 lg:px-8 flex items-center justify-between sticky top-0 z-20">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden p-2 rounded-lg text-slate-600 hover:bg-slate-100"
            >
              <Menu className="w-5 h-5" />
            </button>
            <h1 className="text-lg font-bold text-navy-900 truncate">{title}</h1>
          </div>

          <div className="flex items-center gap-3">
            <span className="hidden sm:inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium bg-blue-50 text-blue-700 border border-blue-200">
              Apache Spark + ML Engine
            </span>
            <button
              type="button"
              onClick={toggleTheme}
              aria-label="Toggle Dark/Light Mode"
              className={`p-2 rounded-lg border transition-colors ${
                theme === 'dark'
                  ? 'border-slate-700 bg-slate-800 text-amber-400 hover:bg-slate-700'
                  : 'border-slate-300 bg-slate-100 text-slate-900 hover:bg-slate-200'
              }`}
              title={theme === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
            >
              {theme === 'dark' ? <Sun className="w-5 h-5 text-amber-400" /> : <Moon className="w-5 h-5 text-slate-900" />}
            </button>
            <Link
              to="/notifications"
              className="p-2 rounded-lg text-slate-500 hover:bg-slate-100 hover:text-navy-900"
              title="Notifications"
            >
              <Bell className="w-5 h-5" />
            </Link>
          </div>
        </header>

        <main className="flex-1 p-4 lg:p-8 max-w-7xl w-full mx-auto">
          {children}
        </main>
      </div>
    </div>
  );
}

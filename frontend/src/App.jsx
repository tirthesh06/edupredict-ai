import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { ThemeProvider } from './context/ThemeContext';
import ProtectedRoute from './components/ProtectedRoute';

// Public Pages (5)
import LandingPage from './pages/public/LandingPage';
import AboutPage from './pages/public/AboutPage';
import LoginPage from './pages/public/LoginPage';
import RegisterPage from './pages/public/RegisterPage';
import ContactPage from './pages/public/ContactPage';

// Admin Pages (9)
import AdminOverviewPage from './pages/admin/AdminOverviewPage';
import AdminStudentsPage from './pages/admin/AdminStudentsPage';
import AdminConsultantsPage from './pages/admin/AdminConsultantsPage';
import AdminCollegesPage from './pages/admin/AdminCollegesPage';
import AdminDatasetsPage from './pages/admin/AdminDatasetsPage';
import AdminCutoffsPage from './pages/admin/AdminCutoffsPage';
import AdminAnalyticsPage from './pages/admin/AdminAnalyticsPage';
import AdminSettingsPage from './pages/admin/AdminSettingsPage';

// Consultant Pages (10)
import ConsultantDashboardPage from './pages/consultant/ConsultantDashboardPage';
import ConsultantStudentListPage from './pages/consultant/ConsultantStudentListPage';
import ConsultantStudentRegisterPage from './pages/consultant/ConsultantStudentRegisterPage';
import ConsultantStudentProfilePage from './pages/consultant/ConsultantStudentProfilePage';
import CounsellingHistoryPage from './pages/consultant/CounsellingHistoryPage';

// Student Pages (8)
import StudentDashboardPage from './pages/student/StudentDashboardPage';
import StudentProfilePage from './pages/student/StudentProfilePage';
import StudentAcademicsPage from './pages/student/StudentAcademicsPage';
import SavedCollegesPage from './pages/student/SavedCollegesPage';
import StudentHistoryPage from './pages/student/StudentHistoryPage';

// Shared Feature Pages
import AdmissionPredictionPage from './pages/shared/AdmissionPredictionPage';
import CollegeRecommendationsPage from './pages/shared/CollegeRecommendationsPage';
import CollegeComparisonPage from './pages/shared/CollegeComparisonPage';
import CutoffAnalyticsPage from './pages/shared/CutoffAnalyticsPage';
import ReportsPage from './pages/shared/ReportsPage';

// Common Pages (4)
import NotificationsPage from './pages/common/NotificationsPage';
import UserSettingsPage from './pages/common/UserSettingsPage';
import HelpSupportPage from './pages/common/HelpSupportPage';
import NotFoundPage from './pages/common/NotFoundPage';

export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <BrowserRouter>
        <Routes>
          {/* Public Routes (1-5) */}
          <Route path="/" element={<LandingPage />} />
          <Route path="/about" element={<AboutPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/contact" element={<ContactPage />} />

          {/* Admin Routes (6-14) */}
          <Route path="/admin/overview" element={<ProtectedRoute allowedRoles={['admin']}><AdminOverviewPage /></ProtectedRoute>} />
          <Route path="/admin/students" element={<ProtectedRoute allowedRoles={['admin']}><AdminStudentsPage /></ProtectedRoute>} />
          <Route path="/admin/consultants" element={<ProtectedRoute allowedRoles={['admin']}><AdminConsultantsPage /></ProtectedRoute>} />
          <Route path="/admin/colleges" element={<ProtectedRoute allowedRoles={['admin']}><AdminCollegesPage /></ProtectedRoute>} />
          <Route path="/admin/datasets" element={<ProtectedRoute allowedRoles={['admin']}><AdminDatasetsPage /></ProtectedRoute>} />
          <Route path="/admin/cutoffs" element={<ProtectedRoute allowedRoles={['admin']}><AdminCutoffsPage /></ProtectedRoute>} />
          <Route path="/admin/analytics" element={<ProtectedRoute allowedRoles={['admin']}><AdminAnalyticsPage /></ProtectedRoute>} />
          <Route path="/admin/reports" element={<ProtectedRoute allowedRoles={['admin']}><ReportsPage /></ProtectedRoute>} />
          <Route path="/admin/settings" element={<ProtectedRoute allowedRoles={['admin']}><AdminSettingsPage /></ProtectedRoute>} />

          {/* Consultant Routes (15-24) */}
          <Route path="/consultant/dashboard" element={<ProtectedRoute allowedRoles={['consultant', 'admin']}><ConsultantDashboardPage /></ProtectedRoute>} />
          <Route path="/consultant/students" element={<ProtectedRoute allowedRoles={['consultant', 'admin']}><ConsultantStudentListPage /></ProtectedRoute>} />
          <Route path="/consultant/students/new" element={<ProtectedRoute allowedRoles={['consultant', 'admin']}><ConsultantStudentRegisterPage /></ProtectedRoute>} />
          <Route path="/consultant/students/:id" element={<ProtectedRoute allowedRoles={['consultant', 'admin']}><ConsultantStudentProfilePage /></ProtectedRoute>} />
          <Route path="/consultant/prediction" element={<ProtectedRoute allowedRoles={['consultant', 'admin']}><AdmissionPredictionPage /></ProtectedRoute>} />
          <Route path="/consultant/recommendations" element={<ProtectedRoute allowedRoles={['consultant', 'admin']}><CollegeRecommendationsPage /></ProtectedRoute>} />
          <Route path="/consultant/compare" element={<ProtectedRoute allowedRoles={['consultant', 'admin']}><CollegeComparisonPage /></ProtectedRoute>} />
          <Route path="/consultant/cutoffs" element={<ProtectedRoute allowedRoles={['consultant', 'admin']}><CutoffAnalyticsPage /></ProtectedRoute>} />
          <Route path="/consultant/history" element={<ProtectedRoute allowedRoles={['consultant', 'admin']}><CounsellingHistoryPage /></ProtectedRoute>} />
          <Route path="/consultant/reports" element={<ProtectedRoute allowedRoles={['consultant', 'admin']}><ReportsPage /></ProtectedRoute>} />

          {/* Student Routes (25-32) */}
          <Route path="/student/dashboard" element={<ProtectedRoute allowedRoles={['student', 'admin']}><StudentDashboardPage /></ProtectedRoute>} />
          <Route path="/student/profile" element={<ProtectedRoute allowedRoles={['student', 'admin']}><StudentProfilePage /></ProtectedRoute>} />
          <Route path="/student/academics" element={<ProtectedRoute allowedRoles={['student', 'admin']}><StudentAcademicsPage /></ProtectedRoute>} />
          <Route path="/student/prediction" element={<ProtectedRoute allowedRoles={['student', 'admin']}><AdmissionPredictionPage /></ProtectedRoute>} />
          <Route path="/student/recommendations" element={<ProtectedRoute allowedRoles={['student', 'admin']}><CollegeRecommendationsPage /></ProtectedRoute>} />
          <Route path="/student/compare" element={<ProtectedRoute allowedRoles={['student', 'admin']}><CollegeComparisonPage /></ProtectedRoute>} />
          <Route path="/student/saved" element={<ProtectedRoute allowedRoles={['student', 'admin']}><SavedCollegesPage /></ProtectedRoute>} />
          <Route path="/student/history" element={<ProtectedRoute allowedRoles={['student', 'admin']}><StudentHistoryPage /></ProtectedRoute>} />

          {/* Common Routes (33-36) */}
          <Route path="/notifications" element={<ProtectedRoute allowedRoles={['admin', 'consultant', 'student']}><NotificationsPage /></ProtectedRoute>} />
          <Route path="/settings" element={<ProtectedRoute allowedRoles={['admin', 'consultant', 'student']}><UserSettingsPage /></ProtectedRoute>} />
          <Route path="/support" element={<ProtectedRoute allowedRoles={['admin', 'consultant', 'student']}><HelpSupportPage /></ProtectedRoute>} />
          <Route path="*" element={<NotFoundPage />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
    </ThemeProvider>
  );
}

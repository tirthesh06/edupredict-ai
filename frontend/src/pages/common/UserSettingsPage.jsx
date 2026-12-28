import React from 'react';
import DashboardLayout from '../../layouts/DashboardLayout';
import { useAuth } from '../../context/AuthContext';

export default function UserSettingsPage() {
  const { user } = useAuth();
  return (
    <DashboardLayout title="User Settings">
      <div className="max-w-2xl bg-white border border-slate-200 rounded-xl p-6 shadow-sm space-y-4">
        <h2 className="text-base font-bold text-navy-900">Account Information</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
          <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
            <span className="text-slate-500">Full Name</span>
            <p className="font-bold text-navy-900 mt-0.5">{user?.full_name}</p>
          </div>
          <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
            <span className="text-slate-500">Email</span>
            <p className="font-bold text-navy-900 mt-0.5">{user?.email}</p>
          </div>
          <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
            <span className="text-slate-500">Role</span>
            <p className="font-bold text-blue-600 uppercase mt-0.5">{user?.role}</p>
          </div>
          <div className="p-3 rounded-lg bg-slate-50 border border-slate-200">
            <span className="text-slate-500">Authentication</span>
            <p className="font-bold text-emerald-700 mt-0.5">JWT Bearer Active</p>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}

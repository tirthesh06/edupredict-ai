import React, { useState, useEffect } from 'react';
import { UserCheck, MapPin } from 'lucide-react';
import DashboardLayout from '../../layouts/DashboardLayout';
import { LoadingSpinner } from '../../components/UI';
import api from '../../services/api';

export default function AdminConsultantsPage() {
  const [consultants, setConsultants] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get('/consultants')
      .then((res) => setConsultants(res.data || []))
      .finally(() => setLoading(false));
  }, []);

  return (
    <DashboardLayout title="Consultant Management">
      {loading ? (
        <LoadingSpinner />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
          {consultants.map((c) => (
            <div key={c.id} className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
              <div className="flex items-center gap-3 mb-3">
                <div className="p-2.5 rounded-lg bg-blue-50 text-blue-600">
                  <UserCheck className="w-5 h-5" />
                </div>
                <div>
                  <h3 className="text-sm font-bold text-navy-900">{c.full_name}</h3>
                  <p className="text-xs text-slate-500">{c.email}</p>
                </div>
              </div>
              <p className="text-xs font-medium text-slate-700">{c.specialization}</p>
              <div className="mt-3 pt-3 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
                <span className="flex items-center gap-1"><MapPin className="w-3.5 h-3.5" /> {c.city}, {c.state}</span>
                <span className="font-semibold text-navy-900">{c.active_students_count} Students</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </DashboardLayout>
  );
}

import React, { useState } from 'react';
import { Save, CheckCircle2 } from 'lucide-react';
import DashboardLayout from '../../layouts/DashboardLayout';

export default function AdminSettingsPage() {
  const [saved, setSaved] = useState(false);
  const [settings, setSettings] = useState({
    platformName: 'EduPredict AI',
    defaultExam: 'MHT CET',
    dataRetentionDays: 365,
    enableDemoBadge: true,
  });

  const handleSave = (e) => {
    e.preventDefault();
    setSaved(true);
    setTimeout(() => setSaved(false), 3000);
  };

  return (
    <DashboardLayout title="System Settings">
      <div className="max-w-2xl bg-white border border-slate-200 rounded-xl p-6 shadow-sm">
        <h2 className="text-base font-bold text-navy-900 mb-4">Platform Configuration</h2>
        <form onSubmit={handleSave} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Platform Name</label>
            <input
              value={settings.platformName}
              onChange={(e) => setSettings({ ...settings, platformName: e.target.value })}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Default Entrance Examination</label>
            <select
              value={settings.defaultExam}
              onChange={(e) => setSettings({ ...settings, defaultExam: e.target.value })}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg bg-white"
            >
              <option>MHT CET</option>
              <option>JEE Main</option>
              <option>JEE Advanced</option>
              <option>NEET</option>
              <option>CUET</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Audit &amp; Prediction Retention (Days)</label>
            <input
              type="number"
              value={settings.dataRetentionDays}
              onChange={(e) => setSettings({ ...settings, dataRetentionDays: e.target.value })}
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded-lg"
            />
          </div>
          <label className="flex items-center gap-2 text-xs font-medium text-slate-700">
            <input
              type="checkbox"
              checked={settings.enableDemoBadge}
              onChange={(e) => setSettings({ ...settings, enableDemoBadge: e.target.checked })}
            />
            Display SYNTHETIC_DEMO provenance badge on demonstration datasets
          </label>
          <button type="submit" className="px-4 py-2 rounded-lg bg-navy-900 text-white text-sm font-semibold flex items-center gap-2">
            <Save className="w-4 h-4" />
            Save Settings
          </button>
          {saved && (
            <p className="text-xs text-emerald-700 flex items-center gap-1 font-medium">
              <CheckCircle2 className="w-4 h-4" /> Settings saved for this session.
            </p>
          )}
        </form>
      </div>
    </DashboardLayout>
  );
}

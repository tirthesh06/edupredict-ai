import React from 'react';
import { AlertTriangle, Loader2, Info } from 'lucide-react';

export function KpiCard({ title, value, subtitle, icon: Icon, accent = 'blue' }) {
  const accentMap = {
    blue: 'bg-blue-50 text-blue-700',
    navy: 'bg-slate-100 text-navy-900',
    emerald: 'bg-emerald-50 text-emerald-700',
    amber: 'bg-amber-50 text-amber-700',
    indigo: 'bg-indigo-50 text-indigo-700',
  };
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm hover:shadow-md transition-shadow">
      <div className="flex items-start justify-between gap-2">
        <div className="min-w-0">
          <p className="text-xs font-semibold uppercase tracking-wider text-slate-500 leading-snug">{title}</p>
          <p className="mt-2 text-2xl font-bold text-navy-900">{value}</p>
          {subtitle && <p className="mt-1 text-xs text-slate-500">{subtitle}</p>}
        </div>
        {Icon && (
          <div className={`p-2.5 rounded-lg shrink-0 ${accentMap[accent] || accentMap.blue}`}>
            <Icon className="w-5 h-5" />
          </div>
        )}
      </div>
    </div>
  );
}

export function TierBadge({ tier }) {
  const styles = {
    Dream: 'bg-indigo-50 text-indigo-700 border-indigo-200',
    Target: 'bg-blue-50 text-blue-700 border-blue-200',
    Safe: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  };
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold border ${styles[tier] || 'bg-slate-100 text-slate-700'}`}>
      {tier}
    </span>
  );
}

export function LoadingSpinner({ label = 'Loading data...' }) {
  return (
    <div className="flex flex-col items-center justify-center py-12 text-slate-500">
      <Loader2 className="w-7 h-7 animate-spin text-blue-600 mb-2" />
      <p className="text-sm font-medium">{label}</p>
    </div>
  );
}

export function EmptyState({ title = 'No records found', description = 'Try adjusting your filters or adding a new entry.' }) {
  return (
    <div className="bg-white border border-dashed border-slate-300 rounded-xl p-10 text-center">
      <Info className="w-8 h-8 text-slate-400 mx-auto mb-2" />
      <h3 className="text-sm font-semibold text-slate-800">{title}</h3>
      <p className="text-xs text-slate-500 mt-1">{description}</p>
    </div>
  );
}

export function DisclaimerBanner({ text }) {
  return (
    <div className="bg-amber-50 border border-amber-200 rounded-lg p-3.5 flex items-start gap-3 text-amber-900 text-xs">
      <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
      <div>
        <span className="font-semibold">Research & Prediction Disclaimer: </span>
        {text || 'All predictions, cutoff trends, and college tiers are statistical estimates generated on clearly labelled SYNTHETIC_DEMO data and trained ML models. They do not guarantee admission.'}
      </div>
    </div>
  );
}

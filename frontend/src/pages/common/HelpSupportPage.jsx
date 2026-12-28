import React from 'react';
import DashboardLayout from '../../layouts/DashboardLayout';

export default function HelpSupportPage() {
  return (
    <DashboardLayout title="Help & Support">
      <div className="max-w-3xl space-y-4">
        {[
          {
            q: 'How are Dream, Target, and Safe colleges classified?',
            a: 'Colleges are classified using the trained ML admission probability, your rank relative to 2025 category closing ranks, annual budget compatibility, and hostel availability. Safe requires >= 72% estimated probability and budget/hostel eligibility.',
          },
          {
            q: 'Does EduPredict AI guarantee college admission?',
            a: 'No. All probabilities and cutoff ranges are statistical estimates based on historical/synthetic data and do not guarantee seat allotment in CAP, JoSAA, MCC, or CSAS.',
          },
          {
            q: 'How is Apache Spark integrated?',
            a: 'PySpark SQL, MLlib, and Structured Streaming jobs are defined in spark/jobs/run_spark_pipeline.py. If PySpark/Java is not installed locally, the Admin Analytics page honestly reports NOT_RUN and provides setup instructions.',
          },
        ].map((faq) => (
          <div key={faq.q} className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
            <h3 className="text-sm font-bold text-navy-900">{faq.q}</h3>
            <p className="text-xs text-slate-600 mt-1.5 leading-relaxed">{faq.a}</p>
          </div>
        ))}
      </div>
    </DashboardLayout>
  );
}

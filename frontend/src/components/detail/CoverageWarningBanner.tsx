import React from 'react';
import type { DataCoverageDetail } from '../../api/types';
import { AlertCircle, CheckCircle2, XCircle, Database } from 'lucide-react';

interface CoverageWarningBannerProps {
  coverageDetail: DataCoverageDetail;
}

export const CoverageWarningBanner: React.FC<CoverageWarningBannerProps> = ({
  coverageDetail,
}) => {
  const pct = Math.round(coverageDetail.data_coverage_percentage || 0);

  const components = [
    { label: 'Sanction Record', available: coverageDetail.sanction_data_available },
    { label: 'Expenditure Record', available: coverageDetail.expenditure_data_available },
    { label: 'Completion Record', available: coverageDetail.completion_data_available },
    { label: 'Vendor Record', available: coverageDetail.vendor_data_available },
    { label: 'Evidence Image', available: coverageDetail.evidence_data_available },
  ];

  return (
    <div className="p-4 rounded-xl border border-slate-200 bg-white shadow-xs space-y-3">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <Database size={16} className="text-cyan-700 shrink-0" aria-hidden="true" />
          <h3 className="text-xs font-bold text-slate-900">
            Record Coverage &amp; Data Availability: {pct}%
          </h3>
        </div>
        {pct < 100 && (
          <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-slate-100 text-slate-600 border border-slate-200">
            Incomplete Record Set
          </span>
        )}
      </div>

      {/* 5 Component Indicators */}
      <div className="grid grid-cols-2 sm:grid-cols-5 gap-2">
        {components.map((c, i) => (
          <div
            key={i}
            className={`p-2 rounded border text-xs font-mono flex items-center gap-1.5 ${
              c.available
                ? 'bg-emerald-50 text-emerald-800 border-emerald-200'
                : 'bg-slate-100 text-slate-500 border-slate-200'
            }`}
          >
            {c.available ? (
              <CheckCircle2 size={13} className="text-emerald-600 shrink-0" />
            ) : (
              <XCircle size={13} className="text-slate-400 shrink-0" />
            )}
            <span className="truncate text-[11px]">{c.label}</span>
          </div>
        ))}
      </div>

      {/* Neutral Warning Note */}
      {pct < 100 && (
        <div className="flex items-start gap-2 p-2.5 rounded bg-slate-50 border border-slate-200 text-xs text-slate-600 leading-relaxed">
          <AlertCircle size={14} className="text-slate-500 shrink-0 mt-0.5" aria-hidden="true" />
          <p>
            <span className="text-slate-800 font-semibold">Data Gap Advisory:</span> This assessment is based on partial available records ({pct}% coverage). Incomplete data does NOT mean low risk. Missing dimensions are marked &ldquo;Not Assessed&rdquo; and renormalized rather than assigned zero risk.
          </p>
        </div>
      )}
    </div>
  );
};

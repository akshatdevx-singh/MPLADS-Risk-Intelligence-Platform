import React from 'react';
import type { WorkMetadata } from '../../api/types';
import { MapPin, User, Calendar, IndianRupee, CheckCircle2, XCircle } from 'lucide-react';

interface WorkIdentityHeaderProps {
  metadata: WorkMetadata;
}

export const WorkIdentityHeader: React.FC<WorkIdentityHeaderProps> = ({ metadata }) => {
  const formatCurrency = (amount?: number | null) => {
    if (amount == null) return 'N/A';
    return `₹${amount.toLocaleString('en-IN')}`;
  };

  const sources = [
    { label: 'Sanctioned Record', available: metadata.source_sanctioned },
    { label: 'Expenditure Record', available: metadata.source_expenditure },
    { label: 'Completion Record', available: metadata.source_completed },
    { label: 'Evidence Image', available: metadata.evidence_image_available },
  ];

  return (
    <div className="p-6 rounded-xl border border-slate-200 bg-white shadow-xs space-y-4">
      {/* Work Title & Category */}
      <div className="flex flex-col md:flex-row md:items-start justify-between gap-3">
        <div>
          <div className="flex items-center gap-2 flex-wrap mb-1.5">
            <span className="font-mono text-base sm:text-lg font-bold text-sky-700">
              {metadata.canonical_work_id}
            </span>
            <span className="text-xs font-mono px-2 py-0.5 rounded bg-slate-100 text-slate-700 border border-slate-200">
              {metadata.work_category || 'Normal/Others'}
            </span>
            <span className="text-xs font-mono px-2 py-0.5 rounded bg-slate-100 text-slate-600 border border-slate-200">
              Status: {metadata.work_status || 'Unspecified'}
            </span>
            {metadata.source_completed ? (
              <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">
                Completed Work
              </span>
            ) : (
              <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-blue-50 text-blue-800 border border-blue-200">
                Ongoing Work (In Progress)
              </span>
            )}
          </div>

          <h1 className="text-base sm:text-lg font-bold text-slate-900 leading-snug">
            {metadata.work_description || 'No work description provided in authorized export.'}
          </h1>
        </div>
      </div>

      {/* Location & MP Details */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 pt-3 border-t border-slate-100 text-xs">
        <div className="flex items-center gap-2 text-slate-700">
          <MapPin size={15} className="text-slate-400 shrink-0" aria-hidden="true" />
          <div className="truncate">
            <span className="text-slate-500 block text-[11px]">Location</span>
            <span className="font-medium text-slate-800">
              {metadata.state || 'State N/A'}
              {metadata.constituency ? ` • ${metadata.constituency}` : ''}
            </span>
          </div>
        </div>

        <div className="flex items-center gap-2 text-slate-700">
          <User size={15} className="text-slate-400 shrink-0" aria-hidden="true" />
          <div className="truncate">
            <span className="text-slate-500 block text-[11px]">Hon&apos;ble MP</span>
            <span className="font-medium text-slate-800">
              {metadata.mp_name || 'Not Available'}
            </span>
          </div>
        </div>

        <div className="flex items-center gap-2 text-slate-700">
          <IndianRupee size={15} className="text-slate-400 shrink-0" aria-hidden="true" />
          <div>
            <span className="text-slate-500 block text-[11px]">Sanction Amount</span>
            <span className="font-mono font-semibold text-slate-900">
              {formatCurrency(metadata.sanction_amount)}
            </span>
          </div>
        </div>

        <div className="flex items-center gap-2 text-slate-700">
          <Calendar size={15} className="text-slate-400 shrink-0" aria-hidden="true" />
          <div>
            <span className="text-slate-500 block text-[11px]">Sanction Date</span>
            <span className="font-mono font-medium text-slate-800">
              {metadata.sanction_date || 'Date N/A'}
            </span>
          </div>
        </div>
      </div>

      {/* Implementing District Authority & Source Records Presence */}
      <div className="pt-3 border-t border-slate-100 flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs">
        <div className="text-slate-500 truncate">
          <span>Implementing Agency (IDA): </span>
          <span className="font-mono text-slate-700 font-medium">{metadata.ida || 'Not Available'}</span>
        </div>

        {/* Source Datasets Presence Badges */}
        <div className="flex items-center gap-2 flex-wrap">
          {sources.map((src, i) => (
            <span
              key={i}
              className={`inline-flex items-center gap-1 px-2 py-0.5 rounded text-[11px] font-mono border ${
                src.available
                  ? 'bg-emerald-50 text-emerald-800 border-emerald-200'
                  : 'bg-slate-100 text-slate-500 border-slate-200'
              }`}
            >
              {src.available ? (
                <CheckCircle2 size={11} className="text-emerald-600" />
              ) : (
                <XCircle size={11} className="text-slate-400" />
              )}
              <span>{src.label}</span>
            </span>
          ))}
        </div>
      </div>
    </div>
  );
};

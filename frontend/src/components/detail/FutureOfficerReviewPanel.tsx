import React from 'react';
import { UserCheck, Lock, FileText } from 'lucide-react';

export const FutureOfficerReviewPanel: React.FC = () => {
  return (
    <div className="p-5 rounded-xl border border-slate-200 bg-slate-50/70 space-y-3">
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <UserCheck size={16} className="text-slate-600" aria-hidden="true" />
          <h2 className="text-sm font-bold text-slate-800">
            Officer Verification &amp; Review Workflow
          </h2>
        </div>
        <span className="inline-flex items-center gap-1 text-[11px] font-mono px-2 py-0.5 rounded bg-white text-slate-600 border border-slate-200 shadow-2xs">
          <Lock size={11} />
          <span>Future Backend Integration</span>
        </span>
      </div>

      <p className="text-xs text-slate-500 leading-relaxed">
        Stage 6 API provides read-only presentation. In future production iterations, authorized field officers and auditors can record official verification determinations here to feed back into calibration:
      </p>

      {/* Disabled Action Buttons */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2.5 pt-1">
        <button
          type="button"
          disabled
          className="p-2.5 rounded-lg border border-slate-200 bg-white text-xs font-mono text-slate-400 text-center cursor-not-allowed opacity-60 shadow-2xs"
        >
          1. Record Valid Concern
        </button>

        <button
          type="button"
          disabled
          className="p-2.5 rounded-lg border border-slate-200 bg-white text-xs font-mono text-slate-400 text-center cursor-not-allowed opacity-60 shadow-2xs"
        >
          2. Mark False Positive / Explained
        </button>

        <button
          type="button"
          disabled
          className="p-2.5 rounded-lg border border-slate-200 bg-white text-xs font-mono text-slate-400 text-center cursor-not-allowed opacity-60 shadow-2xs"
        >
          3. Escalate for Field Inspection
        </button>

        <button
          type="button"
          disabled
          className="p-2.5 rounded-lg border border-slate-200 bg-white text-xs font-mono text-slate-400 text-center cursor-not-allowed opacity-60 shadow-2xs flex items-center justify-center gap-1.5"
          title="Verification certificates will be available in future production integration"
        >
          <FileText size={13} />
          <span>Generate Verification Certificate</span>
        </button>
      </div>

      <div className="text-[11px] text-slate-400 italic pt-1">
        Note: Verification actions are disabled in this prototype. Zero mock review states are persisted.
      </div>
    </div>
  );
};

import React from 'react';
import { Link } from 'react-router-dom';
import { FileQuestion, ArrowLeft } from 'lucide-react';

export const NotFoundPage: React.FC = () => {
  return (
    <div className="flex flex-col items-center justify-center py-20 text-center space-y-4">
      <div className="w-16 h-16 rounded-2xl bg-slate-900 border border-slate-800 flex items-center justify-center text-slate-400">
        <FileQuestion size={32} />
      </div>

      <div className="space-y-1">
        <h1 className="text-xl font-bold text-slate-100 font-mono">404 — Page Not Found</h1>
        <p className="text-xs text-slate-400 max-w-sm">
          The requested platform route or resource does not exist in the MPLADS Risk Intelligence console.
        </p>
      </div>

      <Link
        to="/"
        className="inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-sky-950 border border-sky-700/60 text-sky-200 text-xs font-medium hover:bg-sky-900 transition-colors"
      >
        <ArrowLeft size={14} />
        <span>Return to Executive Dashboard</span>
      </Link>
    </div>
  );
};

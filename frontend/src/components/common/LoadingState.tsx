import React from 'react';
import { Loader2 } from 'lucide-react';

interface LoadingStateProps {
  message?: string;
  className?: string;
}

export const LoadingState: React.FC<LoadingStateProps> = ({
  message = 'Loading intelligence records...',
  className = '',
}) => {
  return (
    <div
      className={`flex flex-col items-center justify-center p-12 text-center text-slate-600 min-h-[220px] ${className}`}
      role="status"
      aria-live="polite"
    >
      <Loader2 className="w-8 h-8 animate-spin text-sky-600 mb-3" aria-hidden="true" />
      <p className="text-sm font-medium text-slate-700">{message}</p>
      <span className="sr-only">Loading</span>
    </div>
  );
};

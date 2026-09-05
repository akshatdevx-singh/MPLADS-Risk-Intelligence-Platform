import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, X, ArrowRight, Loader2 } from 'lucide-react';
import { useWorkSearch } from '../../api/queries';
import { PriorityBadge } from '../common/PriorityBadge';

interface GlobalSearchModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const GlobalSearchModal: React.FC<GlobalSearchModalProps> = ({ isOpen, onClose }) => {
  const [query, setQuery] = useState('');
  const [selectedIndex, setSelectedIndex] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);
  const navigate = useNavigate();

  const { data, isLoading } = useWorkSearch(query, 10);
  const results = data?.items || [];

  useEffect(() => {
    if (isOpen) {
      setQuery('');
      setSelectedIndex(0);
      setTimeout(() => inputRef.current?.focus(), 50);
    }
  }, [isOpen]);

  useEffect(() => {
    setSelectedIndex(0);
  }, [query]);

  const handleSelect = (workId: string) => {
    onClose();
    navigate(`/works/${encodeURIComponent(workId)}`);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Escape') {
      onClose();
    } else if (e.key === 'ArrowDown') {
      e.preventDefault();
      if (results.length > 0) {
        setSelectedIndex((prev) => (prev + 1) % results.length);
      }
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      if (results.length > 0) {
        setSelectedIndex((prev) => (prev - 1 + results.length) % results.length);
      }
    } else if (e.key === 'Enter') {
      e.preventDefault();
      if (results[selectedIndex]) {
        handleSelect(results[selectedIndex].work_id);
      }
    }
  };

  if (!isOpen) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-start justify-center pt-20 px-4 bg-slate-900/40 backdrop-blur-xs"
      onClick={onClose}
      role="dialog"
      aria-modal="true"
      aria-label="Global Work Search"
    >
      <div
        className="w-full max-w-2xl bg-white border border-slate-200 rounded-xl shadow-2xl overflow-hidden flex flex-col max-h-[75vh]"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Search Input Bar */}
        <div className="flex items-center px-4 py-3 border-b border-slate-200 bg-slate-50/70 gap-3">
          <Search size={18} className="text-slate-400 shrink-0" aria-hidden="true" />
          <input
            ref={inputRef}
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Search by Work ID, description, MP, constituency, state..."
            className="w-full bg-transparent text-slate-900 placeholder-slate-400 text-sm focus:outline-hidden"
            aria-label="Search works"
          />
          {isLoading && <Loader2 size={16} className="animate-spin text-slate-400 shrink-0" />}
          <button
            onClick={onClose}
            className="p-1 text-slate-400 hover:text-slate-700 rounded hover:bg-slate-200/60 transition-colors cursor-pointer"
            aria-label="Close search"
          >
            <X size={16} />
          </button>
        </div>

        {/* Search Results Area */}
        <div className="overflow-y-auto divide-y divide-slate-100 p-2">
          {query.trim().length < 2 && (
            <div className="p-8 text-center text-slate-500 text-xs">
              Type at least 2 characters to search across 26,081 authorized MPLADS works.
            </div>
          )}

          {query.trim().length >= 2 && !isLoading && results.length === 0 && (
            <div className="p-8 text-center text-slate-500 text-xs">
              No works found matching &ldquo;{query}&rdquo;.
            </div>
          )}

          {results.map((item, index) => (
            <div
              key={item.work_id}
              onClick={() => handleSelect(item.work_id)}
              onMouseEnter={() => setSelectedIndex(index)}
              className={`p-3 rounded-lg cursor-pointer transition-colors flex items-center justify-between gap-3 ${
                index === selectedIndex
                  ? 'bg-sky-50 text-slate-900 border-l-2 border-sky-600'
                  : 'hover:bg-slate-50 text-slate-800'
              }`}
            >
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1 flex-wrap">
                  <span className="font-mono text-xs font-semibold text-sky-700 truncate">
                    {item.work_id}
                  </span>
                  <PriorityBadge band={item.priority_band} size="sm" showScore={item.overall_priority} />
                  {item.state && (
                    <span className="text-[11px] text-slate-500 font-medium">
                      {item.state} {item.constituency ? `• ${item.constituency}` : ''}
                    </span>
                  )}
                </div>
                {item.work_description && (
                  <p className="text-xs text-slate-600 line-clamp-1">
                    {item.work_description}
                  </p>
                )}
                {item.mp_name && (
                  <p className="text-[11px] text-slate-500 mt-0.5">
                    MP: {item.mp_name}
                  </p>
                )}
              </div>
              <ArrowRight size={14} className="text-slate-400 shrink-0" aria-hidden="true" />
            </div>
          ))}
        </div>

        {/* Footer shortcuts */}
        <div className="px-4 py-2 border-t border-slate-200 bg-slate-50 text-[11px] text-slate-500 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <span><kbd className="px-1.5 py-0.5 bg-white rounded border border-slate-200 text-slate-700 font-mono shadow-xs">↑↓</kbd> navigate</span>
            <span><kbd className="px-1.5 py-0.5 bg-white rounded border border-slate-200 text-slate-700 font-mono shadow-xs">↵</kbd> select</span>
            <span><kbd className="px-1.5 py-0.5 bg-white rounded border border-slate-200 text-slate-700 font-mono shadow-xs">esc</kbd> close</span>
          </div>
          <span>{results.length} results</span>
        </div>
      </div>
    </div>
  );
};

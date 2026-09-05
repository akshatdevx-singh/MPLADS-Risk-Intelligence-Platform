import React from 'react';
import { NavLink, Link } from 'react-router-dom';
import { Search, CheckCircle2, AlertCircle } from 'lucide-react';
import { useHealth } from '../../api/queries';

interface AppHeaderProps {
  onOpenSearch: () => void;
  onOpenFaq?: () => void;
}

export const AppHeader: React.FC<AppHeaderProps> = ({ onOpenSearch, onOpenFaq }) => {
  const { data: health, isError } = useHealth();

  const isHealthy = health?.status === 'healthy' && !isError;
  const isMac =
    typeof window !== 'undefined' &&
    typeof navigator !== 'undefined' &&
    /Mac|iPhone|iPad|iPod/.test(navigator.userAgent);
  const searchKeyHint = isMac ? '⌘K' : 'Ctrl+K';

  return (
    <header className="sticky top-0 z-40 w-full border-b border-[#D7E1EA] bg-white/98 shadow-xs">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-20 flex items-center justify-between gap-4">
        {/* Government Identity (Left) */}
        <div className="flex items-center gap-3.5 shrink-0">
          <Link to="/" className="flex items-center gap-3 group">
            <img
              src="/assets/india-emblem.png"
              alt="National Emblem of India"
              className="h-12 w-auto object-contain shrink-0 drop-shadow-xs"
              onError={(e) => {
                // Graceful fallback if image path resolution fails
                (e.currentTarget as HTMLElement).style.display = 'none';
              }}
            />
            <div className="flex flex-col">
              <span className="text-base font-bold text-[#0B3D62] tracking-tight font-sans">
                MPLADS Risk Intelligence
              </span>
              <span className="text-xs text-[#5F7183] font-normal leading-tight">
                Early Warning &amp; Decision Support Platform
              </span>
            </div>
          </Link>
        </div>

        {/* Clean Institutional Text Navigation (Center) */}
        <nav className="hidden md:flex items-center gap-6 text-sm font-medium text-[#5F7183]">
          <NavLink
            to="/"
            end
            className={({ isActive }) =>
              `py-2 transition-colors border-b-2 ${
                isActive
                  ? 'border-[#1268A8] text-[#0B3D62] font-semibold'
                  : 'border-transparent hover:text-[#0B3D62] hover:border-[#D7E1EA]'
              }`
            }
          >
            Dashboard
          </NavLink>
          <NavLink
            to="/works"
            className={({ isActive }) =>
              `py-2 transition-colors border-b-2 ${
                isActive
                  ? 'border-[#1268A8] text-[#0B3D62] font-semibold'
                  : 'border-transparent hover:text-[#0B3D62] hover:border-[#D7E1EA]'
              }`
            }
          >
            Work Queue
          </NavLink>
          <NavLink
            to="/about"
            className={({ isActive }) =>
              `py-2 transition-colors border-b-2 ${
                isActive
                  ? 'border-[#1268A8] text-[#0B3D62] font-semibold'
                  : 'border-transparent hover:text-[#0B3D62] hover:border-[#D7E1EA]'
              }`
            }
          >
            About the Scheme
          </NavLink>
          {onOpenFaq && (
            <button
              type="button"
              onClick={onOpenFaq}
              className="py-2 transition-colors border-b-2 border-transparent hover:text-[#0B3D62] hover:border-[#D7E1EA] cursor-pointer"
              aria-label="Open Methodology and FAQ"
            >
              Methodology &amp; FAQ
            </button>
          )}
        </nav>

        {/* Right Controls: Search & Operational Status */}
        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={onOpenSearch}
            className="flex items-center gap-2 px-3 py-1.5 rounded-lg border border-[#D7E1EA] bg-[#F4F7FA] hover:bg-white text-[#5F7183] hover:text-[#17212B] text-xs transition-colors cursor-pointer"
            aria-label="Search works"
          >
            <Search size={14} className="text-[#5F7183]" aria-hidden="true" />
            <span className="hidden sm:inline">Search works...</span>
            <kbd className="hidden sm:inline px-1.5 py-0.5 rounded bg-white border border-[#D7E1EA] text-[10px] text-[#5F7183] shadow-xs">
              {searchKeyHint}
            </kbd>
          </button>

          {/* Operational Status Indicator */}
          {isHealthy ? (
            <div
              className="flex items-center gap-1.5 px-2.5 py-1 rounded-full border text-[11px] shrink-0 bg-[#F0FDF4] border-[#BBF7D0] text-[#166534]"
              title="Risk intelligence intelligence services operational"
            >
              <CheckCircle2 size={12} className="text-[#16A34A]" aria-hidden="true" />
              <span className="font-medium">Operational</span>
            </div>
          ) : (
            <div
              className="flex items-center gap-1.5 px-2.5 py-1 rounded-full border text-[11px] shrink-0 bg-[#FFFBEB] border-[#FDE68A] text-[#92400E]"
              title="Service currently degraded or initializing"
            >
              <AlertCircle size={12} className="text-[#D97706]" aria-hidden="true" />
              <span className="font-medium">Degraded</span>
            </div>
          )}
        </div>
      </div>
    </header>
  );
};

import React, { useState, useEffect } from 'react';
import { Outlet } from 'react-router-dom';
import { AppHeader } from './AppHeader';
import { GlobalSearchModal } from './GlobalSearchModal';
import { MethodologyFAQModal } from '../common/MethodologyFAQModal';

export const AppLayout: React.FC = () => {
  const [isSearchOpen, setIsSearchOpen] = useState(false);
  const [isFaqOpen, setIsFaqOpen] = useState(false);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        setIsSearchOpen((prev) => !prev);
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, []);

  return (
    <div className="min-h-screen flex flex-col bg-slate-50 text-slate-900 selection:bg-sky-100 selection:text-sky-900">
      <AppHeader
        onOpenSearch={() => setIsSearchOpen(true)}
        onOpenFaq={() => setIsFaqOpen(true)}
      />

      {/* Main Content Area */}
      <main className="flex-1 w-full max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <Outlet />
      </main>

      {/* Global Search Dialog */}
      <GlobalSearchModal
        isOpen={isSearchOpen}
        onClose={() => setIsSearchOpen(false)}
      />

      {/* Methodology & FAQ Dialog */}
      <MethodologyFAQModal
        isOpen={isFaqOpen}
        onClose={() => setIsFaqOpen(false)}
      />

      {/* Compact Government Governance Footer */}
      <footer className="w-full border-t border-[#D7E1EA] bg-white py-4 text-xs text-[#5F7183]">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-3 text-center sm:text-left">
          <div className="flex items-center gap-2 text-xs text-[#17212B]">
            <span className="font-semibold text-[#0B3D62]">MPLADS Risk Intelligence</span>
            <span className="text-[#5F7183]">•</span>
            <span className="text-[#5F7183]">SIH 2026</span>
          </div>

          <p className="text-xs text-[#5F7183] max-w-2xl">
            Risk signals support human review. They do not establish fraud or wrongdoing.
          </p>
        </div>
      </footer>
    </div>
  );
};

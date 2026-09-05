import React from 'react';
import { UserCheck, Shield, FileCheck2 } from 'lucide-react';

export const HumanVerificationSection: React.FC = () => {
  return (
    <section className="rounded-xl border border-[#D7E1EA] bg-white overflow-hidden shadow-xs">
      <div className="grid grid-cols-1 lg:grid-cols-12 items-center">
        {/* Left: Text & Institutional Principles */}
        <div className="p-6 sm:p-8 lg:p-10 lg:col-span-7 flex flex-col justify-between">
          <div>
            <div className="inline-flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#0B3D62] mb-2">
              Human-in-the-Loop Governance
            </div>
            <h2 className="text-2xl sm:text-3xl font-bold text-[#17212B] tracking-tight font-sans mb-3 leading-snug">
              AI helps decide where to look.<br />People make the decision.
            </h2>
            <p className="text-sm sm:text-base text-[#5F7183] leading-relaxed mb-6 max-w-xl">
              The platform prioritizes unusual patterns and gives officers the context needed for closer review. Final determinations always rest with authorized district officers.
            </p>

            <div className="space-y-3">
              <div className="flex items-start gap-3 p-3 rounded-lg border border-[#D7E1EA] bg-[#F4F7FA]">
                <Shield size={18} className="text-[#1268A8] shrink-0 mt-0.5" />
                <div className="text-xs">
                  <span className="font-semibold text-[#17212B]">Triage, Not Adjudication: </span>
                  <span className="text-[#5F7183]">Scores provide an objective queue for field inspection orders and audit scheduling.</span>
                </div>
              </div>

              <div className="flex items-start gap-3 p-3 rounded-lg border border-[#D7E1EA] bg-[#F4F7FA]">
                <UserCheck size={18} className="text-[#1268A8] shrink-0 mt-0.5" />
                <div className="text-xs">
                  <span className="font-semibold text-[#17212B]">Human Field Inspection: </span>
                  <span className="text-[#5F7183]">AI models cannot inspect physical infrastructure or evaluate local ground conditions.</span>
                </div>
              </div>

              <div className="flex items-start gap-3 p-3 rounded-lg border border-[#D7E1EA] bg-[#F4F7FA]">
                <FileCheck2 size={18} className="text-[#1268A8] shrink-0 mt-0.5" />
                <div className="text-xs">
                  <span className="font-semibold text-[#17212B]">Zero Guilt Determinations: </span>
                  <span className="text-[#5F7183]">Statistical anomalies identify unusual outliers for human verification, never culpability.</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Right: Field Verification Photography */}
        <div className="lg:col-span-5 h-72 sm:h-80 lg:h-full min-h-[300px] relative bg-[#F4F7FA] border-t lg:border-t-0 lg:border-l border-[#D7E1EA] overflow-hidden">
          <img
            src="/assets/field-verification.jpg"
            alt="District Officers Conducting Verification"
            className="w-full h-full object-cover object-center"
            loading="lazy"
          />
          <div className="absolute bottom-3 left-3 bg-[#082A45]/90 text-white text-xs px-3 py-1.5 rounded-md backdrop-blur-xs font-medium">
            District Field Verification
          </div>
        </div>
      </div>
    </section>
  );
};

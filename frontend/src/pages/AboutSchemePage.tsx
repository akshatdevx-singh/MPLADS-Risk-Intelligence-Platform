import React, { useState } from 'react';
import { 
  Building2, 
  HeartPulse, 
  Trash2, 
  GraduationCap, 
  Droplet, 
  Laptop, 
  ChevronDown, 
  ChevronUp, 
  ArrowRight,
  Landmark,
  Layers,
  Sparkles,
  ShieldAlert
} from 'lucide-react';

export const AboutSchemePage: React.FC = () => {
  const [showGuidelinesHistory, setShowGuidelinesHistory] = useState(false);

  const fundingMilestones = [
    { period: '1993–94', amount: '₹5 lakh', note: 'Scheme launched by the Government of India' },
    { period: '1994–95', amount: '₹1 crore', note: 'First major expansion per MP per year' },
    { period: '1998–99', amount: '₹2 crore', note: 'Allocation increased to support local development' },
    { period: '2011–12 onwards', amount: '₹5 crore', note: 'Current standard annual allocation per MP' },
  ];

  const digitalEvolution = [
    { year: '1993', title: 'Scheme Launched', desc: 'Government of India introduced MPLADS on 23 December 1993.' },
    { year: '1994', title: 'First Guidelines', desc: 'Initial operational guidelines issued in February 1994.' },
    { year: '2023', title: 'eSAKSHI Introduced', desc: 'Full digital transition via web portal and mobile application.' },
    { year: '2025', title: 'TSA / Hybrid Fund Flow', desc: 'Just-in-time release via PFMS, RBI, and SBI / Scheduled Banks.' },
  ];

  const guidelineRevisions = [
    'February 1994 (First)',
    'December 1994',
    'February 1997',
    'September 1999',
    'April 2002',
    'November 2005',
    'August 2012',
    'May 2014',
    'June 2016',
    'April 2023 (Current)',
  ];

  return (
    <div className="space-y-8 pb-12 max-w-5xl mx-auto">
      {/* Page Header */}
      <div className="border-b border-[#D7E1EA] pb-6">
        <div className="inline-flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#0B3D62] mb-2">
          <span className="w-2 h-2 rounded-full bg-[#1268A8]" />
          <span>Scheme Overview &amp; Background</span>
        </div>
        <h1 className="text-3xl sm:text-4xl font-bold text-[#17212B] tracking-tight font-sans">
          About the Scheme
        </h1>
        <p className="text-base sm:text-lg text-[#5F7183] mt-2 max-w-3xl leading-relaxed">
          Understanding MPLADS and the digital system that supports its implementation.
        </p>
      </div>

      {/* Section 1: What is MPLADS? */}
      <section className="p-6 sm:p-8 rounded-xl border border-[#D7E1EA] bg-white shadow-xs space-y-4">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-[#EAF4FB] border border-[#D7E1EA] flex items-center justify-center text-[#0B3D62] shadow-2xs">
            <Building2 size={18} />
          </div>
          <h2 className="text-xl font-bold text-[#17212B] tracking-tight font-sans">
            What is MPLADS?
          </h2>
        </div>
        <p className="text-sm sm:text-base text-[#17212B] leading-relaxed">
          MPLADS stands for <strong>Members of Parliament Local Area Development Scheme</strong>. It was launched by the Government of India on <strong>23 December 1993</strong>.
        </p>
        <p className="text-sm sm:text-base text-[#5F7183] leading-relaxed">
          The scheme enables Members of Parliament (MPs) to recommend development works based on the locally felt needs of their constituencies, with an emphasis on creating durable community assets and improving essential public services.
        </p>
      </section>

      {/* Section 2: What does MPLADS support? */}
      <section className="space-y-4">
        <div>
          <h2 className="text-xl font-bold text-[#17212B] tracking-tight font-sans">
            What does MPLADS support?
          </h2>
          <p className="text-sm text-[#5F7183] mt-0.5">
            The focus is on durable community assets and essential public infrastructure.
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="p-5 rounded-xl border border-[#D7E1EA] bg-white shadow-xs space-y-2">
            <div className="w-9 h-9 rounded-lg bg-[#EAF4FB] text-[#0B3D62] flex items-center justify-center mb-3">
              <HeartPulse size={20} />
            </div>
            <h3 className="text-base font-bold text-[#17212B]">Health</h3>
            <p className="text-xs text-[#5F7183] leading-relaxed">
              Healthcare centers, primary medical amenities, diagnostic equipment, and community health services.
            </p>
          </div>

          <div className="p-5 rounded-xl border border-[#D7E1EA] bg-white shadow-xs space-y-2">
            <div className="w-9 h-9 rounded-lg bg-[#EAF4FB] text-[#0B3D62] flex items-center justify-center mb-3">
              <Trash2 size={20} />
            </div>
            <h3 className="text-base font-bold text-[#17212B]">Sanitation</h3>
            <p className="text-xs text-[#5F7183] leading-relaxed">
              Public sanitation facilities, waste disposal facilities, drainage systems, and cleanliness infrastructure.
            </p>
          </div>

          <div className="p-5 rounded-xl border border-[#D7E1EA] bg-white shadow-xs space-y-2">
            <div className="w-9 h-9 rounded-lg bg-[#EAF4FB] text-[#0B3D62] flex items-center justify-center mb-3">
              <GraduationCap size={20} />
            </div>
            <h3 className="text-base font-bold text-[#17212B]">Education</h3>
            <p className="text-xs text-[#5F7183] leading-relaxed">
              School classrooms, educational equipment, public libraries, and skill development spaces.
            </p>
          </div>

          <div className="p-5 rounded-xl border border-[#D7E1EA] bg-white shadow-xs space-y-2">
            <div className="w-9 h-9 rounded-lg bg-[#EAF4FB] text-[#0B3D62] flex items-center justify-center mb-3">
              <Droplet size={20} />
            </div>
            <h3 className="text-base font-bold text-[#17212B]">Drinking Water</h3>
            <p className="text-xs text-[#5F7183] leading-relaxed">
              Piped water supply systems, tubewells, water storage tanks, and community purification plants.
            </p>
          </div>
        </div>
      </section>

      {/* Section 3: Who administers the scheme? */}
      <section className="p-6 rounded-xl border border-[#D7E1EA] bg-white shadow-xs space-y-3">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-[#EAF4FB] border border-[#D7E1EA] flex items-center justify-center text-[#0B3D62] shadow-2xs">
            <Landmark size={18} />
          </div>
          <h2 className="text-xl font-bold text-[#17212B] tracking-tight font-sans">
            Who administers the scheme?
          </h2>
        </div>
        <p className="text-sm sm:text-base text-[#17212B] leading-relaxed">
          The scheme is administered by the <strong>Ministry of Statistics and Programme Implementation (MoSPI)</strong>.
        </p>
        <p className="text-sm text-[#5F7183] leading-relaxed">
          MoSPI formulates the policy guidelines, allocates financial limits, and oversees implementation and monitoring across all States and Union Territories.
        </p>
      </section>

      {/* Section 4: How has the annual allocation changed? */}
      <section className="space-y-4">
        <div>
          <h2 className="text-xl font-bold text-[#17212B] tracking-tight font-sans">
            How has the annual allocation changed?
          </h2>
          <p className="text-sm text-[#5F7183] mt-0.5">
            Chronology of statutory annual funding per Member of Parliament.
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {fundingMilestones.map((item, idx) => (
            <div key={idx} className="p-5 rounded-xl border border-[#D7E1EA] bg-white shadow-xs flex flex-col justify-between">
              <div>
                <span className="text-xs font-semibold px-2 py-0.5 rounded bg-[#F4F7FA] text-[#0B3D62] border border-[#D7E1EA]">
                  {item.period}
                </span>
                <div className="text-2xl font-bold text-[#17212B] mt-3 font-sans">
                  {item.amount}
                </div>
                <span className="text-xs text-[#5F7183]">per MP / year</span>
              </div>
              <p className="text-xs text-[#5F7183] mt-3 pt-3 border-t border-[#EAF0F6]">
                {item.note}
              </p>
            </div>
          ))}
        </div>

        {/* COVID Period Displayed Separately */}
        <div className="p-4 sm:p-5 rounded-xl border border-[#D7E1EA] bg-[#F8FAFC] space-y-2">
          <div className="flex items-center gap-2">
            <span className="text-xs font-bold uppercase tracking-wider px-2 py-0.5 rounded bg-[#F1F5F9] text-[#475569] border border-[#CBD5E1]">
              COVID-19 Pandemic Period (FY 2020–21 &amp; FY 2021–22)
            </span>
          </div>
          <p className="text-xs sm:text-sm text-[#17212B] leading-relaxed">
            The scheme was suspended from <strong>6 April 2020 to 9 November 2021</strong>. No funds were allocated during FY 2020-21. For the remaining period of FY 2021-22 (10 November 2021 to 31 March 2022), <strong>₹2 crore</strong> was provided to each Member of Parliament.
          </p>
        </div>
      </section>

      {/* Section 5: How did the scheme become digital? */}
      <section className="space-y-4">
        <div>
          <h2 className="text-xl font-bold text-[#17212B] tracking-tight font-sans">
            How did the scheme become digital?
          </h2>
          <p className="text-sm text-[#5F7183] mt-0.5">
            Milestones from paper-based operations to modern end-to-end digital governance.
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {digitalEvolution.map((item, idx) => (
            <div key={idx} className="p-5 rounded-xl border border-[#D7E1EA] bg-white shadow-xs space-y-2">
              <span className="text-sm font-bold text-[#1268A8] font-mono block">
                {item.year}
              </span>
              <h3 className="text-base font-bold text-[#17212B]">{item.title}</h3>
              <p className="text-xs text-[#5F7183] leading-relaxed">
                {item.desc}
              </p>
            </div>
          ))}
        </div>
      </section>

      {/* Section 6: MPLADS Guidelines */}
      <section className="p-6 rounded-xl border border-[#D7E1EA] bg-white shadow-xs space-y-4">
        <div className="flex items-center justify-between gap-4 flex-wrap">
          <div>
            <h2 className="text-xl font-bold text-[#17212B] tracking-tight font-sans">
              MPLADS Guidelines
            </h2>
            <p className="text-sm text-[#5F7183] mt-0.5">
              The first guidelines were issued in February 1994, with regular revisions to improve transparency and execution.
            </p>
          </div>
          <button
            type="button"
            onClick={() => setShowGuidelinesHistory(!showGuidelinesHistory)}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-[#D7E1EA] bg-[#F4F7FA] hover:bg-white text-xs font-semibold text-[#0B3D62] transition-colors cursor-pointer"
          >
            <span>{showGuidelinesHistory ? 'Hide guideline history' : 'View guideline history'}</span>
            {showGuidelinesHistory ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
          </button>
        </div>

        {showGuidelinesHistory && (
          <div className="p-4 rounded-lg bg-[#F8FAFC] border border-[#D7E1EA] space-y-3">
            <span className="text-xs font-semibold text-[#17212B] block">Major Guidelines Revisions:</span>
            <div className="flex flex-wrap gap-2">
              {guidelineRevisions.map((rev, i) => (
                <span
                  key={i}
                  className="px-2.5 py-1 rounded-md bg-white border border-[#D7E1EA] text-xs text-[#17212B] font-medium shadow-2xs"
                >
                  {rev}
                </span>
              ))}
            </div>
          </div>
        )}

        <p className="text-xs sm:text-sm text-[#5F7183] leading-relaxed pt-2 border-t border-[#EAF0F6]">
          The <strong>2023 Guidelines</strong> incorporate experience from nearly three decades of implementation along with suggestions and feedback from MPs, Central Ministries, State/UT Governments, stakeholders, and independent third-party evaluations commissioned by MoSPI.
        </p>
      </section>

      {/* Section 7: eSAKSHI & TSA / Hybrid Fund Flow */}
      <section className="p-6 sm:p-8 rounded-xl border border-[#D7E1EA] bg-white shadow-xs space-y-5">
        <div>
          <div className="flex items-center gap-2.5 mb-1.5">
            <div className="w-8 h-8 rounded-lg bg-[#EAF4FB] border border-[#D7E1EA] flex items-center justify-center text-[#0B3D62] shadow-2xs">
              <Laptop size={18} />
            </div>
            <h2 className="text-xl font-bold text-[#17212B] tracking-tight font-sans">
              eSAKSHI Portal &amp; Fund Flow
            </h2>
          </div>
          <p className="text-sm sm:text-base text-[#17212B] leading-relaxed">
            In April 2023, MPLADS moved from a paper-based process to a fully digital end-to-end platform called <strong>eSAKSHI</strong>.
          </p>
          <p className="text-xs sm:text-sm text-[#5F7183] mt-1 leading-relaxed">
            eSAKSHI is the digital platform used for end-to-end implementation, monitoring and management of MPLADS.
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 pt-2">
          <div className="p-3.5 rounded-lg bg-[#F8FAFC] border border-[#D7E1EA]">
            <span className="text-xs font-bold text-[#0B3D62] block">Web Portal</span>
            <span className="text-xs text-[#5F7183] mt-1 block">Full administrative interface for work sanction, expenditure, and documentation.</span>
          </div>
          <div className="p-3.5 rounded-lg bg-[#F8FAFC] border border-[#D7E1EA]">
            <span className="text-xs font-bold text-[#0B3D62] block">Mobile Application</span>
            <span className="text-xs text-[#5F7183] mt-1 block">Mobile accessibility for officers and field personnel during site visits.</span>
          </div>
          <div className="p-3.5 rounded-lg bg-[#F8FAFC] border border-[#D7E1EA]">
            <span className="text-xs font-bold text-[#0B3D62] block">Stakeholder Access</span>
            <span className="text-xs text-[#5F7183] mt-1 block">Role-based access for MPs, district authorities, and implementing agencies.</span>
          </div>
          <div className="p-3.5 rounded-lg bg-[#F8FAFC] border border-[#D7E1EA]">
            <span className="text-xs font-bold text-[#0B3D62] block">Digital Monitoring</span>
            <span className="text-xs text-[#5F7183] mt-1 block">Transparent, efficient and seamless tracking of progress milestones.</span>
          </div>
        </div>

        {/* TSA / Hybrid Fund Flow */}
        <div className="pt-4 border-t border-[#EAF0F6] space-y-2">
          <div className="inline-flex items-center gap-1.5 text-xs font-bold text-[#0B3D62] uppercase tracking-wider">
            <span>TSA / Hybrid Fund Flow (Since April 2025)</span>
          </div>
          <p className="text-xs sm:text-sm text-[#5F7183] leading-relaxed">
            Since April 2025, MPLADS has implemented the TSA/Hybrid fund flow procedure. The objective is &ldquo;just-in-time&rdquo; fund release to vendors through an integrated network involving <strong>PFMS</strong>, <strong>RBI</strong>, and <strong>SBI / Scheduled Commercial Bank</strong>.
          </p>
        </div>
      </section>

      {/* Section 8: Viksit Bharat @ 2047 */}
      <section className="p-6 rounded-xl border border-[#D7E1EA] bg-white shadow-xs space-y-3">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-[#EAF4FB] border border-[#D7E1EA] flex items-center justify-center text-[#0B3D62] shadow-2xs">
            <Sparkles size={18} />
          </div>
          <h2 className="text-xl font-bold text-[#17212B] tracking-tight font-sans">
            Viksit Bharat @ 2047
          </h2>
        </div>
        <p className="text-sm sm:text-base text-[#17212B] leading-relaxed">
          MPLADS is aligned with the vision of <strong>Viksit Bharat @ 2047</strong>. The scheme continues to address local needs while encouraging sustainable and future-ready assets.
        </p>
        <div className="flex flex-wrap gap-2 pt-2">
          {['Green practices', 'Digital inclusion', 'Skill development', 'Social equity', 'Grassroots development'].map((item, idx) => (
            <span key={idx} className="px-3 py-1 rounded-lg bg-[#EAF4FB] text-[#0B3D62] border border-[#D7E1EA] text-xs font-semibold">
              {item}
            </span>
          ))}
        </div>
      </section>

      {/* Section 9: Connection to this platform */}
      <section className="p-6 sm:p-8 rounded-xl border border-[#D7E1EA] bg-[#F8FAFC] shadow-xs space-y-5">
        <div>
          <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#0B3D62] mb-1">
            <Layers size={15} />
            <span>Decision Support Architecture</span>
          </div>
          <h2 className="text-xl font-bold text-[#17212B] tracking-tight font-sans">
            Connection to this platform
          </h2>
          <p className="text-sm sm:text-base text-[#17212B] mt-2 leading-relaxed">
            eSAKSHI digitizes the scheme&apos;s implementation process. This platform adds an intelligence and prioritization layer over authorized records to help identify works that may need closer human review.
          </p>
        </div>

        {/* Visual Flow: Detect -> Explain -> Verify */}
        <div className="p-4 rounded-xl bg-white border border-[#D7E1EA] shadow-2xs">
          <div className="grid grid-cols-1 sm:grid-cols-4 items-center gap-3 text-center text-xs font-medium">
            <div className="p-3 rounded-lg bg-[#F4F7FA] border border-[#D7E1EA]">
              <span className="font-bold text-[#17212B] block">MPLADS / eSAKSHI</span>
              <span className="text-[11px] text-[#5F7183] mt-0.5 block">Official Implementation</span>
            </div>
            <div className="hidden sm:flex justify-center text-[#1268A8]">
              <ArrowRight size={18} />
            </div>
            <div className="p-3 rounded-lg bg-[#F4F7FA] border border-[#D7E1EA]">
              <span className="font-bold text-[#17212B] block">Authorized Records</span>
              <span className="text-[11px] text-[#5F7183] mt-0.5 block">Standardized Datasets</span>
            </div>
            <div className="hidden sm:flex justify-center text-[#1268A8]">
              <ArrowRight size={18} />
            </div>
            <div className="p-3 rounded-lg bg-[#EAF4FB] border border-[#D7E1EA]">
              <span className="font-bold text-[#0B3D62] block">MPLADS Risk Intelligence</span>
              <span className="text-[11px] text-[#1268A8] mt-0.5 block">Analytical Prioritization</span>
            </div>
            <div className="hidden sm:flex justify-center text-[#1268A8]">
              <ArrowRight size={18} />
            </div>
            <div className="p-3 rounded-lg bg-[#F4F7FA] border border-[#D7E1EA]">
              <span className="font-bold text-[#17212B] block">Prioritized Review</span>
              <span className="text-[11px] text-[#5F7183] mt-0.5 block">Targeted Human Verification</span>
            </div>
          </div>
        </div>

        {/* Humility & Transparency Advisory */}
        <div className="p-3.5 rounded-lg border border-[#D7E1EA] bg-white flex items-start gap-2.5 text-xs text-[#5F7183]">
          <ShieldAlert size={16} className="text-[#0B3D62] shrink-0 mt-0.5" />
          <div className="space-y-0.5 leading-relaxed">
            <p className="font-semibold text-[#17212B]">
              Institutional Decision Support Reference
            </p>
            <p>
              This platform serves as a decision-support prototype evaluating authorized static datasets. It does not replace administrative discretion, physical on-site inspections, or official statutory certifications.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
};

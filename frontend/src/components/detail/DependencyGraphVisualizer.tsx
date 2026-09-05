import React from 'react';
import type { DependencyGraphComponent } from '../../api/types';
import { Network, Anchor, Link2 } from 'lucide-react';

interface DependencyGraphVisualizerProps {
  components: DependencyGraphComponent[];
}

export const DependencyGraphVisualizer: React.FC<DependencyGraphVisualizerProps> = ({
  components,
}) => {
  if (!components || components.length === 0) {
    return (
      <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/30 text-xs text-slate-400 font-mono">
        No active dependency graph components for this work record.
      </div>
    );
  }

  return (
    <div className="p-5 rounded-xl border border-slate-200 bg-white shadow-xs space-y-4">
      <div>
        <div className="flex items-center gap-2">
          <Network size={16} className="text-[#0B3D62]" aria-hidden="true" />
          <h2 className="text-base font-bold text-[#17212B] tracking-tight font-sans">
            Signal relationships
          </h2>
        </div>
        <p className="text-xs text-[#5F7183] mt-1 leading-relaxed">
          Related findings are discounted when they rely on the same underlying evidence, reducing double-counting. Exactly one primary finding acts as the anchor (1.00×); corroborating findings receive a 0.50× weight.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {components.map((comp) => {
          const isMultiNode = comp.member_families.length > 1;

          return (
            <div
              key={comp.component_id}
              className={`p-4 rounded-lg border font-mono ${
                isMultiNode
                  ? 'bg-sky-50/40 border-sky-200'
                  : 'bg-slate-50/70 border-slate-200'
              }`}
            >
              <div className="flex items-center justify-between gap-2 mb-3 pb-2 border-b border-slate-200">
                <span className="text-xs font-bold text-slate-800">
                  Component #{comp.component_id}
                </span>
                <span className="text-[11px] text-slate-500">
                  {comp.member_families.length} {comp.member_families.length === 1 ? 'finding' : 'connected findings'}
                </span>
              </div>

              {/* Members List */}
              <div className="space-y-2">
                {comp.member_families.map((fam) => {
                  const isAnchor = fam === comp.anchor_family;
                  const mult = comp.multipliers[fam] ?? (isAnchor ? 1.0 : 0.5);

                  return (
                    <div
                      key={fam}
                      className={`p-2 rounded border flex items-center justify-between text-xs ${
                        isAnchor
                          ? 'bg-white border-sky-300 text-sky-900 shadow-2xs'
                          : 'bg-slate-100/70 border-slate-200 text-slate-700'
                      }`}
                    >
                      <div className="flex items-center gap-2 truncate">
                        {isAnchor ? (
                          <span title="Primary Finding (1.00×)">
                            <Anchor size={13} className="text-sky-700 shrink-0" />
                          </span>
                        ) : (
                          <span title="Related Finding (0.50×)">
                            <Link2 size={13} className="text-slate-400 shrink-0" />
                          </span>
                        )}
                        <span className="truncate font-medium">{fam}</span>
                      </div>

                      <div className="flex items-center gap-2 shrink-0">
                        {isAnchor ? (
                          <span className="text-[10px] uppercase font-bold tracking-wider px-1.5 py-0.5 rounded bg-sky-100 text-sky-800 border border-sky-200">
                            ANCHOR
                          </span>
                        ) : (
                          <span className="text-[10px] uppercase tracking-wider px-1.5 py-0.5 rounded bg-slate-200 text-slate-700">
                            CORROBORATING
                          </span>
                        )}
                        <span className={`text-xs font-bold ${isAnchor ? 'text-sky-800' : 'text-slate-600'}`}>
                          {mult.toFixed(2)}×
                        </span>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

import { useMemo } from 'react';
import type { FunctionRecord, ProjectData } from '../types';
import { cycleIdSet, getCallees, getCallers } from '../lib/relations';
import { FunctionLink } from './FunctionLink';
import { StatusBadge } from './StatusBadge';

interface SidePanelProps {
  data: ProjectData;
  fn: FunctionRecord;
  onNavigate: (id: string) => void;
  onClose: () => void;
}

interface RelationListProps {
  title: string;
  empty: string;
  items: FunctionRecord[];
  onNavigate: (id: string) => void;
}

function RelationList({ title, empty, items, onNavigate }: RelationListProps) {
  return (
    <section className="side-panel-section">
      <h3>
        {title} ({items.length})
      </h3>
      {items.length === 0 ? (
        <p className="empty-state">{empty}</p>
      ) : (
        <ul>
          {items.map((item) => (
            <li key={item.id}>
              <FunctionLink fn={item} onClick={(f) => onNavigate(f.id)} />
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

export function SidePanel({ data, fn, onNavigate, onClose }: SidePanelProps) {
  const inCycle = useMemo(() => cycleIdSet(data.cycles).has(fn.id), [data.cycles, fn.id]);
  const callers = useMemo(() => getCallers(data, fn.id), [data, fn.id]);
  const callees = useMemo(() => getCallees(data, fn.id), [data, fn.id]);

  return (
    <aside className="side-panel">
      <div className="side-panel-header">
        <h2>{fn.name}</h2>
        <button type="button" className="side-panel-close" aria-label="Close" onClick={onClose}>
          ×
        </button>
      </div>
      <dl className="side-panel-details">
        <dt>File</dt>
        <dd>{fn.file}</dd>
        <dt>Lines</dt>
        <dd>
          {fn.start_line}–{fn.end_line}
        </dd>
        <dt>Complexity</dt>
        <dd>{fn.complexity}</dd>
        <dt>Status</dt>
        <dd>
          <StatusBadge status={fn.status} />
        </dd>
      </dl>
      {inCycle && <p className="cycle-note">Part of a call cycle</p>}
      <RelationList title="Callers" empty="No callers" items={callers} onNavigate={onNavigate} />
      <RelationList title="Callees" empty="No callees" items={callees} onNavigate={onNavigate} />
    </aside>
  );
}

import { useMemo } from 'react';
import type { FunctionRecord } from '../types';
import { groupByStatus } from '../lib/groups';
import { FunctionTable } from './FunctionTable';

interface DeadCodeTabProps {
  functions: FunctionRecord[];
  onPick: (fn: FunctionRecord) => void;
}

export function DeadCodeTab({ functions, onPick }: DeadCodeTabProps) {
  const groups = useMemo(() => groupByStatus(functions), [functions]);
  return (
    <div className="dead-code-tab">
      <FunctionTable title="Dead" fns={groups.dead} onPick={onPick} />
      <FunctionTable title="Public API" fns={groups.publicApi} onPick={onPick} />
    </div>
  );
}

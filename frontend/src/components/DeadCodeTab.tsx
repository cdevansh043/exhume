import { useMemo } from 'react';
import type { FunctionRecord } from '../types';
import { groupByStatus } from '../lib/groups';
import { STATUS_LABELS } from '../lib/theme';
import { FunctionTable } from './FunctionTable';

interface DeadCodeTabProps {
  functions: FunctionRecord[];
  onPick: (fn: FunctionRecord) => void;
}

export function DeadCodeTab({ functions, onPick }: DeadCodeTabProps) {
  const groups = useMemo(() => groupByStatus(functions), [functions]);
  return (
    <div className="dead-code-tab">
      <FunctionTable title={STATUS_LABELS.dead} fns={groups.dead} onPick={onPick} />
      <FunctionTable title={STATUS_LABELS.public_api} fns={groups.publicApi} onPick={onPick} />
    </div>
  );
}

import type { FunctionRecord, Status } from '../types';

export function groupByStatus(fns: FunctionRecord[]): {
  dead: FunctionRecord[];
  publicApi: FunctionRecord[];
} {
  return {
    dead: fns.filter((f) => f.status === 'dead'),
    publicApi: fns.filter((f) => f.status === 'public_api'),
  };
}

export function distinctFiles(fns: FunctionRecord[]): string[] {
  return Array.from(new Set(fns.map((f) => f.file))).sort();
}

export function statusCounts(fns: FunctionRecord[]): Record<Status, number> {
  const counts: Record<Status, number> = { live: 0, public_api: 0, dead: 0 };
  for (const f of fns) counts[f.status] += 1;
  return counts;
}

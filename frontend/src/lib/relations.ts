import type { FunctionRecord, ProjectData } from '../types';

function byName(a: FunctionRecord, b: FunctionRecord): number {
  if (a.name < b.name) return -1;
  if (a.name > b.name) return 1;
  return a.id < b.id ? -1 : a.id > b.id ? 1 : 0;
}

function related(
  data: ProjectData,
  id: string,
  from: 'source' | 'target',
  to: 'source' | 'target',
): FunctionRecord[] {
  const byId = new Map<string, FunctionRecord>();
  for (const fn of data.functions) byId.set(fn.id, fn);
  const found = new Map<string, FunctionRecord>();
  for (const e of data.edges) {
    if (e[from] !== id) continue;
    const other = byId.get(e[to]);
    if (other) found.set(other.id, other);
  }
  return [...found.values()].sort(byName);
}

/** Functions that call `id`, sorted by name, unique by id; unknown ends ignored. */
export function getCallers(data: ProjectData, id: string): FunctionRecord[] {
  return related(data, id, 'target', 'source');
}

/** Functions called by `id`, sorted by name, unique by id; unknown ends ignored. */
export function getCallees(data: ProjectData, id: string): FunctionRecord[] {
  return related(data, id, 'source', 'target');
}

/** Set of all function ids that appear in any cycle. */
export function cycleIdSet(cycles: string[][]): Set<string> {
  const ids = new Set<string>();
  for (const cycle of cycles) for (const id of cycle) ids.add(id);
  return ids;
}

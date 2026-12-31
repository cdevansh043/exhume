import type { Hotspot, HotspotKey, SortState } from '../types';

export const DEFAULT_SORT: SortState = { key: 'score', dir: 'desc' };

function compareValues(a: string | number, b: string | number): number {
  if (typeof a === 'number' && typeof b === 'number') return a - b;
  return String(a).localeCompare(String(b));
}

export function sortRows(rows: Hotspot[], s: SortState): Hotspot[] {
  const sign = s.dir === 'asc' ? 1 : -1;
  return [...rows].sort((a, b) => sign * compareValues(a[s.key], b[s.key]));
}

export function nextSort(current: SortState, clicked: HotspotKey): SortState {
  if (current.key === clicked) {
    return { key: clicked, dir: current.dir === 'asc' ? 'desc' : 'asc' };
  }
  return { key: clicked, dir: 'asc' };
}

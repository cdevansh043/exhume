import type { FunctionRecord } from '../types';

/**
 * Case-insensitive substring search on function names.
 * Blank or whitespace-only queries return []. Prefix matches come first,
 * then alphabetical by name within each group.
 */
export function searchFunctions(fns: FunctionRecord[], query: string): FunctionRecord[] {
  const q = query.trim().toLowerCase();
  if (q === '') return [];

  const prefix: FunctionRecord[] = [];
  const other: FunctionRecord[] = [];
  for (const fn of fns) {
    const name = fn.name.toLowerCase();
    if (name.startsWith(q)) prefix.push(fn);
    else if (name.includes(q)) other.push(fn);
  }

  const byName = (a: FunctionRecord, b: FunctionRecord): number =>
    a.name.toLowerCase().localeCompare(b.name.toLowerCase()) || a.name.localeCompare(b.name);
  return [...prefix.sort(byName), ...other.sort(byName)];
}

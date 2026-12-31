import type { FunctionRecord } from '../types';

export function ensureFileVisible(
  filter: string | null,
  fnFile: string,
): string | null {
  return filter === null || filter === fnFile ? filter : fnFile;
}

export function reconcileSelection(
  selectedId: string | null,
  visible: FunctionRecord[],
): string | null {
  if (selectedId === null) return null;
  return visible.some((f) => f.id === selectedId) ? selectedId : null;
}

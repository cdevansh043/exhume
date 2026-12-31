import type { FunctionRecord } from '../types';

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

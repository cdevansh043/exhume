import { useEffect, useState } from 'react';
import type { LoadState, ProjectData } from '../types';

function isObject(v: unknown): v is Record<string, unknown> {
  return typeof v === 'object' && v !== null && !Array.isArray(v);
}

/** Returns a description of the first shape problem, or null if valid. */
export function validateShape(v: unknown): string | null {
  if (!isObject(v)) return 'expected a JSON object';
  if (!isObject(v.meta)) return 'missing "meta" object';
  for (const key of ['functions', 'edges', 'cycles', 'hotspots']) {
    if (!Array.isArray(v[key])) return `missing "${key}" array`;
  }
  return null;
}

function errorText(e: unknown): string {
  return e instanceof Error ? e.message : String(e);
}

export function useProjectData(): LoadState {
  const [state, setState] = useState<LoadState>({ kind: 'loading' });

  useEffect(() => {
    let cancelled = false;
    const set = (s: LoadState) => {
      if (!cancelled) setState(s);
    };

    (async () => {
      let res: Response;
      try {
        res = await fetch(`${import.meta.env.BASE_URL}project.json`);
      } catch (e) {
        set({ kind: 'error', message: `Failed to load project.json: ${errorText(e)}` });
        return;
      }
      if (!res.ok) {
        set({
          kind: 'error',
          message: `Failed to load project.json: ${res.status} ${res.statusText}`.trim(),
        });
        return;
      }
      let json: unknown;
      try {
        json = await res.json();
      } catch (e) {
        set({ kind: 'error', message: `Invalid project.json: ${errorText(e)}` });
        return;
      }
      const problem = validateShape(json);
      if (problem) {
        set({ kind: 'error', message: `Invalid project.json: ${problem}` });
        return;
      }
      set({ kind: 'ready', data: json as ProjectData });
    })();

    return () => {
      cancelled = true;
    };
  }, []);

  return state;
}

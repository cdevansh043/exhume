export type Status = 'live' | 'public_api' | 'dead';

export interface Meta {
  project: string;
  files: number;
  functions: number;
  excluded: string[];
}

export interface FunctionRecord {
  id: string;
  name: string;
  file: string;
  is_static: boolean;
  complexity: number;
  start_line: number;
  end_line: number;
  fan_in: number;
  fan_out: number;
  status: Status;
}

export interface Edge {
  source: string;
  target: string;
  kind: string;
}

export interface Hotspot {
  file: string;
  churn: number;
  max_complexity: number;
  score: number;
}

export interface ProjectData {
  meta: Meta;
  functions: FunctionRecord[];
  edges: Edge[];
  cycles: string[][];
  hotspots: Hotspot[];
}

export type LoadState =
  | { kind: 'loading' }
  | { kind: 'error'; message: string }
  | { kind: 'ready'; data: ProjectData };

export type HotspotKey = keyof Hotspot;
export type SortDir = 'asc' | 'desc';
export interface SortState {
  key: HotspotKey;
  dir: SortDir;
}

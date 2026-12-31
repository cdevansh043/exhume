import type { ElementDefinition } from 'cytoscape';
import type { FunctionRecord, ProjectData } from '../types';
import { cycleIdSet } from './relations';

export const MIN_NODE_SIZE = 16;
export const HUB_FAN_IN = 5;

export function nodeSize(fanIn: number): number {
  return MIN_NODE_SIZE + 7 * Math.sqrt(Math.max(fanIn, 0));
}

export function visibleFunctions(
  data: ProjectData,
  file: string | null,
): FunctionRecord[] {
  return file === null
    ? data.functions
    : data.functions.filter((f) => f.file === file);
}

export function buildElements(
  data: ProjectData,
  file: string | null,
): ElementDefinition[] {
  const fns = visibleFunctions(data, file);
  const visible = new Set(fns.map((f) => f.id));
  const inCycle = cycleIdSet(data.cycles);

  const nodes: ElementDefinition[] = fns.map((f) => ({
    group: 'nodes',
    data: {
      id: f.id,
      label: f.name,
      size: nodeSize(f.fan_in),
      status: f.status,
      inCycle: inCycle.has(f.id),
      hub: f.fan_in >= HUB_FAN_IN,
    },
  }));

  const seen = new Set<string>();
  const edges: ElementDefinition[] = [];
  for (const e of data.edges) {
    if (!visible.has(e.source) || !visible.has(e.target)) continue;
    const id = `${e.source}->${e.target}`;
    if (seen.has(id)) continue;
    seen.add(id);
    edges.push({
      group: 'edges',
      data: { id, source: e.source, target: e.target },
    });
  }

  return [...nodes, ...edges];
}

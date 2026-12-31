import type { Status } from '../types';

export const STATUS_COLORS: Record<Status, string> = {
  live: '#78909c',
  public_api: '#4caf50',
  dead: '#e53935',
};

export const CYCLE_COLOR = '#fb8c00';
export const SELECTED_COLOR = '#ffffff';
export const EDGE_COLOR = '#607080';

export const STATUS_LABELS: Record<Status, string> = {
  live: 'Live',
  public_api: 'Public API',
  dead: 'Dead',
};

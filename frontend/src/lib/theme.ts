import type { Status } from '../types';

export const STATUS_COLORS: Record<Status, string> = {
  live: '#78909c',
  public_api: '#4caf50',
  dead: '#e53935',
};

export const CYCLE_COLOR = '#fb8c00';
export const SELECTED_COLOR = '#ffffff';
export const EDGE_COLOR = '#607080';
export const HIGHLIGHT_EDGE_COLOR = '#b0c4d8';
export const LABEL_COLOR = '#d0d8e0';

export const STATUS_LABELS: Record<Status, string> = {
  live: 'Internal',
  public_api: 'Public API (unused internally)',
  dead: 'Dead (static, unused)',
};

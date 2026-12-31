import type { StylesheetJson } from 'cytoscape';
import {
  CYCLE_COLOR,
  EDGE_COLOR,
  HIGHLIGHT_EDGE_COLOR,
  LABEL_COLOR, SELECTED_COLOR, STATUS_COLORS } from './theme';

export const cyStyle: StylesheetJson = [
  {
    selector: 'node',
    style: {
      width: 'data(size)',
      height: 'data(size)',
      'background-color': STATUS_COLORS.live,
      'border-width': 0,
    },
  },
  { selector: 'node[status = "live"]', style: { 'background-color': STATUS_COLORS.live } },
  { selector: 'node[status = "public_api"]', style: { 'background-color': STATUS_COLORS.public_api } },
  { selector: 'node[status = "dead"]', style: { 'background-color': STATUS_COLORS.dead } },
  {
    selector: 'node[?inCycle]',
    style: { 'border-width': 3, 'border-color': CYCLE_COLOR },
  },
  {
    selector: 'node.selected',
    style: {
      'border-width': 4,
      'border-color': SELECTED_COLOR,
      'underlay-color': SELECTED_COLOR,
      'underlay-opacity': 0.25,
      'underlay-padding': 6,
    },
  },
  {
    selector: 'node[?hub], node.hover, node.highlight, node.selected',
    style: {
      label: 'data(label)',
      color: LABEL_COLOR,
      'font-size': 9,
      'text-valign': 'bottom',
      'text-margin-y': 4,
    },
  },
  { selector: 'node.faded', style: { opacity: 0.15, label: '' } },
  { selector: 'edge.faded', style: { opacity: 0.05, 'target-arrow-shape': 'none' } },
  {
    selector: 'edge.highlight',
    style: {
      opacity: 1,
      width: 2,
      'line-color': HIGHLIGHT_EDGE_COLOR,
      'target-arrow-color': HIGHLIGHT_EDGE_COLOR,
    },
  },
  {
    selector: 'edge',
    style: {
      width: 1,
      'line-color': EDGE_COLOR,
      'target-arrow-color': EDGE_COLOR,
      'target-arrow-shape': 'triangle',
      'curve-style': 'bezier',
      'arrow-scale': 0.7,
      opacity: 0.6,
    },
  },
];

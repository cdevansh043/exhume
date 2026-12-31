import { useEffect, useRef } from 'react';
import type { RefObject } from 'react';
import cytoscape from 'cytoscape';
import type { Core, ElementDefinition } from 'cytoscape';
import { cyStyle } from '../lib/cyStyle';

export interface FocusRequest {
  id: string;
  n: number;
}

export interface UseCytoscapeOptions {
  container: RefObject<HTMLDivElement | null>;
  elements: ElementDefinition[];
  selectedId: string | null;
  onSelect(id: string): void;
  onClear(): void;
  focusRequest: FocusRequest | null;
}

const FOCUS_ZOOM = 1.5;

export function useCytoscape(opts: UseCytoscapeOptions): void {
  const { container, elements, selectedId, focusRequest } = opts;
  const cyRef = useRef<Core | null>(null);
  const onSelectRef = useRef(opts.onSelect);
  const onClearRef = useRef(opts.onClear);
  const selectedRef = useRef(selectedId);
  onSelectRef.current = opts.onSelect;
  onClearRef.current = opts.onClear;
  selectedRef.current = selectedId;

  // Create once, destroy on unmount.
  useEffect(() => {
    if (!container.current) return;
    const cy = cytoscape({
      container: container.current,
      style: cyStyle,
      elements: [],
    });
    cy.on('tap', 'node', (evt) => onSelectRef.current(evt.target.id()));
    cy.on('mouseover', 'node', (evt) => evt.target.addClass('hover'));
    cy.on('mouseout', 'node', (evt) => evt.target.removeClass('hover'));
    cy.on('tap', (evt) => {
      if (evt.target === cy) onClearRef.current();
    });
    cyRef.current = cy;
    // Keep the canvas in sync when the container changes size.
    const observer = new ResizeObserver(() => {
      if (!cy.destroyed()) cy.resize();
    });
    observer.observe(container.current);
    return () => {
      observer.disconnect();
      cy.destroy();
      cyRef.current = null;
    };
  }, [container]);

  // Replace elements and re-run cose. Stop the layout on cleanup so a
  // StrictMode remount never animates a destroyed instance.
  useEffect(() => {
    const cy = cyRef.current;
    if (!cy) return;
    cy.batch(() => {
      cy.elements().remove();
      cy.add(elements);
    });
    if (selectedRef.current) cy.getElementById(selectedRef.current).addClass('selected');
    cy.resize();
    const layout = cy.layout({ name: 'cose', animate: false, fit: true, padding: 30 });
    layout.run();
    return () => {
      layout.stop();
    };
  }, [elements]);

  // Sync the selected class.
  useEffect(() => {
    const cy = cyRef.current;
    if (!cy) return;
    cy.nodes().removeClass('selected');
    if (selectedId) cy.getElementById(selectedId).addClass('selected');
    // Neighborhood focus: fade everything except the selection and its neighbors.
    cy.elements().removeClass('faded highlight');
    const node = selectedId ? cy.getElementById(selectedId) : null;
    if (node && node.nonempty()) {
      cy.elements().addClass('faded');
      node.closedNeighborhood().removeClass('faded').addClass('highlight');
    }
  }, [selectedId, elements]);

  // Center and zoom on request.
  useEffect(() => {
    const cy = cyRef.current;
    if (!cy || !focusRequest) return;
    const node = cy.getElementById(focusRequest.id);
    if (node.empty()) return;
    cy.animate({ center: { eles: node }, zoom: FOCUS_ZOOM }, { duration: 400 });
  }, [focusRequest]);
}

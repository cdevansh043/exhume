import { useRef } from 'react';
import type { ElementDefinition } from 'cytoscape';
import { useCytoscape } from '../hooks/useCytoscape';
import type { FocusRequest } from '../hooks/useCytoscape';

interface GraphViewProps {
  elements: ElementDefinition[];
  selectedId: string | null;
  onSelect(id: string): void;
  onClear(): void;
  focusRequest: FocusRequest | null;
}

export function GraphView(props: GraphViewProps) {
  const { elements, selectedId, onSelect, onClear, focusRequest } = props;
  const containerRef = useRef<HTMLDivElement>(null);
  useCytoscape({ container: containerRef, elements, selectedId, onSelect, onClear, focusRequest });
  return <div ref={containerRef} className="graph-view" data-testid="graph-view" />;
}

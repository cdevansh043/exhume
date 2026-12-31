import { useEffect, useMemo } from 'react';
import type { ProjectData } from '../types';
import type { FocusRequest } from '../hooks/useCytoscape';
import { buildElements, visibleFunctions } from '../lib/graph';
import { distinctFiles, statusCounts } from '../lib/groups';
import { reconcileSelection } from '../lib/selection';
import { FileFilter } from './FileFilter';
import { GraphView } from './GraphView';
import Legend from './Legend';
import { SearchBox } from './SearchBox';
import { SidePanel } from './SidePanel';

interface GraphTabProps {
  data: ProjectData;
  selectedId: string | null;
  fileFilter: string | null;
  onSelect: (id: string) => void;
  onClear: () => void;
  onFilterChange: (file: string | null) => void;
  focusRequest: FocusRequest | null;
}

export function GraphTab(props: GraphTabProps) {
  const { data, selectedId, fileFilter, onSelect, onClear, onFilterChange, focusRequest } = props;

  const elements = useMemo(() => buildElements(data, fileFilter), [data, fileFilter]);
  const visible = useMemo(() => visibleFunctions(data, fileFilter), [data, fileFilter]);
  const counts = useMemo(() => statusCounts(data.functions), [data.functions]);
  const files = useMemo(() => distinctFiles(data.functions), [data.functions]);
  const selectedFn = useMemo(
    () => (selectedId === null ? undefined : data.functions.find((f) => f.id === selectedId)),
    [data.functions, selectedId],
  );

  useEffect(() => {
    if (selectedId !== null && reconcileSelection(selectedId, visible) === null) onClear();
  }, [selectedId, visible, onClear]);

  return (
    <div className="graph-tab">
      <div className="graph-toolbar">
        <div className="graph-toolbar-search">
          <SearchBox functions={data.functions} onPick={(fn) => onSelect(fn.id)} />
        </div>
        <FileFilter files={files} value={fileFilter} onChange={onFilterChange} />
      </div>
      <div className="graph-main">
        <GraphView
          elements={elements}
          selectedId={selectedId}
          onSelect={onSelect}
          onClear={onClear}
          focusRequest={focusRequest}
        />
        {selectedFn && (
          <SidePanel data={data} fn={selectedFn} onNavigate={onSelect} onClose={onClear} />
        )}
      </div>
      <Legend counts={counts} />
    </div>
  );
}

import { useCallback, useState } from 'react';
import type { ProjectData } from './types';
import type { FocusRequest } from './hooks/useCytoscape';
import { useProjectData } from './hooks/useProjectData';
import { visibleFunctions } from './lib/graph';
import { ensureFileVisible, reconcileSelection } from './lib/selection';
import { DeadCodeTab } from './components/DeadCodeTab';
import { GraphTab } from './components/GraphTab';
import { Header } from './components/Header';
import HotspotsTab from './components/HotspotsTab';
import { ErrorView, LoadingView } from './components/StatusViews';
import { TabBar } from './components/TabBar';
import type { Tab } from './components/TabBar';

function Viewer({ data }: { data: ProjectData }) {
  const [tab, setTab] = useState<Tab>('graph');
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [fileFilter, setFileFilter] = useState<string | null>(null);
  const [focusRequest, setFocusRequest] = useState<FocusRequest | null>(null);

  const clearSelection = useCallback(() => setSelectedId(null), []);

  const selectFunction = useCallback(
    (id: string) => {
      const fn = data.functions.find((f) => f.id === id);
      if (!fn) return;
      setFileFilter((cur) => ensureFileVisible(cur, fn.file));
      setSelectedId(id);
      setTab('graph');
      setFocusRequest((cur) => ({ id, n: (cur?.n ?? 0) + 1 }));
    },
    [data.functions],
  );

  const filterToFile = useCallback(
    (file: string | null) => {
      setFileFilter(file);
      setTab('graph');
      setSelectedId((cur) => reconcileSelection(cur, visibleFunctions(data, file)));
    },
    [data],
  );

  return (
    <div className="app">
      <Header meta={data.meta} />
      <TabBar tab={tab} onChange={setTab} />
      <main className="app-main">
        {tab === 'graph' && (
          <GraphTab
            data={data}
            selectedId={selectedId}
            fileFilter={fileFilter}
            onSelect={selectFunction}
            onClear={clearSelection}
            onFilterChange={filterToFile}
            focusRequest={focusRequest}
          />
        )}
        {tab === 'hotspots' && (
          <HotspotsTab hotspots={data.hotspots} onPickFile={filterToFile} />
        )}
        {tab === 'dead' && (
          <DeadCodeTab functions={data.functions} onPick={(fn) => selectFunction(fn.id)} />
        )}
      </main>
    </div>
  );
}

export default function App() {
  const state = useProjectData();
  if (state.kind === 'loading') return <LoadingView />;
  if (state.kind === 'error') return <ErrorView message={state.message} />;
  return <Viewer data={state.data} />;
}

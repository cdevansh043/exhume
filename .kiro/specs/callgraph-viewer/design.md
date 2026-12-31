# Design Document

## Overview

The Callgraph Viewer is a client-only single-page app. It fetches `/project.json` (served from `frontend/public/`), builds an in-memory model, and renders three tabs: Graph, Hotspots, and Dead Code.

Key decisions:

- **Pure logic is separated from rendering.** All data derivation (caller/callee lookup, filtering, sorting, search, node sizing, grouping) lives in `src/lib/*.ts` as pure functions. Components only wire state to these functions. This keeps components small (rule: about 150 lines or less) and makes the logic testable without a DOM.
- **Cytoscape is used imperatively inside one component** (`GraphView`) through a `useCytoscape` hook. React state owns selection and file filter; the hook syncs them to Cytoscape. Cytoscape is not allowed to own application state.
- **Filtering rebuilds the visible element set** and re-runs `cose`, instead of hiding elements with CSS. This matches Requirement 7.5, because `cose` lays out only visible nodes meaningfully.
- **State lives in `App`** (`useState` plus a small `useReducer`-free approach). No state library is added, because the only extra dependency allowed is `cytoscape`.
- **Styling is plain CSS** with CSS variables in `src/styles.css`. No CSS framework.
- **Colors** come from one module (`src/lib/theme.ts`) and are reused by the Cytoscape stylesheet, the Legend, and status badges: live = blue-grey `#78909c`, public_api = green `#4caf50`, dead = red `#e53935`, cycle outline = orange `#fb8c00`.
- **Test tooling.** Property tests need `vitest` and `fast-check`. The project rule allows only `cytoscape` as an extra dependency, so these would be devDependencies only and need the user's approval. The test tasks are marked optional for this reason.

## Architecture

```mermaid
flowchart TD
  A[main.tsx] --> B[App]
  B --> C[useProjectData: fetch /project.json]
  B --> D[Header]
  B --> E[TabBar]
  B --> F{active tab}
  F -->|graph| G[GraphTab]
  F -->|hotspots| H[HotspotsTab]
  F -->|dead| I[DeadCodeTab]
  G --> J[Toolbar: SearchBox + FileFilter]
  G --> K[GraphView + useCytoscape]
  G --> L[SidePanel]
  G --> M[Legend]
  K --> N[lib/graph.ts buildElements]
  L --> O[lib/relations.ts getCallers/getCallees]
  H --> P[lib/sort.ts]
  I --> Q[lib/groups.ts]
  J --> R[lib/search.ts]
```

### State ownership (in `App`)

| State | Type | Changed by |
| --- | --- | --- |
| `data` | `LoadState` (loading, error, ready) | `useProjectData` |
| `tab` | `'graph' \| 'hotspots' \| 'dead'` | TabBar, row clicks |
| `selectedId` | `string \| null` | node click, panel links, search, Dead Code click |
| `fileFilter` | `string \| null` (`null` = all files) | FileFilter, Hotspots row click, search |

Navigation helpers in `App`:

- `selectFunction(id)`: finds the Function, calls `ensureFileVisible(fileFilter, fn.file)`, sets `selectedId`, and switches to the graph tab.
- `filterToFile(file)`: sets `fileFilter`, switches to the graph tab, and clears the selection if it is no longer visible (`reconcileSelection`).

## Components and Interfaces

### Folder layout

```
frontend/
  index.html
  package.json, tsconfig.json, vite.config.ts
  public/project.json
  src/
    main.tsx
    App.tsx
    types.ts
    styles.css
    lib/
      theme.ts        colors and size constants
      graph.ts        buildElements, visibleFunctions, nodeSize
      relations.ts    getCallers, getCallees, cycleIds
      search.ts       searchFunctions
      sort.ts         sortRows, nextSort
      groups.ts       groupByStatus, distinctFiles
      selection.ts    ensureFileVisible, reconcileSelection
    hooks/
      useProjectData.ts
      useCytoscape.ts
    components/
      Header.tsx, TabBar.tsx, Legend.tsx, StatusBadge.tsx
      GraphTab.tsx, GraphView.tsx, SidePanel.tsx, FunctionLink.tsx
      SearchBox.tsx, FileFilter.tsx
      HotspotsTab.tsx, DeadCodeTab.tsx, FunctionTable.tsx
```

### `src/types.ts`

```ts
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
export interface SortState { key: HotspotKey; dir: SortDir }
```

`useProjectData` validates the minimal shape after `JSON.parse` (an object with `functions`, `edges`, `cycles`, and `hotspots` arrays and a `meta` object). If the check fails it returns the `error` state.

### Pure library interfaces

```ts
// lib/graph.ts
export const MIN_NODE_SIZE = 16;
export function nodeSize(fanIn: number): number;           // MIN_NODE_SIZE + 7 * Math.sqrt(max(fanIn, 0))
export function visibleFunctions(data: ProjectData, file: string | null): FunctionRecord[];
export function buildElements(
  data: ProjectData,
  file: string | null,
): ElementDefinition[];                                     // nodes + edges, dangling edges skipped

// lib/relations.ts
export function getCallers(data: ProjectData, id: string): FunctionRecord[];
export function getCallees(data: ProjectData, id: string): FunctionRecord[];
export function cycleIdSet(cycles: string[][]): Set<string>;

// lib/search.ts
export function searchFunctions(fns: FunctionRecord[], query: string): FunctionRecord[];

// lib/sort.ts
export function sortRows(rows: Hotspot[], s: SortState): Hotspot[];   // returns a new array
export function nextSort(current: SortState, clicked: HotspotKey): SortState;
export const DEFAULT_SORT: SortState;                                 // { key: 'score', dir: 'desc' }

// lib/groups.ts
export function groupByStatus(fns: FunctionRecord[]): { dead: FunctionRecord[]; publicApi: FunctionRecord[] };
export function distinctFiles(fns: FunctionRecord[]): string[];       // sorted, unique

// lib/selection.ts
export function ensureFileVisible(filter: string | null, fnFile: string): string | null;
export function reconcileSelection(
  selectedId: string | null,
  visible: FunctionRecord[],
): string | null;
```

Behavior notes:

- `buildElements` marks each node with `data.inCycle = true` when its id is in `cycleIdSet`. It sets `data.size = nodeSize(fan_in)` and `data.status`. It emits an edge only if both endpoint ids belong to the visible function set (this also covers dangling ids, Requirement 2.8).
- `getCallers` and `getCallees` return Functions sorted by name, de-duplicated by id, and ignore edges whose other end is unknown.
- `searchFunctions` returns `[]` for an empty or whitespace-only query. Otherwise it returns functions whose lowercased `name` contains the lowercased trimmed query, ordered with prefix matches first, then alphabetical.
- `nextSort(current, clicked)`: same key flips direction; a new key starts `asc` (Requirement 4.4, 4.5).
- `ensureFileVisible(filter, file)` returns `filter` unchanged when `filter` is `null` or equals `file`, and returns `file` otherwise. Hence the result always shows `file`.
- `reconcileSelection(id, visible)` returns `id` when it is in `visible`, else `null`.

### React components

| Component | Props | Responsibility |
| --- | --- | --- |
| `App` | none | Holds state, loading/error views, tab switching. |
| `Header` | `meta` | Project name, file count, function count. |
| `TabBar` | `tab`, `onChange` | Three tab buttons. |
| `GraphTab` | `data`, `selectedId`, `fileFilter`, handlers | Lays out toolbar, graph, side panel, legend. |
| `GraphView` | `data`, `fileFilter`, `selectedId`, `onSelect`, `onClear`, `focusRequest` | Mounts the Cytoscape container via `useCytoscape`. |
| `SidePanel` | `data`, `fn`, `onNavigate`, `onClose` | Details plus caller/callee lists. |
| `FunctionLink` | `fn`, `onClick` | Clickable function name button. |
| `SearchBox` | `functions`, `onPick` | Input, result list, "no matches" message, Enter handling. |
| `FileFilter` | `files`, `value`, `onChange` | `<select>` with "All files" option. |
| `Legend` | none | Status swatches, cycle outline, size note. |
| `HotspotsTab` | `hotspots`, `onPickFile` | Sortable table, empty state. |
| `DeadCodeTab` | `functions`, `onPick` | Two sections using `FunctionTable`. |
| `FunctionTable` | `title`, `fns`, `onPick` | Count heading, rows, empty state. |
| `StatusBadge` | `status` | Colored status label. |

### `useCytoscape` hook

```ts
function useCytoscape(opts: {
  container: RefObject<HTMLDivElement>;
  elements: ElementDefinition[];     // from buildElements
  selectedId: string | null;
  onSelect(id: string): void;
  onClear(): void;
  focusRequest: { id: string; n: number } | null;   // n increments to re-trigger centering
}): void;
```

- Creates the instance once on mount with the stylesheet from `theme.ts` and `layout: { name: 'cose' }`; destroys it on unmount.
- When `elements` changes, it replaces the elements and runs `cose` again (Requirement 7.5).
- `tap` on a node calls `onSelect(id)`. `tap` on the core (background) calls `onClear()`.
- When `selectedId` changes, it toggles the `selected` class on the matching node. When `focusRequest` changes, it animates `cy.animate({ center: { eles: node }, zoom })` to center the node (Requirements 3.7, 6.3).
- Stylesheet: node `width`/`height` from `data(size)`, `background-color` by `data(status)`, `border-width: 3` and `border-color: #fb8c00` for `node[?inCycle]`, a distinct highlight style for `node.selected`, and edges as thin grey directed arrows.

## Data Models

The data model is `ProjectData` from `src/types.ts` (above). Derived structures, all computed with `useMemo` in `App` or `GraphTab`:

- `fnById: Map<string, FunctionRecord>`: lookup for the side panel and navigation.
- `cycleIds: Set<string>`: from `cycles`.
- `files: string[]`: from `distinctFiles(functions)`.
- `elements: ElementDefinition[]`: from `buildElements(data, fileFilter)`.

Cytoscape node data: `{ id, label: name, size, status, inCycle }`. Edge data: `{ id: "source->target", source, target }`. Edge ids are built from the endpoints, and duplicate edges with the same endpoints are collapsed to one.

## Error Handling

| Situation | Handling |
| --- | --- |
| Network failure or non-2xx on `/project.json` | `useProjectData` returns `{ kind: 'error', message }` with the status or error text. `App` shows the message in a full-page error view (Req 1.3). |
| Invalid JSON or wrong shape | Same error state with message "Invalid project.json: ...". |
| Edge references an unknown function id | `buildElements` skips the edge silently (Req 2.8). |
| Cycle lists an unknown id | `cycleIdSet` keeps it, but it matches no node, so it has no effect. |
| Selected id no longer exists in `fnById` | `SidePanel` is not rendered and `selectedId` is cleared. |
| Search with no matches | `SearchBox` shows "No matches" (Req 6.5). |
| Empty `hotspots`, empty Dead or Public API group | Each shows its empty-state message (Req 4.8, 5.6). |
| Empty callers or callees | The list shows "No callers" or "No callees" (Req 3.5, 3.6). |

## Testing Strategy

**Property-based tests** cover the pure functions in `src/lib`, using `fast-check` with `vitest`. Each property runs at least 100 iterations (`numRuns: 100` or more). Each test carries a tag comment: `// Feature: callgraph-viewer, Property N: <title>`. Generators produce `ProjectData` with random function ids, files, statuses, `fan_in` values, edges (including dangling ones), and cycles.

**Example-based tests** (React Testing Library would be needed for DOM tests; because it is another dependency, these are manual checks unless the user approves it) cover:

- Loading indicator, error view, and header values (Req 1).
- Stylesheet content: `cose` layout name, status colors, orange cycle outline (Req 2.2, 2.5, 2.6).
- Side panel fields, empty states, navigation, background click, highlight (Req 3).
- Tab switching, sort indicators, row click to filter (Req 4.1, 4.2, 4.6, 4.7).
- Dead Code layout and navigation (Req 5.1, 5.4, 5.5, 5.7).
- Search box visibility, Enter handling, no-match message (Req 6).
- Legend contents (Req 8).

**Smoke checks** run `npm run build`, `npx tsc --noEmit`, a check that `package.json` has `cytoscape` as the only non-React runtime dependency, and a line count check that no component file exceeds about 150 lines (Req 9).

**Manual check:** open the app with the sample cJSON `project.json` (154 functions, 277 edges, 3 cycles) to confirm the layout is readable and interactions work.

## Correctness Properties

*A property is a statement that must hold for all valid inputs. Each property below maps to one `fast-check` test of at least 100 iterations.*

### Property 1: Graph elements mirror the data

*For any* `ProjectData` and any file filter `null`, `buildElements` produces exactly one node per Function, and exactly one edge for each distinct `(source, target)` pair whose two ids both exist in `functions`. Edges with an unknown endpoint never appear and never cause an error.

**Validates: Requirements 2.1, 2.8**

### Property 2: Node size is monotonic and bounded below

*For any* non-negative integers `a <= b`, `nodeSize(a) <= nodeSize(b)`, and *for any* non-negative integer `n`, `nodeSize(n) >= MIN_NODE_SIZE`.

**Validates: Requirements 2.3, 2.4**

### Property 3: Cycle flag matches cycle membership

*For any* `ProjectData`, a node produced by `buildElements` has `inCycle === true` if and only if its id appears in at least one list in `cycles`.

**Validates: Requirements 2.6**

### Property 4: Callers and callees match the edge list

*For any* `ProjectData` and any Function id, `getCallers` returns exactly the Functions that are the `source` of an edge whose `target` is that id, and `getCallees` returns exactly the Functions that are the `target` of an edge whose `source` is that id, each without duplicates.

**Validates: Requirements 3.3, 3.4**

### Property 5: Sorting orders rows by the chosen key and keeps all rows

*For any* list of hotspot rows, any `HotspotKey`, and any direction, `sortRows` returns a permutation of the input in which consecutive rows are non-decreasing by that key for `asc` and non-increasing for `desc`. With `DEFAULT_SORT`, rows are in descending `score` order.

**Validates: Requirements 4.3, 4.4**

### Property 6: Sort toggle behavior

*For any* `SortState` and clicked key, `nextSort` flips the direction when the key equals the current key, and returns direction `asc` with the clicked key otherwise. Applying `nextSort` twice with the same key returns the original direction.

**Validates: Requirements 4.4, 4.5**

### Property 7: Status grouping is exact and disjoint

*For any* list of Functions, `groupByStatus` returns a `dead` group containing exactly the Functions with Status `dead` and a `publicApi` group containing exactly those with Status `public_api`, and no Function appears in both groups.

**Validates: Requirements 5.2, 5.3**

### Property 8: Search is case-insensitive substring matching

*For any* list of Functions and any non-empty query, `searchFunctions` returns exactly the Functions whose lowercased `name` contains the lowercased trimmed query, and returns an empty list when the query is empty or only whitespace.

**Validates: Requirements 6.2, 6.7**

### Property 9: Focusing a function makes its file visible

*For any* current filter (`null` or a file name) and any file name `f`, the filter returned by `ensureFileVisible(filter, f)` is either `null` or equal to `f`, and equals `filter` whenever `filter` was already `null` or `f`.

**Validates: Requirements 6.6**

### Property 10: Distinct files are complete and unique

*For any* list of Functions, `distinctFiles` returns exactly the set of `file` values present in the list, with no duplicates.

**Validates: Requirements 7.1**

### Property 11: File filter limits nodes and edges

*For any* `ProjectData` and any file `f`, every node from `buildElements(data, f)` belongs to a Function whose `file` is `f`, every edge has both endpoints among those nodes, and the node set equals all Functions of file `f`. *For any* `ProjectData`, `buildElements(data, null)` equals the unfiltered result of Property 1.

**Validates: Requirements 7.3, 7.4**

### Property 12: Selection survives only while visible

*For any* selected id (or `null`) and any list of visible Functions, `reconcileSelection` returns the id when it is among the visible Functions' ids, and `null` otherwise.

**Validates: Requirements 7.6**

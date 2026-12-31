# Implementation Plan: Callgraph Viewer

## Overview

Build the Callgraph Viewer in `/frontend` with React, strict TypeScript, and Vite. Implementation order: project scaffold and types, pure logic in `src/lib`, data loading and app shell, the graph tab (Cytoscape, side panel, search, file filter, legend), the Hotspots and Dead Code tabs, then wiring and final verification. Every component lives in its own file and stays under about 150 lines. Property tests use `vitest` and `fast-check` as devDependencies, which need user approval because the project rule allows only `cytoscape` as an extra dependency; they are marked optional.

## Tasks

- [x] 1. Scaffold the frontend project
  - [x] 1.1 Create the Vite React TypeScript app in `/frontend`
    - Add `package.json`, `index.html`, `vite.config.ts`, `tsconfig.json` (strict mode on), and `src/main.tsx`
    - Keep the existing `public/project.json`
    - Add `cytoscape` as the only extra dependency (and its types if the installed version does not bundle them)
    - _Requirements: 9.1, 9.2_
  - [x] 1.2 Add shared types, theme constants, and global styles
    - Create `src/types.ts` with the `ProjectData`, `FunctionRecord`, `Edge`, `Hotspot`, `Meta`, `Status`, `LoadState`, and sort types from the design
    - Create `src/lib/theme.ts` with status colors (live blue-grey, public_api green, dead red) and the orange cycle color
    - Create `src/styles.css` with dark theme CSS variables and base layout styles
    - _Requirements: 1.5, 2.5, 2.6, 8.1_
  - [x] 1.3 Add test tooling (requires user approval for devDependencies)
    - Install `vitest` and `fast-check` as devDependencies and add a `test` script that runs once (`vitest --run`)
    - _Requirements: 9.2_

- [x] 2. Implement pure logic in `src/lib`
  - [x] 2.1 Implement `lib/graph.ts`
    - `nodeSize`, `MIN_NODE_SIZE`, `visibleFunctions`, and `buildElements`
    - Node data: `id`, `label`, `size`, `status`, `inCycle`; skip edges with unknown endpoints; collapse duplicate edges
    - _Requirements: 2.1, 2.3, 2.4, 2.6, 2.8, 7.3, 7.4_
  - [x] 2.2 Implement `lib/relations.ts`
    - `getCallers`, `getCallees` (sorted by name, no duplicates), and `cycleIdSet`
    - _Requirements: 3.3, 3.4, 2.6_
  - [x] 2.3 Implement `lib/search.ts`
    - `searchFunctions`: case-insensitive substring match, empty result for blank query, prefix matches first
    - _Requirements: 6.2, 6.7_
  - [x] 2.4 Implement `lib/sort.ts`
    - `sortRows`, `nextSort`, and `DEFAULT_SORT` (`score`, `desc`)
    - _Requirements: 4.3, 4.4, 4.5_
  - [x] 2.5 Implement `lib/groups.ts` and `lib/selection.ts`
    - `groupByStatus`, `distinctFiles`, `ensureFileVisible`, `reconcileSelection`
    - _Requirements: 5.2, 5.3, 7.1, 6.6, 7.6_
  - [x] 2.6 Write property test for graph elements
    - **Property 1: Graph elements mirror the data**
    - **Validates: Requirements 2.1, 2.8**
  - [x] 2.7 Write property test for node size
    - **Property 2: Node size is monotonic and bounded below**
    - **Validates: Requirements 2.3, 2.4**
  - [x] 2.8 Write property test for the cycle flag
    - **Property 3: Cycle flag matches cycle membership**
    - **Validates: Requirements 2.6**
  - [x] 2.9 Write property test for callers and callees
    - **Property 4: Callers and callees match the edge list**
    - **Validates: Requirements 3.3, 3.4**
  - [x] 2.10 Write property test for sorting
    - **Property 5: Sorting orders rows by the chosen key and keeps all rows**
    - **Validates: Requirements 4.3, 4.4**
  - [x] 2.11 Write property test for the sort toggle
    - **Property 6: Sort toggle behavior**
    - **Validates: Requirements 4.4, 4.5**
  - [x] 2.12 Write property test for status grouping
    - **Property 7: Status grouping is exact and disjoint**
    - **Validates: Requirements 5.2, 5.3**
  - [x] 2.13 Write property test for search
    - **Property 8: Search is case-insensitive substring matching**
    - **Validates: Requirements 6.2, 6.7**
  - [x] 2.14 Write property test for focusing a function
    - **Property 9: Focusing a function makes its file visible**
    - **Validates: Requirements 6.6**
  - [x] 2.15 Write property test for distinct files
    - **Property 10: Distinct files are complete and unique**
    - **Validates: Requirements 7.1**
  - [x] 2.16 Write property test for the file filter
    - **Property 11: File filter limits nodes and edges**
    - **Validates: Requirements 7.3, 7.4**
  - [x] 2.17 Write property test for selection reconciliation
    - **Property 12: Selection survives only while visible**
    - **Validates: Requirements 7.6**

- [x] 3. Checkpoint: logic layer compiles
  - Run `npx tsc --noEmit`; if the optional tests were added, run `npm test` and fix failures. Ask the user if questions arise.

- [x] 4. Data loading and app shell
  - [x] 4.1 Implement `hooks/useProjectData.ts`
    - Fetch `/project.json`, validate the minimal shape, and return a `LoadState` (`loading`, `error` with message, `ready`)
    - _Requirements: 1.1, 1.2, 1.3_
  - [x] 4.2 Implement `Header`, `TabBar`, `StatusBadge`, and `FunctionLink` components
    - One file each; Header shows `meta.project`, `meta.files`, `meta.functions`; TabBar has Graph, Hotspots, Dead Code
    - _Requirements: 1.4, 4.1, 5.1_

- [x] 5. Graph tab
  - [x] 5.1 Implement `hooks/useCytoscape.ts`
    - Create the instance once with the themed stylesheet (size from `data(size)`, status colors, orange 3px border for `inCycle`, `selected` highlight) and `cose` layout
    - Replace elements and re-run `cose` when elements change; handle node tap and background tap; toggle `selected`; center on `focusRequest`
    - _Requirements: 2.2, 2.5, 2.6, 2.7, 3.1, 3.7, 3.8, 3.9, 6.3, 7.5_
  - [x] 5.2 Implement `components/GraphView.tsx`
    - Render the container div and call `useCytoscape`; pass selection and focus props
    - _Requirements: 2.1, 2.2, 3.1, 3.8_
  - [x] 5.3 Implement `components/SidePanel.tsx`
    - Show name, file, line range, complexity, status badge, and a cycle note when applicable
    - Show Callers and Callees lists using `FunctionLink`, with "No callers" and "No callees" empty states, and a close button
    - _Requirements: 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.10_
  - [x] 5.4 Implement `components/Legend.tsx`
    - Status swatches (live, public_api, dead), orange outline labeled "in cycle", and a note that node size reflects `fan_in`
    - _Requirements: 8.2, 8.3, 8.4, 8.5_
  - [x] 5.5 Implement `components/SearchBox.tsx`
    - Input with result list, Enter selects the first result, "No matches" message, list hidden for an empty query
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.7_
  - [x] 5.6 Implement `components/FileFilter.tsx`
    - `<select>` with an "All files" option plus `distinctFiles`
    - _Requirements: 7.1, 7.2, 7.3, 7.4_
  - [x] 5.7 Implement `components/GraphTab.tsx`
    - Compose toolbar (SearchBox, FileFilter), GraphView, SidePanel (when a Function is selected), and Legend
    - Compute `elements` with `buildElements`, and clear the selection through `reconcileSelection` when the filter hides it
    - _Requirements: 3.1, 3.8, 6.6, 7.5, 7.6, 8.5_

- [x] 6. Hotspots and Dead Code tabs
  - [x] 6.1 Implement `FunctionTable` and `DeadCodeTab`
    - Section heading with count, rows with name, file, line range, complexity, empty-state message, click to navigate
    - Separate "Dead" and "Public API" sections via `groupByStatus`
    - _Requirements: 5.2, 5.3, 5.4, 5.5, 5.6, 5.7_
  - [x] 6.2 Implement `HotspotsTab`
    - Table with file, churn, max_complexity, score; default sort by score descending; header click sorts via `nextSort`; arrow indicator on the sort column; row click calls `onPickFile`; empty-state message
    - _Requirements: 4.2, 4.3, 4.4, 4.5, 4.6, 4.7, 4.8_

- [x] 7. Wire everything in `App`
  - Own `tab`, `selectedId`, and `fileFilter` state; render loading and error views; implement `selectFunction` (uses `ensureFileVisible`, switches to Graph tab) and `filterToFile`
  - Pass handlers to GraphTab, HotspotsTab, and DeadCodeTab
  - _Requirements: 1.2, 1.3, 3.7, 4.7, 5.7, 6.3, 6.6_

- [x] 8. Final verification
  - Run `npm run build` and `npx tsc --noEmit` in `/frontend` and fix all errors
  - Check that no component file exceeds about 150 lines and that `package.json` lists only `cytoscape` as the extra runtime dependency
  - Open the app with the sample `project.json` and check each feature manually: graph rendering, node click panel, caller/callee navigation, both tabs, search, file filter, legend
  - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5_

## Notes

- Tasks marked with `*` are optional. The property tests (2.6 to 2.17) and the tooling task (1.3) need `vitest` and `fast-check` as devDependencies, which the user must approve first.
- Each property test runs at least 100 iterations and carries a comment `// Feature: callgraph-viewer, Property N: <title>`.
- Components must stay under about 150 lines; split a component if it grows past that.

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1.1"] },
    { "id": 1, "tasks": ["1.2", "1.3"] },
    { "id": 2, "tasks": ["2.1", "2.2", "2.3", "2.4", "2.5", "4.1", "4.2"] },
    { "id": 3, "tasks": ["2.6", "2.7", "2.8", "2.9", "2.10", "2.11", "2.12", "2.13", "2.14", "2.15", "2.16", "2.17", "5.1", "5.3", "5.4", "5.5", "5.6", "6.1", "6.2"] },
    { "id": 4, "tasks": ["3", "5.2"] },
    { "id": 5, "tasks": ["5.7"] },
    { "id": 6, "tasks": ["7"] },
    { "id": 7, "tasks": ["8"] }
  ]
}
```

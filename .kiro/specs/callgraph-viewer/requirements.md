# Requirements Document

## Introduction

The Callgraph Viewer is a single-page web app in `/frontend` (React, strict TypeScript, Vite) that visualizes the `project.json` file produced by the exhume exporter. It loads `/project.json` at startup and shows an interactive call graph (Cytoscape, built-in `cose` layout), a function detail side panel, a Hotspots tab, a Dead Code tab, a function search box, and a file filter. The UI uses a dark theme and includes a short legend.

The `project.json` file has these top-level keys:

- `meta`: `project`, `files`, `functions`, `excluded`.
- `functions[]`: `id`, `name`, `file`, `is_static`, `complexity`, `start_line`, `end_line`, `fan_in`, `fan_out`, `status` (`live`, `public_api`, or `dead`).
- `edges[]`: `source`, `target`, `kind`. Both ends are function ids.
- `cycles[]`: lists of function ids that form a mutual-recursion cycle.
- `hotspots[]`: `file`, `churn`, `max_complexity`, `score`.

Project constraints: the only extra dependency is `cytoscape`; project.json types live in `src/types.ts`; each component is in its own file and stays under about 150 lines; `npm run build` and `npx tsc --noEmit` pass without errors.

## Glossary

- **Viewer**: The single-page React app in `/frontend`.
- **Project_Data**: The parsed contents of `/project.json`.
- **Function**: One entry of `functions[]` in Project_Data.
- **Call_Graph**: The Cytoscape graph whose nodes are Functions and whose edges are `edges[]` entries.
- **Node**: A Call_Graph element that represents one Function.
- **Status**: A Function's `status` value: `live`, `public_api`, or `dead`.
- **Cycle_Member**: A Function whose id appears in at least one list in `cycles[]`.
- **Side_Panel**: The panel that shows details of the selected Function.
- **Selected_Function**: The Function whose Node was last clicked, searched, or navigated to.
- **Caller**: A Function that is the `source` of an edge whose `target` is the Selected_Function.
- **Callee**: A Function that is the `target` of an edge whose `source` is the Selected_Function.
- **Hotspots_Tab**: The tab that shows the file hotspot table.
- **Dead_Code_Tab**: The tab that lists Functions with Status `dead` or `public_api`.
- **Graph_Tab**: The tab that shows the Call_Graph and Side_Panel.
- **Search_Box**: The text input that finds a Function by name.
- **File_Filter**: The control that limits the Call_Graph to Functions from chosen files.
- **Legend**: The short key that explains Node colors, Node size, and the cycle outline.

## Requirements

### Requirement 1: Load project data

**User Story:** As a developer, I want the app to load `/project.json` on startup, so that I can explore my project without manual import steps.

#### Acceptance Criteria

1. WHEN the Viewer starts, THE Viewer SHALL request `/project.json` and parse it as Project_Data.
2. WHILE the request for `/project.json` is pending, THE Viewer SHALL display a loading indicator.
3. IF the request for `/project.json` fails or returns invalid JSON, THEN THE Viewer SHALL display an error message that states the failure reason.
4. THE Viewer SHALL display `meta.project`, `meta.files`, and `meta.functions` in a header.
5. THE Viewer SHALL define TypeScript types for Project_Data in `src/types.ts` and use them for all Project_Data access.

### Requirement 2: Call graph rendering

**User Story:** As a developer, I want an interactive call graph, so that I can see how functions call each other.

#### Acceptance Criteria

1. THE Viewer SHALL render one Node per Function and one directed edge per `edges[]` entry in the Call_Graph.
2. THE Viewer SHALL position Nodes using the Cytoscape `cose` layout.
3. THE Viewer SHALL scale each Node's size monotonically with the Function's `fan_in`, so that a higher `fan_in` never yields a smaller Node.
4. THE Viewer SHALL give every Node a size above a minimum so that Nodes with `fan_in` 0 remain visible and clickable.
5. THE Viewer SHALL color Nodes with Status `live` blue-grey, `public_api` green, and `dead` red.
6. WHERE a Function is a Cycle_Member, THE Viewer SHALL draw an orange outline on its Node.
7. THE Viewer SHALL allow the user to pan and zoom the Call_Graph.
8. IF an edge references a function id that is absent from `functions[]`, THEN THE Viewer SHALL skip that edge and continue rendering.

### Requirement 3: Function detail side panel

**User Story:** As a developer, I want to click a node and see its details, so that I can inspect a function and move through its callers and callees.

#### Acceptance Criteria

1. WHEN the user clicks a Node, THE Viewer SHALL set that Node's Function as the Selected_Function and open the Side_Panel.
2. THE Side_Panel SHALL display the Selected_Function's name, file, line range (`start_line` to `end_line`), complexity, and Status.
3. THE Side_Panel SHALL list every Caller of the Selected_Function by name.
4. THE Side_Panel SHALL list every Callee of the Selected_Function by name.
5. WHEN the Selected_Function has no Callers, THE Side_Panel SHALL display an empty-state message in the Callers list.
6. WHEN the Selected_Function has no Callees, THE Side_Panel SHALL display an empty-state message in the Callees list.
7. WHEN the user clicks a Caller or Callee entry, THE Viewer SHALL make that Function the Selected_Function and center the Call_Graph on its Node.
8. WHEN the user clicks the Call_Graph background, THE Viewer SHALL clear the Selected_Function and close the Side_Panel.
9. WHILE a Function is the Selected_Function, THE Viewer SHALL visually highlight its Node in the Call_Graph.
10. WHERE the Selected_Function is a Cycle_Member, THE Side_Panel SHALL indicate that it belongs to a cycle.

### Requirement 4: Hotspots tab

**User Story:** As a developer, I want a sortable table of files, so that I can find the riskiest files.

#### Acceptance Criteria

1. THE Viewer SHALL provide a Hotspots_Tab reachable from a tab bar.
2. THE Hotspots_Tab SHALL display one table row per `hotspots[]` entry with columns file, churn, max_complexity, and score.
3. WHEN the Hotspots_Tab is first displayed, THE Hotspots_Tab SHALL sort rows by score in descending order.
4. WHEN the user clicks a column header, THE Hotspots_Tab SHALL sort rows by that column in ascending order.
5. WHEN the user clicks the header of the column that is already the sort column, THE Hotspots_Tab SHALL reverse the sort direction.
6. THE Hotspots_Tab SHALL indicate the sort column and direction in the column header.
7. WHEN the user clicks a row, THE Viewer SHALL switch to the Graph_Tab and set the File_Filter to that row's file.
8. IF `hotspots[]` is empty, THEN THE Hotspots_Tab SHALL display an empty-state message.

### Requirement 5: Dead Code tab

**User Story:** As a developer, I want dead functions and public API functions listed separately, so that I can decide what to delete and what to keep.

#### Acceptance Criteria

1. THE Viewer SHALL provide a Dead_Code_Tab reachable from the tab bar.
2. THE Dead_Code_Tab SHALL display a "Dead" section that lists every Function with Status `dead`.
3. THE Dead_Code_Tab SHALL display a separate "Public API" section that lists every Function with Status `public_api`.
4. THE Dead_Code_Tab SHALL display the name, file, line range, and complexity of each listed Function.
5. THE Dead_Code_Tab SHALL display the count of Functions in each section in the section heading.
6. WHEN a section contains no Functions, THE Dead_Code_Tab SHALL display an empty-state message in that section.
7. WHEN the user clicks a listed Function, THE Viewer SHALL switch to the Graph_Tab and make that Function the Selected_Function.

### Requirement 6: Search

**User Story:** As a developer, I want to search by function name, so that I can jump to a function quickly.

#### Acceptance Criteria

1. THE Viewer SHALL provide a Search_Box that is visible in the Graph_Tab.
2. WHEN the user types in the Search_Box, THE Viewer SHALL list Functions whose `name` contains the typed text, ignoring letter case.
3. WHEN the user chooses a Function from the search results, THE Viewer SHALL make it the Selected_Function and center and zoom the Call_Graph on its Node.
4. WHEN the user presses Enter in the Search_Box and at least one result exists, THE Viewer SHALL select the first result.
5. IF no Function name matches the typed text, THEN THE Viewer SHALL display a "no matches" message below the Search_Box.
6. IF the chosen Function is hidden by the File_Filter, THEN THE Viewer SHALL set the File_Filter so that the Function's file is visible before focusing it.
7. WHEN the Search_Box is empty, THE Viewer SHALL hide the search result list.

### Requirement 7: File filter

**User Story:** As a developer, I want to filter the graph by file, so that I can look at one file at a time.

#### Acceptance Criteria

1. THE Viewer SHALL provide a File_Filter that lists every distinct `file` value found in `functions[]`.
2. THE File_Filter SHALL default to showing all files.
3. WHEN the user chooses a file in the File_Filter, THE Viewer SHALL show only Nodes whose Function belongs to that file, and only edges whose two ends are both shown.
4. WHEN the user resets the File_Filter to all files, THE Viewer SHALL show every Node and edge.
5. WHEN the File_Filter changes, THE Viewer SHALL re-run the `cose` layout on the visible Nodes.
6. WHEN the File_Filter changes and the Selected_Function's file is not shown, THE Viewer SHALL clear the Selected_Function and close the Side_Panel.

### Requirement 8: Theme and legend

**User Story:** As a developer, I want a dark theme with a legend, so that the colors and sizes are easy to read.

#### Acceptance Criteria

1. THE Viewer SHALL use a dark color scheme for all pages, tabs, panels, tables, and the Call_Graph canvas.
2. THE Legend SHALL show the three Status colors with their labels: live, public_api, and dead.
3. THE Legend SHALL show the orange outline with the label "in cycle".
4. THE Legend SHALL state that Node size reflects `fan_in`.
5. THE Viewer SHALL display the Legend in the Graph_Tab.

### Requirement 9: Build quality and structure

**User Story:** As a maintainer, I want the frontend to build cleanly and stay small and typed, so that it is easy to maintain.

#### Acceptance Criteria

1. THE Viewer SHALL use React, TypeScript in strict mode, and Vite, and SHALL reside in `/frontend`.
2. THE Viewer SHALL declare `cytoscape` as its only runtime dependency beyond React and its type packages.
3. THE Viewer SHALL define each React component in its own file, and no component file SHALL exceed about 150 lines.
4. WHEN `npm run build` runs in `/frontend`, THE Viewer SHALL build without errors.
5. WHEN `npx tsc --noEmit` runs in `/frontend`, THE Viewer SHALL report no type errors.

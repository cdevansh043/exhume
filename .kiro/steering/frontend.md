# Frontend rules
- React + TypeScript (strict) + Vite, in /frontend
- Only extra dependency allowed: cytoscape (use the built-in `cose` layout)
- Define TypeScript types for project.json in src/types.ts and use them everywhere
- Small components, one per file; no component over ~150 lines
- Acceptance: `npm run build` and `npx tsc --noEmit` pass with no errors
- Colors: live = blue-grey, public_api = green, dead = red; cycle members get an orange outline

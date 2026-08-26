# Phase 5: Next.js Frontend Visualization

## Goal Description
Build a beautiful, modern UI to visualize the DocuGraph AI retrieval and synthesis processes. The frontend will be a Next.js (App Router) application. It will query the backend, display the resulting graph via `react-force-graph`, stream the response into a chat window, and dynamically render glowing bounding boxes on the retrieved page images whenever the stream cites spatial coordinates `[ymin, xmin, ymax, xmax]`.

## Open Questions
> [!WARNING]
> - **Styling Framework**: I will initialize the project using standard TailwindCSS. Since you requested a premium, rich aesthetic (vibrant colors, glassmorphism, micro-animations), I will focus heavily on custom Tailwind utility classes to make it look stunning.
> - **PDF vs Image Display**: Since our backend converted the PDF to images during ingestion, the fastest and most robust way to draw bounding boxes is to display those exact `.png` images in the UI rather than re-rendering the PDF on the client with `pdf.js`. This guarantees pixel-perfect coordinate mapping. Is this acceptable?

## Proposed Changes

### 1. Initialization
#### [NEW] `frontend/`
- Run `npx -y create-next-app@latest ./` inside the `frontend/` directory (with TypeScript, TailwindCSS, App Router, ESLint).
- Install dependencies: `lucide-react` (icons), `react-force-graph-2d` (graph rendering), `framer-motion` (animations).

### 2. UI Layout & Design System
#### [MODIFY] `frontend/app/globals.css`
- Implement a premium dark mode color palette with glassmorphism utility classes and glowing shadow definitions.
#### [MODIFY] `frontend/app/page.tsx`
- Build a 3-pane layout:
  - **Left Pane**: Search bar and Chat/Synthesis streaming window.
  - **Center Pane**: Document viewer (displays the retrieved page image with an SVG overlay for glowing bounding boxes).
  - **Right Pane**: Interactive Neo4j knowledge graph viewer using `react-force-graph-2d`.

### 3. State & Streaming Logic
#### [NEW] `frontend/components/ChatPanel.tsx`
- Handles the initial `POST /api/retrieve` fetch.
- Establishes the SSE connection to `POST /api/synthesize` (using the Fetch API).
- Parses the stream, updates the chat text, and extracts any `[ymin, xmin, ymax, xmax]` patterns into a global state when hovered over.

### 4. Interactive Visualizations
#### [NEW] `frontend/components/DocumentViewer.tsx`
- Renders the active `data/doc_001_page_X.png`.
- Overlays an absolute-positioned `<svg>` container. When the user hovers over a citation in the chat, it calculates the relative `top, left, width, height` from the normalized coordinates and renders an animated, glowing red bounding box.
#### [NEW] `frontend/components/GraphViewer.tsx`
- Takes the `GraphResult` from the backend and renders nodes/edges using `react-force-graph-2d` with custom particle animations.

## Verification Plan
1. **Build & Run**: Execute `npm run dev` in the frontend directory.
2. **Visual QA**: Ensure the glassmorphism and animations look premium.
3. **End-to-End Test**: Submit a query. Verify the graph renders, the chat streams, and hovering over citations correctly highlights the document image.

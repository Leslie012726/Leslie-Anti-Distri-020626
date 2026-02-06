Comprehensive Technical Specification Document
Version: 2.0
Date: October 26, 2023
Status: Approved for Implementation
1. Executive Summary
The Regulatory Command Center (RCC) represents a paradigm shift in supply chain intelligence and regulatory compliance software. Moving beyond the sterile, spreadsheet-like interfaces typical of enterprise resource planning (ERP) tools, RCC introduces a "WOW-tier" user experience that leverages emotional design, gamification, and advanced data visualization to reduce cognitive load and increase analyst engagement.
The system serves two primary functions:
Distribution Consistency Verification: A rigorous "Comparison Lab" that ingests disparate datasets (Supplier vs. Customer), standardizes them, and visualizes discrepancies across the supply chain network.
Agentic Document Processing: A framework for transforming unstructured regulatory PDFs into structured intelligence using AI agents.
This specification details the frontend architecture, the unique "Painter Theme Engine," the client-side data processing logic, and the suite of six specialized visualizations designed to provide immediate insight into distribution networks.
2. System Architecture & Tech Stack
2.1 High-Level Architecture
RCC is built as a Single Page Application (SPA) designed for high performance and immediate feedback. It adopts a "Client-First" processing model, where data ingestion, standardization, and visualization logic are executed within the browser's main thread, ensuring zero latency during the exploratory data analysis phase.
Presentation Layer: React 19 (Functional Components + Hooks).
Build Tooling: Vite (for High-Performance Hot Module Replacement).
Styling Engine: Tailwind CSS combined with a custom Dynamic CSS Variable Injection system for theming.
Visualization Engine: Recharts (SVG-based declarative charting).
Iconography: Lucide React (vector-based, theme-responsive).
2.2 Directory Structure & Module Design
The application adheres to a modular component architecture to ensure maintainability and scalability.
App.tsx: The centralized controller. It manages the global state (Theme, Locale, Active Page, Token Counts) and acts as the router between the four main modules.
ComparisonLab Component: The core business logic module. It encapsulates the Data Source selection (Default vs. Custom), the Standardization Engine, the Filtering Engine, and the Visualization Dashboard.
types.ts: Strict TypeScript definitions ensuring type safety across the application, specifically for DistributionRecord, PainterTheme, and Locale.
defaultDataset.ts: Contains the immutable fallback data, ensuring the application is "batteries-included" and demonstrable immediately upon load.
constants.ts: Stores the configuration for the Painter Themes (color palettes, font stacks) and localization dictionaries.
3. The "WOW" User Experience (UX) Specification
RCC distinguishes itself through an Aesthetic-Driven Development (ADD) approach. The premise is that regulatory analysts perform better when the interface minimizes eye strain and provides positive visual reinforcement.
3.1 The Painter Theme Engine
Unlike standard "Light/Dark" toggles, RCC implements a comprehensive Theme Engine based on famous art styles. This engine controls not just colors, but typography, border radii, and transparency levels (glassmorphism).
3.1.1 Theme Architecture
State management tracks a currentThemeId and a themeMode (light/dark). Upon change, a useEffect hook dynamically writes CSS variables to the document root:
--color-bg: Main application background.
--color-surface: Card/Panel backgrounds (often with opacity).
--color-primary: Main action buttons and primary data series.
--color-secondary: Secondary actions and comparison data series.
--color-accent: Highlights, active states, and "Jackpot" elements.
--font-heading: Serif or Sans-Serif fonts matching the artist's era.
3.1.2 Supported Themes
Da Vinci:
Philosophy: Engineering precision, Renaissance.
Palette: Parchment (#e8dcc5), Sepia Ink (#2b1b17), Terracotta accents.
Typography: "Cinzel" (Roman serif).
Vibe: Serious, historical, structural.
Van Gogh:
Philosophy: Emotion, movement, contrast.
Palette: Starry Night Blue (#1a4c8a), Sunflower Yellow (#f9d71c).
Typography: "Playfair Display".
Vibe: Creative, urgent, high-energy.
Monet:
Philosophy: Impressionism, softness, nature.
Palette: Water Lily Green (#2e7d32), Pastel Blue (#e0f7fa), Gentle Pink (#ad1457).
Typography: "Playfair Display".
Vibe: Calm, analytical, soothing.
Picasso:
Philosophy: Cubism, geometry, boldness.
Palette: Earthy Orange (#ea580c), Stark Blue (#1d4ed8), Red (#b91c1c).
Vibe: Disruptive, high-contrast, modern.
Kandinsky:
Philosophy: Abstract, geometric, sharp.
Palette: Stark White/Black contrast, Primary Red/Blue accents.
Typography: "Inter" (Clean Sans).
Vibe: Clinical, precise, high-visibility.
3.2 The "Style Jackpot" Gamification
To encourage users to explore different visual environments, a Style Jackpot feature is implemented.
Function: When triggered, the theme cycles rapidly through the available array (setInterval at 100ms) for 800ms before settling on a random theme.
UX Goal: Creates a "delight" moment, breaking the monotony of regulatory work.
3.3 Localization (i18n)
The system supports hot-swapping between English (en) and Traditional Chinese (zh-TW).
Mechanism: A dictionary object TRANSLATIONS maps keys (e.g., nav.dashboard) to string values.
Scope: Navigation, Charts Titles, Status Indicators, and Tooltips.
State: Controlled via the global locale state in App.tsx.
3.4 Glassmorphism & Layout
Glass Panels: All data containers utilize backdrop-filter: blur(12px) with semi-transparent backgrounds (rgba). This creates a sense of depth and modernity, allowing the "Painter" background colors to bleed through subtly.
Responsive Sidebar: A collapsible sidebar navigation (Mobile: Hamburger menu; Desktop: Persistent) ensures screen real estate is maximized for visualizations.
4. Data Processing & Standardization Module
The core utility of RCC is its ability to ingest messy, unstructured data and force it into a strict schema for analysis.
4.1 The Canonical Data Schema (DistributionRecord)
All data, regardless of source, is mapped to the following interface:
Field	Type	Description
supplierId	String	Unique identifier of the shipping entity.
category	String	Product category (e.g., "Implantable Pacemaker").
licenseNo	String	Regulatory License Number (e.g., "衛部醫器...").
model	String	Product Model Number.
lotNo	String	Batch/Lot Number.
serialNo	String	Unique Device Identification (UDI) Serial Number.
customerId	String	Unique identifier of the receiving entity.
deliveryDate	String	ISO Date string or YYYYMMDD format.
timeZone	Derived	Inferred from CustomerID (for visualization purposes).
4.2 Standardization Engine (standardizeData)
This function acts as the ETL (Extract, Transform, Load) layer, running purely client-side.
Format Detection: It inspects the input string.
If it starts with [ or {, it assumes JSON.
Otherwise, it assumes CSV.
Mapping Heuristics:
JSON: Iterates through common key variations (e.g., SupplierID, supplier, supplier_id) to map to the canonical supplierId.
CSV: Parses the header row. Uses String.includes() matching (e.g., if header contains "lot", map to lotNo) to handle imperfect CSVs.
Sanitization: Provides default values for missing fields (e.g., 'UNKNOWN' for Supplier, 'PENDING' for License).
4.3 Advanced Filtering Engine
To handle large datasets, a rigorous multi-factor filtering system is implemented.
Logic: AND-based filtering. A record must match all active filter criteria to be displayed.
Filter Fields:
Supplier ID
Category
License No
Model
Lot No
Serial No
Customer ID
Time Zone (Derived)
UI Implementation:
Expandable Command Bar: The filter bar can collapse to save vertical space.
Real-time Feedback: As the user types, the filteredDataset is re-calculated via React's useMemo, instantly updating the "Records Found" counter, the Preview Table, and all 6 Charts.
Inference: The timeZone filter relies on a deterministic hashing function of the customerId (inferTimeZone), simulating a backend lookup for geographical data.
5. Visualization Suite (The "Comparison Lab")
The RCC Dashboard features six specialized visualizations. These are not generic charts; they are specifically chosen to answer supply chain questions.
5.1 Visualization 1: Sankey Network Flow
Type: Sankey Diagram.
Purpose: Traceability. It visualizes the flow of goods through the hierarchy: Supplier -> License -> Model -> Customer.
Technical Implementation:
Data is transformed into nodes (entities) and links (connections).
Node Indexing: A helper function ensures unique indices for every entity string.
Limit: Configured to cap at the first 100 filtered records to prevent SVG rendering performance bottlenecks (the "Spaghetti Graph" problem).
Insight: Instantly reveals if a specific License is being shipped to unauthorized Customers, or if a specific Supplier is over-reliant on a single Model.
5.2 Visualization 2: Temporal Pulse
Type: Area Chart (Monotone curve).
Purpose: Velocity Analysis. Shows the volume of shipments over time.
Technical Implementation:
Aggregates filteredDataset by deliveryDate.
Sorts chronologically.
Uses a gradient fill (url(#colorSupplier)) referencing the active Theme's primary color.
Insight: Identifies spikes (promotions, seasonality) or drops (supply chain interruptions/stockouts).
5.3 Visualization 3: Pareto Power Wall
Type: Composed Chart (Bar + Line).
Purpose: "Vital Few" Analysis (80/20 Rule). Identifies which Models account for the majority of volume.
Technical Implementation:
Calculates frequency of each model.
Sorts descending.
Calculates a running cumulative percentage.
Bar: Represents absolute volume (Left Y-Axis).
Line: Represents cumulative percentage (Right Y-Axis, 0-100%).
Insight: Helps analysts focus regulatory audits on the high-volume items that carry the most risk.
5.4 Visualization 4: Portfolio Landscape
Type: Treemap.
Purpose: Hierarchical Overview. Displays Category -> Model.
Technical Implementation:
Nests data: Root -> Category Node -> Model Node.
Size: Based on shipment count.
Color: Dynamic opacity based on index to distinguish adjacent blocks.
Insight: visualizes the product mix. Allows quick identification of dominant categories vs. niche products.
5.5 Visualization 5: Customer-Model Mosaic
Type: Scatter Chart (Bubble/Heatmap).
Purpose: Relationship Mapping.
Axes: X = Model, Y = Customer.
Z-Axis (Size): Volume.
Technical Implementation:
Maps unique Model::Customer pairs.
Uses ZAxis to scale bubble size between 50px and 400px.
Insight: "Who is buying what?" Quickly spots anomalies, such as a Customer buying a Model they are not licensed for (represented as a dot in an unexpected coordinate).
5.6 Visualization 6: Regional Distribution Proxy
Type: Bar Chart.
Purpose: Geographical Compliance.
Technical Implementation:
Since raw data lacks Lat/Long, it uses the inferTimeZone helper.
Aggregates volume by Time Zone (e.g., UTC+8, UTC-5).
Insight: A proxy for global reach. Ensures products meant for the EU (UTC+1) aren't leaking into US markets (UTC-5).
6. Detailed Functional Specifications
6.1 Data Source Selection
The user is presented with a Tabbed Interface in the "Comparison Lab":
Tab A: Data Source:
Option 1: Default Dataset: Loads defaultDataset.ts (Clean, pre-validated mock data for demo).
Option 2: Paste/Import: A large textarea accepting raw text.
Action: "Process & Standardize" button triggers the standardizeData function.
Validation: Alerts the user if 0 records are found.
Preview Table: Displays the first N rows (user-selectable via slider/input, default 20). Shows the standardized output, including the derived Time Zone.
Tab B: Visualizations:
Displays the 6-chart dashboard populated by the filtered subset of the active data.
6.2 Application Navigation
Dashboard: High-level summary (Total Tokens, API Status, General Trends).
Consistency Lab: The main workspace described above.
Document Factory: (Placeholder Phase) Interface for PDF preview and Markdown generation.
Batch Processor: (Placeholder Phase) Interface for bulk file operations.
6.3 Status Strip & Global State
Located in the Header, providing persistent system health metrics:
API Heartbeat: Pulsing Green Dot (Simulated connection to LLM providers).
Token Counter: Tracks usage session-wide (Mocked for UI demo).
Agent Status: "Idle" vs "Reasoning" (Mocked).
7. Non-Functional Requirements
7.1 Performance
Rendering: The application must maintain 60 FPS during scrolling.
Reactivity: Filter operations must complete in < 100ms for datasets under 10,000 records. useMemo is strictly applied to expensive data transformations (Sankey node generation) to prevent re-calc on simple UI renders.
Bundle Size: Vite tree-shaking is utilized. Recharts and Lucide are imported as modules to minimize payload.
7.2 Accessibility (a11y)
Contrast: The "Light" themes (Da Vinci, Monet) maintain WCAG AA contrast ratios for text.
Motion: Transitions are set to 0.5s ease. While "WOW" is the goal, motion is kept to CSS color transitions and fade-ins to avoid triggering vestibular disorders.
Semantic HTML: Usage of <header>, <aside>, <main>, and <nav> tags.
7.3 Extensibility
Theme Interface: Adding a new theme requires only adding a new entry to the PAINTER_THEMES array in constants.ts. No logic changes are required.
Chart Modularity: Each chart is self-contained. Adding a 7th chart involves creating a new transformer function and adding the Recharts component.
8. Interface Specifications (Visual Dictionary)
8.1 Color System (Variable Mapping)
The system does not use hardcoded hex values in components. It strictly uses CSS variables.
Variable	Usage	Da Vinci Example	Van Gogh Example
--color-bg	Page Background	#e8dcc5 (Parchment)	#0f172a (Midnight)
--color-surface	Card Background	rgba(255,252,245,0.7)	rgba(30,41,59,0.7)
--color-accent	Key Highlights	#cd853f (Terracotta)	#facc15 (Sun Yellow)
--color-primary	Main Charts	#8b4513 (Brown)	#f9d71c (Yellow)
8.2 Typography
Heading Font: Dynamic based on theme.
Old World: "Cinzel" (Serif).
Modern/Abstract: "Inter" (Sans).
Artistic: "Playfair Display" (Display Serif).
Data Font: Monospace is used for SupplierID, LotNo, and SerialNo to ensuring character alignment for easy reading.
9. Future Roadmap & Agentic Integration
While the current specification covers the Frontend/UI layer, the architecture is designed to plug into a backend Agent Swarm.
9.1 Next Steps (Phase 2)
LLM Integration: Connect the "Process Custom Data" button to a Gemini 2.5 Flash endpoint to perform semantic standardization (e.g., recognizing "Bos. Sci." is "Boston Scientific" without regex).
PDF OCR: Implement pdf.js in the DocumentFactory to render real PDFs, then send page screenshots to GPT-4o or Gemini Pro Vision for extraction.
Agent Swarm: Implement the Risk Agent mentioned in the UI. This would be a background worker analyzing the filteredDataset for logic gaps (e.g., "Serial Number sequence gap detected in Lot 992").
10. Conclusion
The RCC specification delivers a sophisticated, visually distinct, and highly functional tool for regulatory analysis. By combining the rigor of data science (Sankey diagrams, Pareto analysis, rigorous filtering) with the engagement of high-end UI design (Painter Themes, Gamification), it solves the dual problem of data complexity and user fatigue. The modular React architecture ensures the system is robust, maintainable, and ready for future AI integrations.

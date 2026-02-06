Regulatory Command Center (RCC)
Comprehensive Technical Specification & Architecture Design Document
Version: 1.0
Date: October 26, 2023
Status: Final Draft
1. Executive Summary
The Regulatory Command Center (RCC) is a next-generation web application designed to bridge the gap between rigorous medical supply chain compliance and advanced user experience (UX) design. Traditionally, regulatory interfaces are sterile, tabular, and difficult to navigate. The RCC disrupts this paradigm by integrating Agentic AI (powered by Google Gemini), Dynamic "Painter" Aesthetics, and Advanced Data Visualization into a cohesive Single Page Application (SPA).
The primary functional goal of the system is to ensure Distribution Data Consistency. It ingests datasets from Suppliers and Customers, standardizes unstructured inputs using Large Language Models (LLMs), and identifies discrepancies in serial numbers, lot numbers, and delivery timelines.
The primary non-functional goal is User Engagement (The "WOW" Factor). Through a proprietary "Painter Theme Engine," the application allows users to experience data analysis through the color palettes of history's greatest artists—from Da Vinci to Van Gogh—complete with glassmorphism effects, fluid animations, and a gamified "Jackpot" theme selector.
This document details the technical architecture, data flow, AI integration strategies, and UI/UX specifications that constitute the RCC.
2. System Architecture
2.1 High-Level Architecture
The RCC is built as a client-side Single Page Application (SPA). It relies on a modern React ecosystem for the view layer and leverages the Google GenAI SDK for intelligence.
Presentation Layer: React 19 (handling DOM reconciliation and component lifecycle).
Styling Layer: Tailwind CSS (utility classes) + Dynamic Inline Styles (for theme injection) + Lucide React (vector iconography).
Visualization Layer: Recharts (SVG-based charting) + Custom SVG Components (Sankey Network Flow).
Intelligence Layer: Google Gemini API (via @google/genai SDK) acting as the reasoning engine for data standardization and document summarization.
Data Layer: In-memory state management (React useState, useReducer) backed by TypeScript interfaces for strict typing.
2.2 Technology Stack
Component	Technology	Rationale
Framework	React 19	Leveraging the latest concurrent features for smooth UI transitions and state updates.
Language	TypeScript	Ensures type safety across complex data structures (DistributionRecord, PainterTheme).
Styling	Tailwind CSS	Rapid UI development; configured to support CSS variables for dynamic theming.
AI Model	Gemini 2.5/3.0	gemini-3-flash for high-speed standardization; gemini-3-pro for complex reasoning.
Charting	Recharts	Composable, React-native charting library supporting complex data visualizations.
Icons	Lucide React	Lightweight, consistent SVG icons that adapt to theme colors.
Build Tool	ESM/Vite	Fast HMR (Hot Module Replacement) and efficient bundling.
2.3 Directory Structure
The application follows a modular "flat-src" structure optimized for maintainability:
index.html: Entry point with CDN links (Tailwind) and Import Maps.
index.tsx: React DOM hydration root.
App.tsx: Main controller, layout manager, and view router.
types.ts: Centralized TypeScript definitions (Interfaces for Data, Themes, Agents).
constants.ts: Static configuration (Theme definitions, Translation strings, Model lists).
defaultData.ts: Hardcoded fallback datasets (TS-based to avoid JSON loader issues).
services/:
geminiService.ts: Abstraction layer for API calls, prompt engineering, and error handling.
3. The "Painter" Theme Engine & UI/UX Design
The defining feature of RCC is its aesthetic versatility. The system decouples Structure (Layout) from Skin (Theme), allowing runtime injection of artistic styles.
3.1 Theme Data Structure
Themes are not defined by simple CSS classes but by a structured PainterTheme object. This allows the application to programmatically interpolate colors into charts, backgrounds, and fonts.
code
TypeScript
interface PainterTheme {
  id: string;      // Unique identifier (e.g., 'vangogh')
  name: string;    // Display name
  colors: {
    bg: string;          // Main background (solid or gradient)
    text: string;        // Primary font color
    accent: string;      // Key interaction elements (buttons, active tabs)
    secondary: string;   // Secondary charts elements
    panelBg: string;     // Semi-transparent RGBA for glass effect
    borderColor: string; // Subtle borders for containment
    coral: string;       // Alert/High-priority highlight color
  };
}
3.2 Dynamic Injection Mechanism
The application avoids traditional CSS pre-processors (Sass/Less) in favor of React's JavaScript-in-CSS capabilities.
State Management: App.tsx holds the currentTheme state.
Context Propagation: The theme object is passed down to sub-components (Charts, Status Strip).
Glassmorphism: The .glass-panel CSS class utilizes backdrop-filter: blur(12px) combined with the dynamic theme.colors.panelBg to create a frosted glass effect that adapts to the underlying artistic background.
3.3 The "Jackpot" Selector
To gamify compliance work, the standard dropdown selector is augmented with a Jackpot button.
Logic: Uses a setInterval loop to cycle through the PAINTER_THEMES array rapidly (100ms intervals).
Feedback: Provides immediate visual feedback as the entire application skin morphs in real-time.
Termination: Decelerates and stops on a random theme after 10 cycles.
3.4 Localization (I18n)
The system supports instant language toggling between English and Traditional Chinese (Zh-TW).
Implementation: A TRANSLATIONS constant dictionary keyed by Language type.
Scope: Covers UI labels, status messages ("Reasoning", "Idle"), and navigation items. Chart tooltips and axes also dynamically update based on the selected locale.
4. Module A: Distribution Data Lab
This module is the analytical heart of the application, designed to compare "Supplier Shipments" against "Customer Receipts."
4.1 Dual-Mode Data Ingestion
The system supports two distinct modes of operation regarding data sources:
Default Mode (Simulation):
Loads data from defaultData.ts.
Architecture Decision: The system moved away from loading defaultdataset.json via HTTP fetch to a compiled TypeScript export (export const defaultDataset = [...]). This resolves Cross-Origin Resource Sharing (CORS) and MIME type issues often encountered in strict browser environments or serverless deployments.
Simulation Logic: To demonstrate the Gap Analysis features, the system automatically generates a "Dataset B" (Customer) by introducing controlled noise (random quantity changes, date shifts) into "Dataset A" (Supplier).
Custom Mode (Agentic Transformation):
Allows users to paste raw text, CSV, or unstructured JSON.
Standardization Pipeline:
Input: Raw string (potentially messy, e.g., email copy-paste).
Processor: standardizeDataset function in geminiService.ts.
Model: gemini-3-flash-preview (chosen for low latency).
Prompt Strategy: Zero-shot extraction with strict schema enforcement. The prompt explicitly commands the LLM to output only valid JSON matching the DistributionRecord interface, inferring missing fields where possible.
Output: Standardized JSON array loaded into the React state.
4.2 Data Schema
The canonical data model for consistency verification is:
SupplierID: Origin entity.
DeliverDate: ISO 8601 Date string.
CustomerID: Receiving entity.
LicenseNo: Regulatory approval ID (Critical for compliance).
Category: Product classification.
LotNO / SerialNo: Unique device identifiers (UDI).
Model: Product SKU.
Quantity: Integer count.
4.3 Preview Engine
A glass-morphic table provides immediate feedback on loaded data.
Lazy Rendering: To ensure performance, the preview defaults to 20 rows.
User Control: A range slider allows the user to adjust the preview density (5 to 50 rows).
Styling: Sticky headers with backdrop blur ensure context is maintained while scrolling.
5. Visualization Suite (The 6 "WOW" Charts)
Standard bar charts are insufficient for high-stakes regulatory analysis. The RCC implements 6 specialized visualizations using Recharts and custom SVG logic. All charts inherit the active PainterTheme colors dynamically.
5.1 Sankey Network Flow (Custom SVG)
Purpose: Visualizes the supply chain lineage: Supplier → License → Model → Customer.
Technical Implementation:
Since Recharts lacks a native Sankey, a custom React component calculates SVG paths.
Bezier Logic: M x1 y1 C cp1x cp1y, cp2x cp2y, x2 y2. Control points (cp) are calculated based on column width to create smooth sigmoid curves connecting the nodes.
Gradients: SVG <linearGradient> definitions are injected dynamically using the theme's accent and secondary colors.
5.2 Temporal Pulse Chart (Enhanced LineChart)
Purpose: Trend analysis of shipment volumes over time.
Technical Implementation:
Uses Recharts LineChart.
The "Pulse": The activeDot prop is customized to render a larger circle with a CSS animation (animate-ping) whenever the user hovers over a data point. This draws attention to specific dates.
Color Mapping: The line stroke uses theme.accent, while the active pulse uses theme.coral.
5.3 Mosaic Heatmap (ScatterChart Hack)
Purpose: Identify density of specific Models sold to specific Customers.
Technical Implementation:
Data is aggregated into a matrix: { x: Model, y: Customer, z: Volume }.
Uses Recharts ScatterChart.
Shape: The scatter shape is forced to "square".
Opacity Mapping: The opacity of each cell is calculated as z / max_z, creating a heatmap effect where darker/more solid squares indicate higher volume.
5.4 Treemap Landscape
Purpose: Hierarchical view of product Categories and their constituent Models.
Technical Implementation:
Data is nested: root -> Category -> Model.
Uses Recharts Treemap.
Custom Content: Tooltips are styled to match the glassmorphic container.
5.5 Geospatial / Timezone Distribution
Purpose: Analyze global distribution spread without a heavy map library.
Technical Implementation:
Simulation: The system derives a "GMT Offset" by parsing the numeric portion of the CustomerID (e.g., C05278 -> hash -> offset).
Visualization: A ScatterChart where X-axis is Timezone (-12 to +12) and Y-axis is Quantity.
Insight: Clusters show primary markets; outliers indicate potentially unauthorized cross-border shipments.
5.6 Pareto Power Wall (ComposedChart)
Purpose: Apply the 80/20 rule to identify the "Vital Few" models driving the majority of volume.
Technical Implementation:
Data Processing: Sorts models by volume descending. Calculates running cumulative percentage.
Visualization: A ComposedChart combining a Bar (Volume) and a Line (Cumulative %).
Dual Y-Axis: Left axis for absolute volume, Right axis for percentage (0-100%).
6. Module B: Document Factory
This module addresses the challenge of unstructured regulatory text (PDFs, Emails, Recall Notices).
6.1 Workflow
Input: Drag-and-drop zone (UI simulation) or text paste.
Agent Selection: User selects specialized agents (e.g., "Risk Assessor", "Keyword Extractor") defined in DEFAULT_AGENTS.
Processing: Triggers generateSummary in geminiService.ts.
6.2 Agent Logic
Risk Assessor: Instructed to look for words like "Class I/II/III", "Recall", "Adverse Event".
Summarizer: Focuses on extracting key entities: Date, Issuer, Subject, Action Required.
6.3 Output
Markdown Rendering: The raw text output from Gemini is rendered as HTML, preserving formatting (bolding, lists).
Theme Adaptation: The output text color and font family (Georgia, serif) adapt to ensure readability in both Light and Dark modes.
7. AI Integration & Data Engineering
The system utilizes the Google GenAI SDK (@google/genai) to interface with Gemini models.
7.1 Client Management
Singleton Pattern: The createClient function ensures a single instance of GoogleGenAI is initialized with the API Key.
Key Security: The system checks process.env.API_KEY first. If absent, it exposes a UI input field in the header. This allows for both secure deployment and easy local testing.
7.2 Service Functions
generateSummary(prompt, modelId): Generic text-to-text generation.
analyzeDiscrepancies(dataA, dataB):
Strategy: Instead of sending the entire dataset (which might exceed token windows), the system sends snippets (first 10 rows) of both datasets to the LLM.
Prompt: "Analyze these two dataset snippets... Identify potential gaps... Return summary in Markdown."
Color Coding: The prompt explicitly instructs the AI to use "coral color" for alerts, ensuring the AI's output matches the UI's aesthetic theme.
standardizeDataset(rawData): The ETL (Extract, Transform, Load) workhorse. It uses a "One-Shot" prompting technique where the desired JSON schema is provided in the prompt context.
7.3 Token Management
Real-time Tracking: The StatusStrip component maintains a running count of tokens used in the session (simulated incrementation on API calls).
Status Indicators: A visual "heartbeat" (pulsing green dot) indicates active API connection. Text status updates ("Reasoning", "Generating") provide UX feedback during asynchronous fetches.
8. Application State & Future Roadmap
8.1 State Management Strategy
Current implementation uses React useState for simplicity.
dataA/dataB: Arrays of DistributionRecord.
theme: Current PainterTheme object.
lang: Current language string.
dataSource: Toggle between 'default' and 'custom'.
8.2 Future Roadmap (Scalability)
Server-Side Processing: Move analyzeDiscrepancies to a backend (Node.js/Python) to handle full datasets via RAG (Retrieval Augmented Generation) rather than snippets.
Real PDF Parsing: Integrate pdf.js to extract text from binary PDF uploads before sending to Gemini.
Agent Customization: Allow users to edit the systemInstruction of agents directly in the UI and save them to local storage.
Auth Integration: Replace API Key input with OAuth2 (Google Sign-In) for enterprise security.
9. Conclusion
The Regulatory Command Center demonstrates that compliance software does not need to be uninspiring. By weaving together Rigorous Type Safety (TypeScript), Flexible AI (Gemini), and Emotive Design (Painter Themes), the RCC creates a workspace that reduces fatigue and increases analytical precision.

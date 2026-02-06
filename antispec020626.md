Comprehensive Technical Specification: Regulatory Command Center (RCC) & Agentic PDF System
1. Executive Summary and System Architecture
1.1 Project Vision
The Regulatory Command Center (RCC) represents the next generation of supply chain intelligence and regulatory compliance systems. By integrating advanced Agentic AI, dynamic WOW UI experiences, and rigorous data consistency algorithms, RCC serves as a dual-purpose platform: verifying the integrity of medical device distribution networks and transforming unstructured regulatory documentation into actionable intelligence. The system is designed to be deployed on Hugging Face Spaces using Streamlit, leveraging a highly modular architecture driven by 
agents.yaml
 and 
SKILL.md
.

1.2 Architectural Overview
The system adopts a Micro-Modular Agentic Architecture, where the user interface serves as an orchestration layer for underlying AI agents and data processing pipelines.

Presentation Layer: A "WOW" standard Streamlit interface featuring dynamic theming (20+ Painter Styles), localization (En/Zh-TW), and highly interactive dashboards.
Orchestration Layer: A Python-based controller (
app.py
) that manages session state, API key security, and directs user inputs to specific processing modules.
Intelligence Layer: A swarm of AI agents defined continuously in 
agents.yaml
, utilizing large language models (OpenAI, Gemini, Anthropic, Grok) to perform specialized tasks like schema validation, OCR, inconsistency detection, and summarization.
Data Layer: In-memory standardized dataframes for distribution data and structured markdown storage for document workflows.
1.3 Core Principles
Visual Excellence (WOW Factor): visual interactions must be premium, using "Jackpot" style or curated palettes (Da Vinci, Van Gogh, etc.) to engage users.
Data Integrity: The system prioritizes the comparison of "Supplier" vs. "Customer" datasets to identify gaps in the supply chain.
Agentic Flexibility: Users are not passive consumers; they can modify agents, prompts, and distinct models for every step of the workflow.
2. The "WOW" User Experience (UX) Specification
2.1 Aesthetic Engine and Theme System
The UI must break away from standard sterile corporate dashboards. It implements a Painter Style Theme Engine that allows users to instantly switch the emotional tone of the workspace.

Theme Selection: A "Jackpot" style randomizer button or a dropdown menu allows users to select from 20 distinct painter-inspired styles:
Da Vinci: Sepia tones, parchment textures, engineering precision.
Van Gogh: Vibrant yellows and blues, high contrast, swirling accents.
Monet: Pastel blues and greens, soft glassmorphism effects.
Kandinsky: Geometric contrasts, bold primary colors against white/slate.
Picasso: Cubist color blockings, earthy terracottas mixed with bold reds.
(And 15 others including Frida Kahlo, Hokusai, Basquiat, etc.)
Dual Mode Rendering: Every theme supports Light and Dark modes. The system monitors the browser's prefers-color-scheme but allows manual override.
CSS Injection strategy: The system dynamically generates a <style> block based on the selected theme's token set (Background, Glass Effect, Border, Text, Muted, Accent, Coral Highlight).
2.2 Global Dashboard Structure
The application wrapper provides a persistent Status Strip and Navigation Sidebar:

Status Indicators:
API Connection Heartbeat: A pulsing dot (Green/Red) indicating backend connectivity for Gemini/OpenAI/Anthropic/Grok.
Agent State: "Idle", "Reasoning", "Generating", "Verifying".
Data Freshness: Timestamp of the last dataset upload or consistency check.
Token Usage: Real-time counter of tokens consumed in the current session.
Localization: A global toggle for English / Traditional Chinese (Zh-TW). All UI labels, tooltips, and standard agent prompts must dynamically switch based on this state.
Configuration Hub:
Model Selector: Users can select default models for the session: gpt-4o-mini, gpt-4.1-mini, gemini-2.5-flash, gemini-2.5-flash-lite, gemini-3-pro-preview, anthropic models, grok-4-fast-reasoning, grok-3-mini.
Parameters: Sliders for max_tokens (Default: 12000) and temperature.
API Key Management: A secure input field allows users to provide keys if they are not detected in the environment. If os.environ contains keys, the input field is hidden to prevent leakage.
3. Module A: Distribution Data Consistency Lab
3.1 Dual-Dataset Ingestion Workflow
To verify supply chain integrity, the system requires the ingestion of two distinct datasets.

Dataset A (Supplier Side): Represents what was shipped.
Dataset B (Customer Side): Represents what was received.
Input Methods:
Paste: Large text area scanning for CSV, JSON, or JSONL formats.
Upload: Drag-and-drop support for 
.csv
, 
.xlsx
, .json.
Pre-processing Agents:
Upon upload, the schema_validator agent runs immediately to map columns to the Canonical Schema (SupplierID, Category, LicenseNo, Model, LotNO, SerialNo, CustomerID, TimeZone).
Users verify the mapping for both datasets before proceeding.
3.2 Advanced Filtering Engine
Before visualization or comparison, users can slice the data. This is not a simple static filter but a dynamic query builder.

Filter Dimensions: SupplierID, Category, LicenseNo, Model, Lot no, Serial no, CustomerID, Time Zone.
Operation: The filters apply to both datasets simultaneously to ensure the comparison universe is aligned.
3.3 Distribution Visualization Suite (6 Graphs)
The system must generate 6 "WOW" visualization graphs for the individual analysis of the datasets (mostly focusing on the Supplier dataset as the baseline).

Sankey Network Flow: A massive, interactive flow diagram tracing SupplierID → LicenseNo → Model → CustomerID. Hovering over a node highlights the entire path in the theme's accent color.
Temporal Pulse Chart: A timeline bar/line combination showing shipment volumes over time, overlaid with "Anomaly Beacons" (red pulsating markers) detected by the quantity_outlier_scan agent.
Customer-Model Mosaic Heatmap: A matrix visualization where X-axis is Model, Y-axis is Customer, and cell color intensity represents volume. Clicking a cell drills down to specific LotNOs.
Treemap Landscape: A hierarchical view of Category > Model, useful for spotting product portfolio distribution at a glance.
Geospatial / Timezone Map: If location/timezone data is present, a map/globe view showing distribution reach.
Pareto Power Wall: A dual-axis chart showing the cumulative percentage of sales by Customer or Model, highlighting the "Vital Few" (80/20 rule).
Comprehensive Summary: Alongside these graphs, an agent generates a Markdown Summary of the distribution landscape, using coral-colored keywords to highlight entities like "Top Supplier: MedTech Corp".

3.4 Inconsistency Analysis & Reconciliation (5 Graphs)
This is the core "Audit" function. The system compares Dataset A and Dataset B based on the user's filters.

Logic: It joins the datasets (fuzzy or exact match options) on unique identifiers (UDID + SerialNo or LotNO).

Inconsistency Dashboard (5 Graphs):

The "Gap" Bar Chart: Side-by-side comparison of Total Units Shipped vs. Total Units Received per Month.
Missing Serial Venn Diagram: A visual representation of {Items in A not in B} and {Items in B not in A}.
Discrepancy Scatter Plot: X-axis = Time Difference, Y-axis = Quantity Difference. Points far from zero indicate major issues.
License Mismatch Matrix: A heatmap showing where the LicenseNo recorded by the Supplier differs from the Customer's record for the same item.
Waterfall Reconciliation: A chart showing Starting Count (A) -> Minus Missing -> Plus Unexpected -> Ending Count (B).
AI Summary: An agent analyzes the diff and produces a "Discrepancy Report" in markdown, identifying systematic errors (e.g., "Customer X consistently logs receipt 2 days late").

4. Module B: Intelligent Document Factory (Text/PDF)
4.1 Ingestion and PDF View
Users need to process unstructured regulatory documents alongside structured data.

Inputs: Paste text/markdown OR upload files (PDF, Text, Markdown).
PDF Previewer: A built-in PDF.js based viewer allows the user to see the uploaded document.
Trimming & OCR:
Page Selection: Users can select specific pages to process (e.g., "1, 3-5").
Engine Selection: Users choose between "Python Native" (pypdf/tesseract - faster, free) or "LLM Cloud OCR" (Gemini/GPT-4o Vision - higher accuracy, cost).
Processing: The system creates a temporary image/text extraction of the selected pages.
4.2 Doc Transformation Workflow
Reorganization Agent: Takes the raw OCR output and transforms it into Structured Markdown.
Keyword Highlighting: The agent identifies key regulatory terms (e.g., "Recall", "Class III", "Variance") and wraps them in <span style="color:coral"> tags.
Editor View: The result is displayed in a split-screen editor (Raw Markdown vs. Rendered Preview). The user can manually edit the markdown if the OCR missed something.
4.3 Agentic Chain Execution
This is a critical "Power User" feature permitting multi-step reasoning.

Step 1: User reviews the generated Markdown doc.
Step 2: User can keep the current prompt or select a pre-defined agent from a dropdown list (populated from 
agents.yaml
, e.g., "Risk Assessor", "Competitor Analyst").
Step 3: User configures the execution parameters:
Modify Prompt: The system prompt from 
SKILL.md
 is loaded but editable.
Select Model: User picks the specific model for this step (e.g., use grok-4-fast-reasoning for complex logic, gemini-2.5-flash for fast summaries).
Step 4: Execution. The output of this agent becomes the input for the next potential step if the user chooses to chain them.
Step 5: The final output is rendered in the WOW UI (Markdown view).
5. Module C: Batch PDF Auto-Processor (Task 2)
5.1 Directory Scanning
A dedicated mode for processing bulk archives.

The system scans the "working folder" (recursively or flat) for all *.pdf files.
Status Dashboard: Displays a list of found files with status indicators (Pending, Processing, Done, Error).
5.2 The "Trim & Summarize" Pipeline
Automated pipeline execution without user intervention per file.

Trim: Extract the First Page of every PDF (often the cover sheet or executive summary).
Summarize: Send the text/image of the first page to an AI Agent (e.g., gemini-2.5-flash-lite for speed) to generate a standardized summary (Title, Date, Key Entities, Abstract).
Save: The summary is saved as [original_filename]_summary.md.
5.3 ToC Generation & Meta-Analysis
ToC Compilation: The system concatenates all individual summary markdown files into a single Master Table of Contents (ToC) Document.
Meta-Agent Execution:
The user is presented with this Master ToC.
User can run a "Global Insight Agent" on this document to answer questions like "How many documents relate to cardiac devices?" or "List all suppliers mentioned in Q1".
As with Module B, the user can modify prompts, select models, and choose agents from 
agents.yaml
.
6. System Configuration & DevOps
6.1 Agent & Skill Management
To ensure the system remains extensible, users can manage the "brains" of the operation.

Agents.yaml Editor: A dedicated settings page to view the raw YAML defining the agents.
Upload: Users can upload a new 
agents.yaml
.
Standardization: If the uploaded YAML doesn't match the strict schema (id, name, prompt_template, etc.), a "Config Fixer" agent runs to standardize it before saving.
Download: Users can download their modified 
agents.yaml
.
SKILL.md Editor: Users can edit the system instructions (
SKILL.md
) acting as the "Constitution" for the agents (defining tone, rules, and coral-coloring behavior).
6.2 Deployment Strategy
Platform: Hugging Face Spaces (Docker/Streamlit).
Environment Variables:
OPENAI_API_KEY, GEMINI_API_KEY, ANTHROPIC_API_KEY, XAI_API_KEY.
If present, they are used automatically. If absent, the UI prompts via st.text_input(type="password").
7. Implementation Plan (Phased)
Phase 1: Core Foundation & WOW UI
Setup Streamlit layout with st.set_page_config.
Implement 
painter_themes
 dictionary and CSS injection logic.
Build the Status Strip and Model Selector sidebar.
Implement API Key state management (Session vs Env).
Phase 2: Distribution Data Lab
Implement DualDatasetManager class to handle A/B datasets using Pandas.
Build the advanced filtering logic (df.query generator).
Integrate Plotly/Altair for the 6 Distribution Graphs + 5 Comparison Graphs.
Develop the "Inconsistency Check" logic (merges and set differences).
Phase 3: Document Factory & PDF Tools
Integrate pypdf for page extraction.
Implement the PDF Viewer component.
Build the "Prompt + Model + Agent" execution harness.
Implement the OCR pipeline (switchable engines).
Phase 4: Batch Processor & Final Polish
Implement the os.walk scanner for PDF batching.
Build the "First Page Trimmer" loop.
Generate the ToC markdown.
Finalize 
agents.yaml
 upload/standardization workflow.
Perform rigorous UI testing across "Dark Mode + Van Gogh" type combinations.
8. Data Structures & Entities
8.1 The "Agent" Entity
Defined in 
agents.yaml
, this is the atomic unit of work.

id
: Unique slug.
name: Display name.
provider
: Default model provider (can be overridden).
model
: Default model ID.
input_schema: Expected data format.
prompt_template: The Jinja2 templated instruction.
8.2 The "Distribution Record" Entity
The canonical row structure for consistency.

SupplierID (String)
Category (Categorical)
LicenseNo (String)
Model (String)
LotNO (String)
SerialNo (String, Primary Key component)
CustomerID (String)
DeliverDate (DateTime)
9. Conclusion
This specification outlines a robust, aesthetically superior, and highly functional AI Command Center. By strictly separating the "Supplier" and "Customer" views, it solves the core business problem of distribution verification. By integrating a flexible "Agentic" workflow for PDF documents, it solves the unstructured data challenge. The "WOW" UI ensures high user adoption and engagement, transforming mundane compliance tasks into a visually rewarding experience.


from __future__ import annotations

import base64
import io
import json
import os
import re
import textwrap
import time
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# Optional libs
try:
    import yaml  # pyyaml
except Exception:
    yaml = None

try:
    from pypdf import PdfReader, PdfWriter
except Exception:
    PdfReader = None
    PdfWriter = None

try:
    from PIL import Image
except Exception:
    Image = None

# rapidfuzz for fuzzy matching
try:
    from rapidfuzz import fuzz
except Exception:
    fuzz = None


# =========================
# Defaults: dataset + files
# =========================

DEFAULT_DATASET_CSV = """SupplierID,Deliverdate,CustomerID,LicenseNo,Category,UDID,DeviceNAME,LotNO,SerNo,Model,Number
B00079,20251107,C05278,衛部醫器輸字第033951號,E.3610植入式心律器之脈搏產生器,00802526576331,“波士頓科技”英吉尼心臟節律器,890057,,L111,1
B00079,20251106,C06030,衛部醫器輸字第033951號,E.3610植入式心律器之脈搏產生器,00802526576331,“波士頓科技”英吉尼心臟節律器,872177,,L111,1
B00079,20251106,C00123,衛部醫器輸字第033951號,E.3610植入式心律器之脈搏產生器,00802526576331,“波士頓科技”英吉尼心臟節律器,889490,,L111,1
B00079,20251105,C06034,衛部醫器輸字第033951號,E.3610植入式心律器之脈搏產生器,00802526576331,“波士頓科技”英吉尼心臟節律器,889253,,L111,1
B00079,20251103,C05363,衛部醫器輸字第029100號,E.3610植入式心律器之脈搏產生器,00802526576461,“波士頓科技”艾科雷心臟節律器,869531,,L311,1
B00079,20251103,C06034,衛部醫器輸字第033951號,E.3610植入式心律器之脈搏產生器,00802526576331,“波士頓科技”英吉尼心臟節律器,889230,,L111,1
B00079,20251103,C05278,衛部醫器輸字第029100號,E.3610植入式心律器之脈搏產生器,00802526576485,“波士頓科技”艾科雷心臟節律器,182310,,L331,1
B00051,20251030,C02822,衛部醫器輸字第028560號,L.5980經陰道骨盆腔器官脫垂治療用手術網片,08437007606478,“尼奧麥迪克”舒兒莉芙特骨盆懸吊系統,CC250520,19,CPS02,1
B00079,20251030,C00123,衛部醫器輸字第033951號,E.3610植入式心律器之脈搏產生器,00802526576324,“波士頓科技”英吉尼心臟節律器,915900,,L110,1
B00051,20251030,C02822,衛部醫器輸字第028560號,L.5980經陰道骨盆腔器官脫垂治療用手術網片,08437007606478,“尼奧麥迪克”舒兒莉芙特骨盆懸吊系統,CC250520,20,CPS02,1
B00051,20251029,C02082,衛部醫器輸字第028560號,L.5980經陰道骨盆腔器官脫垂治療用手術網片,08437007606478,“尼奧麥迪克”舒兒莉芙特骨盆懸吊系統,CC250326,4,CPS02,1
B00051,20251029,C02082,衛部醫器輸字第028560號,L.5980經陰道骨盆腔器官脫垂治療用手術網片,08437007606478,“尼奧麥迪克”舒兒莉芙特骨盆懸吊系統,CC250326,5,CPS02,1
B00209,20251028,C03210,衛部醫器輸字第026988號,L.5980經陰道骨盆腔器官脫垂治療用手術網片,07798121803473,“博美敦”凱莉星脫垂修補系統,,00012150,Calistar S,1
B00051,20251028,C01774,衛部醫器輸字第030820號,L.5980經陰道骨盆腔器官脫垂治療用手術網片,08437007606515,“尼奧麥迪克”蜜普思微創骨盆懸吊系統,MB241203,140,KITMIPS02,1
B00209,20251028,C03210,衛部醫器輸字第026988號,L.5980經陰道骨盆腔器官脫垂治療用手術網片,07798121803473,“博美敦”凱莉星脫垂修補系統,,00012154,Calistar S,1
B00051,20251028,C01773,衛部醫器輸字第028560號,L.5980經陰道骨盆腔器官脫垂治療用手術網片,08437007606478,“尼奧麥迪克”舒兒莉芙特骨盆懸吊系統,CC241128,85,CPS02,1
B00209,20251028,C03210,衛部醫器輸字第026988號,L.5980經陰道骨盆腔器官脫垂治療用手術網片,07798121803473,“博美敦”凱莉星脫垂修補系統,,00012155,Calistar S,1
B00051,20251028,C01774,衛部醫器輸字第030820號,L.5980經陰道骨盆腔器官脫垂治療用手術網片,08437007606515,“尼奧麥迪克”蜜普思微創骨盆懸吊系統,MB241203,142,KITMIPS02,1
"""

DEFAULT_AGENTS_YAML = """\
version: "1.1"
schema: "rcc.agents.standard"
defaults:
  max_tokens: 12000
  temperature: 0.2
  output_format: "markdown"
agents:
  - id: schema_validator
    name: "Schema Validator / Mapper"
    description: "Maps arbitrary input columns into the RCC Canonical Schema; reports missing fields & suggested fixes."
    provider: "openai"
    model: "gpt-4o-mini"
    input_schema:
      type: "table"
      canonical_fields:
        - SupplierID
        - Category
        - LicenseNo
        - Model
        - LotNO
        - SerialNo
        - CustomerID
        - DeliverDate
        - TimeZone
        - UDID
        - DeviceNAME
        - Number
    prompt_template: |
      You are a strict data schema validator for a medical-device distribution audit system.
      Task:
      1) Given an input table header list (and sample rows if provided), map columns to the canonical fields.
      2) Output a JSON object with:
         - column_mapping: {canonical_field: source_column_or_null}
         - missing_fields: [..]
         - normalization_rules: [..]
         - confidence: 0..1
      Be conservative; if unsure, set null and explain.
  - id: quantity_outlier_scan
    name: "Quantity Outlier Scan"
    description: "Detects temporal spikes, unusual customers/models, and suspicious repeats."
    provider: "gemini"
    model: "gemini-2.5-flash"
    prompt_template: |
      Analyze the provided distribution records. Identify anomalies:
      - Temporal spikes (by day/week)
      - Customer or Model outliers
      - Repeated Lot/Serial patterns
      Return:
      1) bullet list of anomalies
      2) a short root-cause hypothesis per anomaly
      3) recommended next checks
      Use <span style="color:coral">coral</span> to highlight key entities.
  - id: distribution_storyteller
    name: "Distribution Landscape Storyteller"
    description: "Creates an executive narrative summary with highlighted entities."
    provider: "openai"
    model: "gpt-4.1-mini"
    prompt_template: |
      Write a crisp executive summary of this supply distribution landscape.
      Requirements:
      - Use section headers
      - Provide top suppliers/customers/models, trends, and risks
      - Highlight entities in <span style="color:coral">coral</span>
      - End with 5 action items
  - id: discrepancy_reporter
    name: "Discrepancy Reporter (A vs B)"
    description: "Explains missing/unexpected items and systematic mismatches."
    provider: "anthropic"
    model: "claude-3-5-sonnet-latest"
    prompt_template: |
      You are a reconciliation auditor.
      Given:
      - Dataset A (Supplier shipped) aggregates and exception lists
      - Dataset B (Customer received) aggregates and exception lists
      Produce a discrepancy report:
      - Executive summary
      - Systematic patterns (by customer, model, license, date)
      - Top 10 missing items and top 10 unexpected items
      - Hypotheses and remediation checklist
      Highlight key entities in <span style="color:coral">coral</span>.
  - id: ocr_to_structured_md
    name: "OCR → Structured Markdown"
    description: "Transforms raw OCR into clean structured markdown with term highlighting."
    provider: "gemini"
    model: "gemini-2.5-flash-lite"
    prompt_template: |
      Transform the following OCR text into clean structured Markdown.
      - Use headings, bullet points, and tables where appropriate
      - Preserve critical numbers/dates
      - Highlight regulatory keywords using <span style="color:coral">...</span>
      Keywords include: Recall, Class I/II/III, adverse event, complaint, CAPA, variance, inspection, nonconformance.
  - id: global_insight_agent
    name: "Global Insight Agent (ToC Meta-Analysis)"
    description: "Answers cross-document questions from a compiled ToC."
    provider: "xai"
    model: "grok-3-mini"
    prompt_template: |
      You are analyzing a master Table of Contents of many regulatory summaries.
      Provide:
      - Counts by device area/topic
      - Named entities (suppliers, regulators, device classes)
      - 10 cross-cutting risks/themes
      - A concise answer to the user's question (if provided)
"""

DEFAULT_SKILL_MD = """\
# RCC SKILL.md — System Constitution (Advanced Default)

## 1) Operating Principles
- Be precise and conservative with compliance-related claims.
- Prefer structured outputs (tables, bullet points, JSON when asked).
- For any ambiguity, explicitly state uncertainty and propose verification steps.

## 2) Visual Highlighting (WOW)
When producing Markdown intended for RCC UI, highlight:
- entities (SupplierID, CustomerID, LicenseNo, Model, UDID),
- strong risks (missing, mismatch, spike, anomaly),
using: `<span style="color:coral">...</span>`.

## 3) Data Integrity Rules
- Never fabricate rows or counts.
- If an aggregate is computed, state the grouping keys.
- When reconciling A vs B, separate:
  - Missing in B (present in A only)
  - Unexpected in B (present in B only)
  - Attribute mismatches (LicenseNo/Model differences for same identifier)

## 4) Canonical Schema (Distribution)
Canonical fields:
- SupplierID, CustomerID, DeliverDate, Category, LicenseNo, Model, LotNO, SerialNo, UDID, DeviceNAME, Number, TimeZone

Normalization guidance:
- DeliverDate should be parsed as date; if yyyymmdd, interpret as local date.
- SerialNo may be empty; fallback keys: UDID+LotNO+Model+CustomerID+DeliverDate.

## 5) Agent Chaining
- Each agent step should produce output that can be used by the next step.
- If the user edits agent output, treat that as authoritative new input.

## 6) Safety / Privacy
- Do not output API keys or secrets.
- Avoid disallowed content. Provide safe alternatives.
"""

DEFAULT_MODELS = [
    "gpt-4o-mini",
    "gpt-4.1-mini",
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-3-pro-preview",
    "claude-3-5-sonnet-latest",
    "claude-3-5-haiku-latest",
    "grok-4-fast-reasoning",
    "grok-3-mini",
]


# =========================
# WOW Theme Engine (20 styles)
# =========================

PAINTER_STYLES = [
    "Da Vinci", "Van Gogh", "Monet", "Kandinsky", "Picasso",
    "Frida Kahlo", "Hokusai", "Basquiat", "Matisse", "Rembrandt",
    "Vermeer", "Dali", "Georgia O'Keeffe", "Turner", "Caravaggio",
    "Magritte", "Klimt", "Rothko", "Pollock", "Warhol",
]

THEME_TOKENS: Dict[str, Dict[str, Dict[str, str]]] = {
    # Each style has light/dark tokens; keep it consistent for CSS injection.
    "Da Vinci": {
        "light": dict(bg="#F6F0E2", panel="rgba(255,255,255,0.65)", border="rgba(60,40,20,0.25)",
                      text="#2B1F14", muted="#6A5746", accent="#8B5A2B", coral="#FF6F61", glow="rgba(139,90,43,0.35)"),
        "dark": dict(bg="#15110C", panel="rgba(25,20,14,0.72)", border="rgba(246,240,226,0.18)",
                     text="#F6F0E2", muted="#C7B7A4", accent="#C79A63", coral="#FF7A6E", glow="rgba(199,154,99,0.35)"),
    },
    "Van Gogh": {
        "light": dict(bg="#F3F7FF", panel="rgba(255,255,255,0.70)", border="rgba(10,35,90,0.18)",
                      text="#0E1A33", muted="#35507A", accent="#F2B705", coral="#FF6F61", glow="rgba(242,183,5,0.35)"),
        "dark": dict(bg="#071226", panel="rgba(10,20,40,0.72)", border="rgba(242,183,5,0.22)",
                     text="#EAF2FF", muted="#A8C0E6", accent="#F2B705", coral="#FF7A6E", glow="rgba(242,183,5,0.35)"),
    },
    "Monet": {
        "light": dict(bg="#F4FBFA", panel="rgba(255,255,255,0.68)", border="rgba(30,90,90,0.18)",
                      text="#12302E", muted="#3B6B68", accent="#63B5AF", coral="#FF6F61", glow="rgba(99,181,175,0.35)"),
        "dark": dict(bg="#071A18", panel="rgba(10,30,28,0.72)", border="rgba(160,230,225,0.18)",
                     text="#E8FFFD", muted="#A7D9D6", accent="#63B5AF", coral="#FF7A6E", glow="rgba(99,181,175,0.35)"),
    },
    "Kandinsky": {
        "light": dict(bg="#FFFFFF", panel="rgba(255,255,255,0.70)", border="rgba(30,30,30,0.14)",
                      text="#141414", muted="#4B4B4B", accent="#1E5EFF", coral="#FF6F61", glow="rgba(30,94,255,0.30)"),
        "dark": dict(bg="#0B0D12", panel="rgba(15,18,26,0.72)", border="rgba(255,255,255,0.12)",
                     text="#F5F7FF", muted="#B9C0D8", accent="#1E5EFF", coral="#FF7A6E", glow="rgba(30,94,255,0.30)"),
    },
    "Picasso": {
        "light": dict(bg="#FFF7F0", panel="rgba(255,255,255,0.70)", border="rgba(80,40,20,0.18)",
                      text="#2A1C16", muted="#6E4C3D", accent="#D94E41", coral="#FF6F61", glow="rgba(217,78,65,0.32)"),
        "dark": dict(bg="#120C0A", panel="rgba(20,14,12,0.72)", border="rgba(255,200,170,0.14)",
                     text="#FFF1E8", muted="#D8B6A5", accent="#D94E41", coral="#FF7A6E", glow="rgba(217,78,65,0.32)"),
    },
    "Frida Kahlo": {
        "light": dict(bg="#FFF5F7", panel="rgba(255,255,255,0.70)", border="rgba(120,30,60,0.18)",
                      text="#2D0F1C", muted="#6C2A3F", accent="#2BA84A", coral="#FF6F61", glow="rgba(43,168,74,0.30)"),
        "dark": dict(bg="#14070D", panel="rgba(22,10,16,0.72)", border="rgba(255,255,255,0.12)",
                     text="#FFE9F2", muted="#E0AFC4", accent="#2BA84A", coral="#FF7A6E", glow="rgba(43,168,74,0.30)"),
    },
    "Hokusai": {
        "light": dict(bg="#F2F8FF", panel="rgba(255,255,255,0.70)", border="rgba(0,70,120,0.18)",
                      text="#071B2B", muted="#2A5A7A", accent="#1D6FA3", coral="#FF6F61", glow="rgba(29,111,163,0.30)"),
        "dark": dict(bg="#041019", panel="rgba(8,18,28,0.72)", border="rgba(180,230,255,0.14)",
                     text="#E9F7FF", muted="#A9D2E8", accent="#1D6FA3", coral="#FF7A6E", glow="rgba(29,111,163,0.30)"),
    },
    "Basquiat": {
        "light": dict(bg="#FFFDF2", panel="rgba(255,255,255,0.70)", border="rgba(20,20,20,0.16)",
                      text="#101010", muted="#505050", accent="#FFB000", coral="#FF6F61", glow="rgba(255,176,0,0.30)"),
        "dark": dict(bg="#0E0D0A", panel="rgba(20,18,12,0.72)", border="rgba(255,255,255,0.12)",
                     text="#FFF9E0", muted="#D6CBA8", accent="#FFB000", coral="#FF7A6E", glow="rgba(255,176,0,0.30)"),
    },
    "Matisse": {
        "light": dict(bg="#F7FFFB", panel="rgba(255,255,255,0.70)", border="rgba(20,90,60,0.16)",
                      text="#062117", muted="#2C6B52", accent="#0FB28A", coral="#FF6F61", glow="rgba(15,178,138,0.30)"),
        "dark": dict(bg="#04110C", panel="rgba(10,22,16,0.72)", border="rgba(220,255,245,0.12)",
                     text="#E8FFF7", muted="#A7E2D0", accent="#0FB28A", coral="#FF7A6E", glow="rgba(15,178,138,0.30)"),
    },
    "Rembrandt": {
        "light": dict(bg="#FBF3E8", panel="rgba(255,255,255,0.65)", border="rgba(80,50,20,0.18)",
                      text="#24150C", muted="#6A4B33", accent="#B07D35", coral="#FF6F61", glow="rgba(176,125,53,0.30)"),
        "dark": dict(bg="#120B06", panel="rgba(18,12,8,0.75)", border="rgba(255,220,170,0.14)",
                     text="#FFEFE0", muted="#D7B894", accent="#B07D35", coral="#FF7A6E", glow="rgba(176,125,53,0.30)"),
    },
    "Vermeer": {
        "light": dict(bg="#F5F9FF", panel="rgba(255,255,255,0.70)", border="rgba(10,30,70,0.16)",
                      text="#0C1C3A", muted="#3B5A8C", accent="#2E5AAC", coral="#FF6F61", glow="rgba(46,90,172,0.30)"),
        "dark": dict(bg="#060B14", panel="rgba(10,16,28,0.72)", border="rgba(255,255,255,0.12)",
                     text="#EDF3FF", muted="#B4C6E8", accent="#2E5AAC", coral="#FF7A6E", glow="rgba(46,90,172,0.30)"),
    },
    "Dali": {
        "light": dict(bg="#FFF7EE", panel="rgba(255,255,255,0.70)", border="rgba(120,60,20,0.16)",
                      text="#2B1708", muted="#7A4C2A", accent="#7E3AF2", coral="#FF6F61", glow="rgba(126,58,242,0.30)"),
        "dark": dict(bg="#100907", panel="rgba(18,12,10,0.75)", border="rgba(255,255,255,0.12)",
                     text="#FFEFE2", muted="#D9B7A1", accent="#7E3AF2", coral="#FF7A6E", glow="rgba(126,58,242,0.30)"),
    },
    "Georgia O'Keeffe": {
        "light": dict(bg="#FFF8F8", panel="rgba(255,255,255,0.70)", border="rgba(100,20,30,0.16)",
                      text="#2A0E13", muted="#7A3A44", accent="#D7263D", coral="#FF6F61", glow="rgba(215,38,61,0.30)"),
        "dark": dict(bg="#12070A", panel="rgba(20,10,12,0.74)", border="rgba(255,255,255,0.12)",
                     text="#FFECEF", muted="#E1B4BD", accent="#D7263D", coral="#FF7A6E", glow="rgba(215,38,61,0.30)"),
    },
    "Turner": {
        "light": dict(bg="#F6FAFF", panel="rgba(255,255,255,0.70)", border="rgba(30,60,90,0.16)",
                      text="#0E2033", muted="#3B678A", accent="#FF7A00", coral="#FF6F61", glow="rgba(255,122,0,0.30)"),
        "dark": dict(bg="#06121C", panel="rgba(10,20,30,0.72)", border="rgba(255,255,255,0.12)",
                     text="#EAF6FF", muted="#A9C9E3", accent="#FF7A00", coral="#FF7A6E", glow="rgba(255,122,0,0.30)"),
    },
    "Caravaggio": {
        "light": dict(bg="#F7F2EA", panel="rgba(255,255,255,0.66)", border="rgba(20,20,20,0.18)",
                      text="#171411", muted="#5C554E", accent="#C1121F", coral="#FF6F61", glow="rgba(193,18,31,0.30)"),
        "dark": dict(bg="#070605", panel="rgba(14,12,10,0.78)", border="rgba(255,255,255,0.12)",
                     text="#FFF1E6", muted="#CDBFB3", accent="#C1121F", coral="#FF7A6E", glow="rgba(193,18,31,0.30)"),
    },
    "Magritte": {
        "light": dict(bg="#F5FFFE", panel="rgba(255,255,255,0.70)", border="rgba(0,50,60,0.16)",
                      text="#06252A", muted="#2B6E77", accent="#00A6A6", coral="#FF6F61", glow="rgba(0,166,166,0.30)"),
        "dark": dict(bg="#041516", panel="rgba(8,22,24,0.72)", border="rgba(255,255,255,0.12)",
                     text="#E8FFFD", muted="#9FE3DE", accent="#00A6A6", coral="#FF7A6E", glow="rgba(0,166,166,0.30)"),
    },
    "Klimt": {
        "light": dict(bg="#FFFBF0", panel="rgba(255,255,255,0.70)", border="rgba(90,70,10,0.18)",
                      text="#221A04", muted="#6F5A10", accent="#D4AF37", coral="#FF6F61", glow="rgba(212,175,55,0.30)"),
        "dark": dict(bg="#0E0B04", panel="rgba(18,14,8,0.75)", border="rgba(255,255,255,0.12)",
                     text="#FFF7D6", muted="#E4D293", accent="#D4AF37", coral="#FF7A6E", glow="rgba(212,175,55,0.30)"),
    },
    "Rothko": {
        "light": dict(bg="#FFF6F2", panel="rgba(255,255,255,0.68)", border="rgba(90,20,20,0.16)",
                      text="#2A0B0B", muted="#7A3A3A", accent="#8A2BE2", coral="#FF6F61", glow="rgba(138,43,226,0.28)"),
        "dark": dict(bg="#100606", panel="rgba(18,10,10,0.78)", border="rgba(255,255,255,0.12)",
                     text="#FFE8E8", muted="#E2B7B7", accent="#8A2BE2", coral="#FF7A6E", glow="rgba(138,43,226,0.28)"),
    },
    "Pollock": {
        "light": dict(bg="#FBFBFB", panel="rgba(255,255,255,0.70)", border="rgba(30,30,30,0.14)",
                      text="#101010", muted="#555555", accent="#00C2FF", coral="#FF6F61", glow="rgba(0,194,255,0.30)"),
        "dark": dict(bg="#0B0B0B", panel="rgba(20,20,20,0.72)", border="rgba(255,255,255,0.12)",
                     text="#F5F5F5", muted="#BDBDBD", accent="#00C2FF", coral="#FF7A6E", glow="rgba(0,194,255,0.30)"),
    },
    "Warhol": {
        "light": dict(bg="#FFF3FD", panel="rgba(255,255,255,0.70)", border="rgba(90,0,90,0.16)",
                      text="#2A0526", muted="#7A3A74", accent="#FF2AA1", coral="#FF6F61", glow="rgba(255,42,161,0.30)"),
        "dark": dict(bg="#120611", panel="rgba(20,10,20,0.74)", border="rgba(255,255,255,0.12)",
                     text="#FFE6FB", muted="#E4B7DD", accent="#FF2AA1", coral="#FF7A6E", glow="rgba(255,42,161,0.30)"),
    },
}

# Safety: ensure all styles exist even if dict is missing entries.
for s in PAINTER_STYLES:
    if s not in THEME_TOKENS:
        THEME_TOKENS[s] = THEME_TOKENS["Kandinsky"]


# =========================
# Localization (EN / zh-TW)
# =========================

T = {
    "app_title": {"en": "Regulatory Command Center (RCC)", "zh": "法規指揮中心（RCC）"},
    "tagline": {"en": "Supply-chain integrity + Agentic PDF intelligence — with WOW UI.",
                "zh": "供應鏈一致性稽核 + Agentic PDF 文件智慧 — WOW 介面體驗。"},
    "theme": {"en": "Theme", "zh": "主題"},
    "style": {"en": "Painter Style", "zh": "畫家風格"},
    "jackpot": {"en": "Jackpot", "zh": "隨機挑選"},
    "mode": {"en": "Mode", "zh": "模式"},
    "light": {"en": "Light", "zh": "淺色"},
    "dark": {"en": "Dark", "zh": "深色"},
    "language": {"en": "Language", "zh": "語言"},
    "status": {"en": "Status", "zh": "狀態"},
    "api_heartbeat": {"en": "API Heartbeat", "zh": "API 連線心跳"},
    "agent_state": {"en": "Agent State", "zh": "代理狀態"},
    "data_freshness": {"en": "Data Freshness", "zh": "資料更新時間"},
    "token_usage": {"en": "Token Usage", "zh": "Token 用量"},
    "idle": {"en": "Idle", "zh": "待機"},
    "reasoning": {"en": "Reasoning", "zh": "推理中"},
    "generating": {"en": "Generating", "zh": "生成中"},
    "verifying": {"en": "Verifying", "zh": "驗證中"},
    "config_hub": {"en": "Configuration Hub", "zh": "設定中心"},
    "default_model": {"en": "Default Model", "zh": "預設模型"},
    "temperature": {"en": "Temperature", "zh": "溫度"},
    "max_tokens": {"en": "Max tokens", "zh": "最大 tokens"},
    "api_keys": {"en": "API Keys", "zh": "API 金鑰"},
    "openai_key": {"en": "OpenAI API Key", "zh": "OpenAI API Key"},
    "gemini_key": {"en": "Gemini API Key", "zh": "Gemini API Key"},
    "anthropic_key": {"en": "Anthropic API Key", "zh": "Anthropic API Key"},
    "xai_key": {"en": "Grok (xAI) API Key", "zh": "Grok（xAI）API Key"},
    "nav": {"en": "Navigation", "zh": "導覽"},
    "module_a": {"en": "A) Distribution Consistency Lab", "zh": "A）配送一致性實驗室"},
    "module_b": {"en": "B) Intelligent Document Factory", "zh": "B）智慧文件工廠"},
    "module_c": {"en": "C) Batch PDF Auto-Processor", "zh": "C）批次 PDF 自動處理"},
    "brains": {"en": "Brains: agents.yaml & SKILL.md", "zh": "大腦：agents.yaml 與 SKILL.md"},
    "dataset_a": {"en": "Dataset A (Supplier shipped)", "zh": "資料集 A（供應商出貨）"},
    "dataset_b": {"en": "Dataset B (Customer received)", "zh": "資料集 B（客戶收貨）"},
    "upload": {"en": "Upload", "zh": "上傳"},
    "paste": {"en": "Paste", "zh": "貼上"},
    "load_default": {"en": "Load default datasets", "zh": "載入預設資料集"},
    "filters": {"en": "Filters", "zh": "篩選"},
    "run_check": {"en": "Run consistency check", "zh": "執行一致性檢查"},
    "exact_match": {"en": "Exact match", "zh": "精準比對"},
    "fuzzy_match": {"en": "Fuzzy match", "zh": "模糊比對"},
    "fuzzy_threshold": {"en": "Fuzzy threshold", "zh": "模糊門檻"},
    "visuals": {"en": "Visuals", "zh": "視覺化"},
    "summary": {"en": "AI Summary", "zh": "AI 摘要"},
    "doc_input": {"en": "Document input", "zh": "文件輸入"},
    "text_md": {"en": "Text / Markdown", "zh": "文字 / Markdown"},
    "pdf_upload": {"en": "Upload PDF", "zh": "上傳 PDF"},
    "pages": {"en": "Pages (e.g., 1,3-5)", "zh": "頁碼（例如 1,3-5）"},
    "extract": {"en": "Extract", "zh": "擷取"},
    "editor": {"en": "Editor", "zh": "編輯器"},
    "raw": {"en": "Raw", "zh": "原始"},
    "rendered": {"en": "Rendered Preview", "zh": "渲染預覽"},
    "agent_chain": {"en": "Agentic Chain", "zh": "代理鏈"},
    "select_agent": {"en": "Select agent", "zh": "選擇代理"},
    "prompt": {"en": "Prompt", "zh": "提示詞"},
    "execute_step": {"en": "Execute step", "zh": "執行步驟"},
    "output": {"en": "Output", "zh": "輸出"},
    "edit_for_next": {"en": "Edit output to feed next agent", "zh": "編輯輸出作為下一代理輸入"},
    "download": {"en": "Download", "zh": "下載"},
    "standardize": {"en": "Standardize", "zh": "標準化"},
    "scan_folder": {"en": "Scan folder", "zh": "掃描資料夾"},
    "working_folder": {"en": "Working folder", "zh": "工作資料夾"},
    "process_all": {"en": "Process all PDFs", "zh": "處理所有 PDFs"},
    "toc": {"en": "Master ToC", "zh": "總目錄（ToC）"},
}

def tr(key: str) -> str:
    lang = st.session_state.get("lang", "en")
    return T.get(key, {}).get(lang, key)


# =========================
# Helpers: files + standardization
# =========================

AGENTS_PATH = "agents.yaml"
SKILL_PATH = "SKILL.md"
DEFAULT_DATASET_JSON = "defaultdataset.json"


def ensure_default_files():
    # agents.yaml
    if not os.path.exists(AGENTS_PATH):
        with open(AGENTS_PATH, "w", encoding="utf-8") as f:
            f.write(DEFAULT_AGENTS_YAML)

    # SKILL.md
    if not os.path.exists(SKILL_PATH):
        with open(SKILL_PATH, "w", encoding="utf-8") as f:
            f.write(DEFAULT_SKILL_MD)

    # default dataset json
    if not os.path.exists(DEFAULT_DATASET_JSON):
        df = pd.read_csv(io.StringIO(DEFAULT_DATASET_CSV))
        # Save as list[dict] for HF friendliness
        recs = df.to_dict(orient="records")
        with open(DEFAULT_DATASET_JSON, "w", encoding="utf-8") as f:
            json.dump(recs, f, ensure_ascii=False, indent=2)


def read_text_file(path: str, fallback: str = "") -> str:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return fallback


def write_text_file(path: str, content: str):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def safe_load_yaml(text: str) -> Any:
    if yaml is None:
        raise RuntimeError("pyyaml is not installed. Please add pyyaml to requirements.")
    return yaml.safe_load(text)


def safe_dump_yaml(obj: Any) -> str:
    if yaml is None:
        raise RuntimeError("pyyaml is not installed. Please add pyyaml to requirements.")
    return yaml.safe_dump(obj, sort_keys=False, allow_unicode=True)


def standardize_agents_yaml(raw_text: str) -> Tuple[str, List[str]]:
    """
    Transform non-standard YAML into RCC standard:
    version, schema, defaults, agents:[{id,name,description,provider,model,input_schema,prompt_template}]
    Heuristics:
    - If top-level is a list -> assume it's agents list.
    - If top-level has 'agents' but agent keys differ (e.g., 'prompt' instead of 'prompt_template') -> map.
    - If it looks like OpenAI swarm configs -> map 'system'/'instructions' etc.
    """
    notes: List[str] = []
    try:
        data = safe_load_yaml(raw_text)
    except Exception as e:
        # If not YAML, treat as plain text and wrap one agent
        notes.append(f"Parse error; wrapped as single agent. Error: {e}")
        std = {
            "version": "1.1",
            "schema": "rcc.agents.standard",
            "defaults": {"max_tokens": 12000, "temperature": 0.2, "output_format": "markdown"},
            "agents": [{
                "id": "uploaded_agent",
                "name": "Uploaded Agent",
                "description": "Standardized wrapper for uploaded config.",
                "provider": "openai",
                "model": "gpt-4o-mini",
                "input_schema": {"type": "text"},
                "prompt_template": raw_text.strip()[:20000],
            }]
        }
        return safe_dump_yaml(std), notes

    # If already in standard form
    if isinstance(data, dict) and "agents" in data and isinstance(data["agents"], list):
        # Normalize each agent keys
        new_agents = []
        for i, a in enumerate(data["agents"]):
            if not isinstance(a, dict):
                notes.append(f"Agent #{i} was not a dict; skipped.")
                continue
            agent = dict(a)

            # key mapping
            if "prompt_template" not in agent:
                for k in ["prompt", "template", "system_prompt", "instructions", "system"]:
                    if k in agent and isinstance(agent[k], str):
                        agent["prompt_template"] = agent[k]
                        notes.append(f"Agent {agent.get('id', i)}: mapped '{k}' -> 'prompt_template'.")
                        break
            if "id" not in agent or not agent["id"]:
                agent["id"] = f"agent_{i+1}"
                notes.append(f"Agent #{i}: missing id -> {agent['id']}")
            if "name" not in agent:
                agent["name"] = agent["id"].replace("_", " ").title()
                notes.append(f"Agent {agent['id']}: missing name -> autogenerated.")
            if "provider" not in agent:
                agent["provider"] = "openai"
                notes.append(f"Agent {agent['id']}: missing provider -> openai")
            if "model" not in agent:
                agent["model"] = "gpt-4o-mini"
                notes.append(f"Agent {agent['id']}: missing model -> gpt-4o-mini")
            if "description" not in agent:
                agent["description"] = ""
            if "input_schema" not in agent:
                agent["input_schema"] = {"type": "text"}

            # remove non-standard big blobs if desired (keep original keys untouched for user)
            new_agents.append(agent)

        std = {
            "version": str(data.get("version", "1.1")),
            "schema": str(data.get("schema", "rcc.agents.standard")),
            "defaults": data.get("defaults", {"max_tokens": 12000, "temperature": 0.2, "output_format": "markdown"}),
            "agents": new_agents,
        }
        return safe_dump_yaml(std), notes

    # If top-level is list => agents list
    if isinstance(data, list):
        notes.append("Top-level YAML was a list; treated as agents list.")
        agents = []
        for i, a in enumerate(data):
            if not isinstance(a, dict):
                continue
            agents.append({
                "id": a.get("id") or a.get("name") or f"agent_{i+1}",
                "name": a.get("name") or (a.get("id") or f"Agent {i+1}"),
                "description": a.get("description") or "",
                "provider": a.get("provider") or "openai",
                "model": a.get("model") or "gpt-4o-mini",
                "input_schema": a.get("input_schema") or {"type": "text"},
                "prompt_template": a.get("prompt_template") or a.get("prompt") or a.get("system") or "",
            })
        std = {
            "version": "1.1",
            "schema": "rcc.agents.standard",
            "defaults": {"max_tokens": 12000, "temperature": 0.2, "output_format": "markdown"},
            "agents": agents,
        }
        return safe_dump_yaml(std), notes

    # Unknown dict shape -> wrap into standard with one fixer agent and one "raw config" agent
    notes.append("Unknown YAML shape; wrapped into standard container with a single agent.")
    std = {
        "version": "1.1",
        "schema": "rcc.agents.standard",
        "defaults": {"max_tokens": 12000, "temperature": 0.2, "output_format": "markdown"},
        "agents": [{
            "id": "uploaded_agent",
            "name": "Uploaded Agent",
            "description": "Standardized wrapper for uploaded config.",
            "provider": "openai",
            "model": "gpt-4o-mini",
            "input_schema": {"type": "text"},
            "prompt_template": f"Interpret and apply this configuration:\n\n{raw_text[:20000]}",
        }]
    }
    return safe_dump_yaml(std), notes


# =========================
# LLM Provider wrapper
# =========================

def estimate_tokens(text: str) -> int:
    # rough estimate; better than nothing for dashboard
    return max(1, int(len(text) / 4))


def resolve_api_key(provider: str) -> Optional[str]:
    # provider in: openai, gemini, anthropic, xai
    env_map = {
        "openai": "OPENAI_API_KEY",
        "gemini": "GEMINI_API_KEY",
        "anthropic": "ANTHROPIC_API_KEY",
        "xai": "XAI_API_KEY",
    }
    env_key = env_map.get(provider)
    if env_key and os.environ.get(env_key):
        return os.environ.get(env_key)

    # otherwise session-provided
    return st.session_state.get(f"{provider}_api_key")


def llm_generate(provider: str, model: str, system_skill: str, prompt: str,
                 max_tokens: int = 12000, temperature: float = 0.2) -> str:
    """
    Best-effort multi-provider generation.
    If provider SDK is missing or key missing, return an informative placeholder.
    """
    key = resolve_api_key(provider)
    if not key:
        return f"[LLM disabled] Missing API key for provider '{provider}'."

    # OpenAI
    if provider == "openai":
        try:
            from openai import OpenAI
            client = OpenAI(api_key=key)
            resp = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_skill},
                    {"role": "user", "content": prompt},
                ],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return resp.choices[0].message.content or ""
        except Exception as e:
            return f"[OpenAI error] {e}"

    # Gemini
    if provider == "gemini":
        try:
            import google.generativeai as genai
            genai.configure(api_key=key)
            m = genai.GenerativeModel(model_name=model, system_instruction=system_skill)
            r = m.generate_content(prompt, generation_config={"temperature": temperature, "max_output_tokens": max_tokens})
            return getattr(r, "text", "") or str(r)
        except Exception as e:
            return f"[Gemini error] {e}"

    # Anthropic
    if provider == "anthropic":
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=key)
            msg = client.messages.create(
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_skill,
                messages=[{"role": "user", "content": prompt}],
            )
            # content is list of blocks
            out = []
            for b in msg.content:
                if hasattr(b, "text"):
                    out.append(b.text)
                else:
                    out.append(str(b))
            return "\n".join(out).strip()
        except Exception as e:
            return f"[Anthropic error] {e}"

    # xAI (Grok) — OpenAI-compatible API in many setups; try base_url if present
    if provider == "xai":
        try:
            from openai import OpenAI
            base_url = os.environ.get("XAI_BASE_URL", "https://api.x.ai/v1")
            client = OpenAI(api_key=key, base_url=base_url)
            resp = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_skill},
                    {"role": "user", "content": prompt},
                ],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return resp.choices[0].message.content or ""
        except Exception as e:
            return f"[xAI error] {e}"

    return f"[LLM disabled] Unknown provider '{provider}'."


# =========================
# Data: parsing + canonicalization
# =========================

CANONICAL_COLS = [
    "SupplierID", "Category", "LicenseNo", "Model", "LotNO", "SerialNo",
    "CustomerID", "DeliverDate", "TimeZone", "UDID", "DeviceNAME", "Number"
]

ALIASES = {
    "Deliverdate": "DeliverDate",
    "SerNo": "SerialNo",
    "LotNo": "LotNO",
    "DeviceName": "DeviceNAME",
    "Qty": "Number",
}

def canonicalize_df(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # rename aliases
    rename = {}
    for c in df.columns:
        if c in ALIASES:
            rename[c] = ALIASES[c]
    df = df.rename(columns=rename)

    # ensure columns exist
    for c in CANONICAL_COLS:
        if c not in df.columns:
            df[c] = None

    # parse date
    if "DeliverDate" in df.columns:
        df["DeliverDate"] = df["DeliverDate"].astype(str).replace({"None": None, "nan": None})
        # yyyymmdd
        def parse_date(x):
            if not x or x.lower() == "none":
                return pd.NaT
            x = str(x).strip()
            if re.fullmatch(r"\d{8}", x):
                return pd.to_datetime(x, format="%Y%m%d", errors="coerce")
            return pd.to_datetime(x, errors="coerce")
        df["DeliverDate"] = df["DeliverDate"].apply(parse_date)

    # number numeric
    df["Number"] = pd.to_numeric(df["Number"], errors="coerce").fillna(0).astype(int)

    # normalize empties
    for c in ["SupplierID", "CustomerID", "LicenseNo", "Category", "UDID", "DeviceNAME", "LotNO", "SerialNo", "Model", "TimeZone"]:
        df[c] = df[c].astype(str).replace({"None": "", "nan": ""}).fillna("")
        df[c] = df[c].str.strip()

    return df[CANONICAL_COLS]


def load_default_datasets() -> Tuple[pd.DataFrame, pd.DataFrame]:
    df_a = pd.read_csv(io.StringIO(DEFAULT_DATASET_CSV))
    df_a = canonicalize_df(df_a)

    # Create a default Dataset B with intentional discrepancies (missing/unexpected/license mismatch/time drift)
    df_b = df_a.copy()

    # Remove a few rows (simulate missing receipts)
    if len(df_b) > 3:
        df_b = df_b.drop(df_b.index[[1, 4]]).reset_index(drop=True)

    # Modify some fields (simulate mismatch)
    if len(df_b) > 2:
        df_b.loc[0, "LicenseNo"] = df_b.loc[0, "LicenseNo"] + "（客端登錄差異）"
    if len(df_b) > 3:
        df_b.loc[2, "DeliverDate"] = df_b.loc[2, "DeliverDate"] + pd.Timedelta(days=2)

    # Add one unexpected row
    extra = df_a.iloc[0].copy()
    extra["LotNO"] = "UNEXPECTED-" + (extra["LotNO"] or "X")
    extra["CustomerID"] = extra["CustomerID"] or "C00000"
    extra["DeliverDate"] = (extra["DeliverDate"] or pd.Timestamp.today()) + pd.Timedelta(days=1)
    df_b = pd.concat([df_b, pd.DataFrame([extra])], ignore_index=True)
    df_b = canonicalize_df(df_b)
    return df_a, df_b


def parse_user_table(text: str) -> pd.DataFrame:
    text = (text or "").strip()
    if not text:
        return pd.DataFrame(columns=CANONICAL_COLS)

    # Try JSON / JSONL
    if text.lstrip().startswith("[") or text.lstrip().startswith("{"):
        try:
            obj = json.loads(text)
            if isinstance(obj, dict):
                obj = [obj]
            df = pd.DataFrame(obj)
            return canonicalize_df(df)
        except Exception:
            pass

    # Try CSV
    try:
        df = pd.read_csv(io.StringIO(text))
        return canonicalize_df(df)
    except Exception:
        # last resort: TSV
        try:
            df = pd.read_csv(io.StringIO(text), sep="\t")
            return canonicalize_df(df)
        except Exception:
            return pd.DataFrame(columns=CANONICAL_COLS)


def load_uploaded_file(upload) -> pd.DataFrame:
    if upload is None:
        return pd.DataFrame(columns=CANONICAL_COLS)

    name = upload.name.lower()
    b = upload.read()
    bio = io.BytesIO(b)

    try:
        if name.endswith(".csv"):
            df = pd.read_csv(bio)
        elif name.endswith(".xlsx") or name.endswith(".xls"):
            df = pd.read_excel(bio)
        elif name.endswith(".json"):
            obj = json.loads(b.decode("utf-8"))
            if isinstance(obj, dict):
                obj = [obj]
            df = pd.DataFrame(obj)
        else:
            # fallback
            df = pd.read_csv(bio)
    except Exception:
        return pd.DataFrame(columns=CANONICAL_COLS)

    return canonicalize_df(df)


# =========================
# Visualization: Distribution (6) + Inconsistency (5)
# =========================

def plot_sankey(df: pd.DataFrame, tokens: Dict[str, str]) -> go.Figure:
    # Build flows: SupplierID -> LicenseNo -> Model -> CustomerID
    cols = ["SupplierID", "LicenseNo", "Model", "CustomerID"]
    tmp = df.copy()
    for c in cols:
        tmp[c] = tmp[c].replace("", "(blank)")
    tmp["count"] = tmp["Number"].clip(lower=1)

    links = []
    def add_links(src_col, tgt_col):
        g = tmp.groupby([src_col, tgt_col], as_index=False)["count"].sum()
        for _, r in g.iterrows():
            links.append((f"{src_col}:{r[src_col]}", f"{tgt_col}:{r[tgt_col]}", int(r["count"])))

    add_links("SupplierID", "LicenseNo")
    add_links("LicenseNo", "Model")
    add_links("Model", "CustomerID")

    nodes = sorted({a for a,_,_ in links} | {b for _,b,_ in links})
    idx = {n:i for i,n in enumerate(nodes)}
    source = [idx[a] for a,_,_ in links]
    target = [idx[b] for _,b,_ in links]
    value  = [v for *_,v in links]

    fig = go.Figure(data=[go.Sankey(
        node=dict(
            pad=18,
            thickness=14,
            line=dict(color=tokens["border"], width=1),
            label=[n.split(":",1)[1] for n in nodes],
            color=tokens["panel"],
        ),
        link=dict(
            source=source,
            target=target,
            value=value,
            color=tokens["glow"],
        )
    )])
    fig.update_layout(
        title="Sankey Flow: Supplier → License → Model → Customer",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=tokens["text"]),
        height=520,
    )
    return fig


def plot_temporal_pulse(df: pd.DataFrame, tokens: Dict[str, str]) -> go.Figure:
    x = df.copy()
    x["day"] = pd.to_datetime(x["DeliverDate"], errors="coerce").dt.date
    g = x.groupby("day", as_index=False)["Number"].sum().dropna()
    if g.empty:
        g = pd.DataFrame({"day":[datetime.today().date()], "Number":[0]})
    # anomaly: > mean + 2 std
    m, s = g["Number"].mean(), g["Number"].std() if len(g) > 1 else (g["Number"].mean(), 0)
    g["anomaly"] = g["Number"] > (m + 2*s if s else m + 3)

    fig = go.Figure()
    fig.add_trace(go.Bar(x=g["day"], y=g["Number"], name="Volume",
                         marker_color=tokens["accent"], opacity=0.55))
    fig.add_trace(go.Scatter(x=g["day"], y=g["Number"], mode="lines+markers",
                             name="Trend", line=dict(color=tokens["text"], width=2)))
    # anomaly beacons
    ga = g[g["anomaly"]]
    if not ga.empty:
        fig.add_trace(go.Scatter(
            x=ga["day"], y=ga["Number"], mode="markers", name="Anomaly Beacons",
            marker=dict(size=16, color="#FF3B30", symbol="circle-open", line=dict(width=3, color="#FF3B30"))
        ))
    fig.update_layout(
        title="Temporal Pulse: Volume over Time (with Anomaly Beacons)",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=tokens["text"]), height=420
    )
    return fig


def plot_mosaic_heatmap(df: pd.DataFrame, tokens: Dict[str, str]) -> go.Figure:
    x = df.copy()
    x["CustomerID"] = x["CustomerID"].replace("", "(blank)")
    x["Model"] = x["Model"].replace("", "(blank)")
    g = x.groupby(["CustomerID","Model"], as_index=False)["Number"].sum()
    if g.empty:
        g = pd.DataFrame({"CustomerID":["(blank)"], "Model":["(blank)"], "Number":[0]})
    pivot = g.pivot(index="CustomerID", columns="Model", values="Number").fillna(0)
    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale="Blues" if tokens["accent"] != "#D94E41" else "Reds",
        colorbar=dict(title="Volume"),
    ))
    fig.update_layout(
        title="Customer–Model Mosaic Heatmap (click/hover to drill mentally)",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=tokens["text"]), height=520
    )
    return fig


def plot_treemap(df: pd.DataFrame, tokens: Dict[str, str]) -> go.Figure:
    x = df.copy()
    x["Category"] = x["Category"].replace("", "(blank)")
    x["Model"] = x["Model"].replace("", "(blank)")
    g = x.groupby(["Category","Model"], as_index=False)["Number"].sum()
    fig = px.treemap(g, path=["Category","Model"], values="Number",
                     color="Number", color_continuous_scale="Viridis")
    fig.update_layout(
        title="Treemap Landscape: Category → Model",
        paper_bgcolor="rgba(0,0,0,0)", font=dict(color=tokens["text"]), height=520,
        coloraxis_showscale=False
    )
    return fig


def plot_timezone_map(df: pd.DataFrame, tokens: Dict[str, str]) -> go.Figure:
    # If no timezone, show a pseudo-map: counts by timezone label
    x = df.copy()
    tz = x["TimeZone"].replace("", "Unknown")
    g = tz.value_counts().reset_index()
    g.columns = ["TimeZone","Count"]
    fig = px.bar(g, x="TimeZone", y="Count", title="Geospatial / Timezone Reach (proxy)")
    fig.update_traces(marker_color=tokens["accent"], opacity=0.65)
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color=tokens["text"]), height=380)
    return fig


def plot_pareto(df: pd.DataFrame, by: str, tokens: Dict[str, str]) -> go.Figure:
    x = df.copy()
    x[by] = x[by].replace("", "(blank)")
    g = x.groupby(by, as_index=False)["Number"].sum().sort_values("Number", ascending=False)
    g["cum_pct"] = (g["Number"].cumsum() / max(1, g["Number"].sum())) * 100
    fig = go.Figure()
    fig.add_trace(go.Bar(x=g[by], y=g["Number"], name="Units", marker_color=tokens["accent"], opacity=0.65))
    fig.add_trace(go.Scatter(x=g[by], y=g["cum_pct"], name="Cumulative %", yaxis="y2",
                             line=dict(color=tokens["text"], width=2)))
    fig.update_layout(
        title=f"Pareto Power Wall: {by} (80/20)",
        yaxis=dict(title="Units"),
        yaxis2=dict(title="Cumulative %", overlaying="y", side="right", range=[0, 105]),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=tokens["text"]), height=420,
        xaxis=dict(tickangle=-25),
    )
    # 80% line
    fig.add_hline(y=80, line_dash="dot", line_color="#FF6F61", yref="y2")
    return fig


def reconcile_datasets(
    a: pd.DataFrame, b: pd.DataFrame,
    match_mode: str = "exact",
    fuzzy_threshold: int = 92
) -> Dict[str, Any]:
    """
    Build reconciliation result:
    - matched pairs (best-effort)
    - missing_in_b, unexpected_in_b
    - mismatches on LicenseNo/Model for matched keys
    """
    # Keys: prefer UDID+SerialNo if SerialNo present else UDID+LotNO+Model+CustomerID+date
    def key_row(df: pd.DataFrame) -> pd.Series:
        serial = df["SerialNo"].fillna("").astype(str)
        lot = df["LotNO"].fillna("").astype(str)
        udid = df["UDID"].fillna("").astype(str)
        model = df["Model"].fillna("").astype(str)
        cust = df["CustomerID"].fillna("").astype(str)
        date = pd.to_datetime(df["DeliverDate"], errors="coerce").dt.strftime("%Y-%m-%d").fillna("")
        # if serial exists use it, else lot
        return udid + "|" + (serial.where(serial != "", lot)) + "|" + model + "|" + cust + "|" + date

    a = a.copy()
    b = b.copy()
    a["_k"] = key_row(a)
    b["_k"] = key_row(b)

    set_a = set(a["_k"].tolist())
    set_b = set(b["_k"].tolist())

    if match_mode == "exact" or fuzz is None:
        matched_keys = list(set_a & set_b)
        missing_in_b = sorted(list(set_a - set_b))
        unexpected_in_b = sorted(list(set_b - set_a))
    else:
        # fuzzy matching on keys (expensive; keep small)
        a_keys = list(set_a)
        b_keys = list(set_b)
        matched_keys = []
        used_b = set()
        for ak in a_keys:
            best = None
            best_score = -1
            for bk in b_keys:
                if bk in used_b:
                    continue
                score = fuzz.ratio(ak, bk)
                if score > best_score:
                    best_score = score
                    best = bk
            if best is not None and best_score >= fuzzy_threshold:
                matched_keys.append((ak, best, best_score))
                used_b.add(best)

        matched_a = {ak for ak,_,_ in matched_keys}
        matched_b = {bk for _,bk,_ in matched_keys}
        missing_in_b = sorted(list(set_a - matched_a))
        unexpected_in_b = sorted(list(set_b - matched_b))

    # Build matched frames
    if match_mode == "exact" or fuzz is None:
        ma = a[a["_k"].isin(matched_keys)]
        mb = b[b["_k"].isin(matched_keys)]
        # align by key
        ma = ma.sort_values("_k")
        mb = mb.sort_values("_k")
        joined = ma.merge(mb, on="_k", suffixes=("_A","_B"))
    else:
        pairs = pd.DataFrame(matched_keys, columns=["_k_A","_k_B","score"])
        ma = a.merge(pairs, left_on="_k", right_on="_k_A", how="inner")
        mb = b.merge(pairs, left_on="_k", right_on="_k_B", how="inner")
        joined = ma.merge(mb, on=["_k_A","_k_B","score"], suffixes=("_A","_B"))

    # mismatch checks (for matched)
    mismatch = pd.DataFrame()
    if not joined.empty:
        # pick columns robustly
        def pick(col):
            return [c for c in joined.columns if c.endswith(col)]
        # license mismatch
        licA = joined["LicenseNo_A"] if "LicenseNo_A" in joined.columns else joined[pick("LicenseNo_A")[0]]
        licB = joined["LicenseNo_B"] if "LicenseNo_B" in joined.columns else joined[pick("LicenseNo_B")[0]]
        modA = joined["Model_A"] if "Model_A" in joined.columns else joined[pick("Model_A")[0]]
        modB = joined["Model_B"] if "Model_B" in joined.columns else joined[pick("Model_B")[0]]
        mismatch = joined[(licA != licB) | (modA != modB)].copy()

    # monthly aggregates (gap chart)
    def month_agg(df: pd.DataFrame) -> pd.DataFrame:
        x = df.copy()
        x["month"] = pd.to_datetime(x["DeliverDate"], errors="coerce").dt.to_period("M").astype(str)
        g = x.groupby("month", as_index=False)["Number"].sum()
        return g

    agg_a = month_agg(a)
    agg_b = month_agg(b)

    return dict(
        agg_a=agg_a,
        agg_b=agg_b,
        missing_in_b=missing_in_b,
        unexpected_in_b=unexpected_in_b,
        mismatch_rows=mismatch,
        key_mode="fuzzy" if (match_mode != "exact" and fuzz is not None) else "exact",
    )


def plot_gap_bar(agg_a: pd.DataFrame, agg_b: pd.DataFrame, tokens: Dict[str, str]) -> go.Figure:
    m = pd.merge(agg_a, agg_b, on="month", how="outer", suffixes=("_A","_B")).fillna(0)
    fig = go.Figure()
    fig.add_trace(go.Bar(x=m["month"], y=m["Number_A"], name="Shipped (A)", marker_color=tokens["accent"], opacity=0.65))
    fig.add_trace(go.Bar(x=m["month"], y=m["Number_B"], name="Received (B)", marker_color=tokens["coral"], opacity=0.55))
    fig.update_layout(
        barmode="group",
        title="The Gap: Units Shipped vs Received (by month)",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=tokens["text"]), height=380
    )
    return fig


def plot_venn_like(missing_count: int, unexpected_count: int, tokens: Dict[str, str]) -> go.Figure:
    # Plotly "Venn-like" with shapes (no external dependency)
    fig = go.Figure()
    fig.add_shape(type="circle", xref="x", yref="y", x0=0.1, y0=0.2, x1=0.6, y1=0.8,
                  line_color=tokens["accent"], fillcolor=tokens["glow"])
    fig.add_shape(type="circle", xref="x", yref="y", x0=0.4, y0=0.2, x1=0.9, y1=0.8,
                  line_color=tokens["coral"], fillcolor="rgba(255,111,97,0.22)")
    fig.add_annotation(x=0.3, y=0.5, text=f"A only<br><b>{missing_count}</b>", showarrow=False, font=dict(color=tokens["text"], size=14))
    fig.add_annotation(x=0.7, y=0.5, text=f"B only<br><b>{unexpected_count}</b>", showarrow=False, font=dict(color=tokens["text"], size=14))
    fig.add_annotation(x=0.5, y=0.5, text="Overlap<br><b>matched</b>", showarrow=False, font=dict(color=tokens["muted"], size=12))
    fig.update_xaxes(visible=False, range=[0,1])
    fig.update_yaxes(visible=False, range=[0,1])
    fig.update_layout(
        title="Missing Serial/Lot Venn Diagram (A vs B)",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=tokens["text"]),
        height=320,
        margin=dict(l=10,r=10,t=60,b=10)
    )
    return fig


def plot_discrepancy_scatter(a: pd.DataFrame, b: pd.DataFrame, tokens: Dict[str, str]) -> go.Figure:
    # Create a simplistic scatter based on month aggregates differences
    x = a.copy()
    y = b.copy()
    x["month"] = pd.to_datetime(x["DeliverDate"], errors="coerce").dt.to_period("M").astype(str)
    y["month"] = pd.to_datetime(y["DeliverDate"], errors="coerce").dt.to_period("M").astype(str)
    gx = x.groupby("month", as_index=False)["Number"].sum().rename(columns={"Number":"A"})
    gy = y.groupby("month", as_index=False)["Number"].sum().rename(columns={"Number":"B"})
    m = pd.merge(gx, gy, on="month", how="outer").fillna(0)
    m["qty_diff"] = m["A"] - m["B"]
    # Use pseudo time diff = 0 baseline (placeholder), still useful visually
    m["time_diff_days"] = 0
    fig = px.scatter(m, x="time_diff_days", y="qty_diff", text="month",
                     title="Discrepancy Scatter: Time Difference vs Quantity Difference (proxy)")
    fig.update_traces(marker=dict(color=tokens["accent"], size=12, line=dict(width=1, color=tokens["border"])))
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color=tokens["text"]), height=360)
    fig.add_hline(y=0, line_dash="dot", line_color=tokens["muted"])
    fig.add_vline(x=0, line_dash="dot", line_color=tokens["muted"])
    return fig


def plot_license_mismatch_matrix(mismatch_rows: pd.DataFrame, tokens: Dict[str, str]) -> go.Figure:
    if mismatch_rows is None or mismatch_rows.empty:
        fig = go.Figure()
        fig.add_annotation(text="No mismatches detected (or no matched keys).", showarrow=False)
        fig.update_layout(title="License Mismatch Matrix", paper_bgcolor="rgba(0,0,0,0)", font=dict(color=tokens["text"]), height=260)
        return fig

    # Count (LicenseNo_A vs LicenseNo_B)
    if "LicenseNo_A" not in mismatch_rows.columns or "LicenseNo_B" not in mismatch_rows.columns:
        fig = go.Figure()
        fig.add_annotation(text="Mismatch rows present, but required columns are missing.", showarrow=False)
        fig.update_layout(title="License Mismatch Matrix", paper_bgcolor="rgba(0,0,0,0)", font=dict(color=tokens["text"]), height=260)
        return fig

    g = mismatch_rows.groupby(["LicenseNo_A","LicenseNo_B"], as_index=False).size()
    pivot = g.pivot(index="LicenseNo_A", columns="LicenseNo_B", values="size").fillna(0)
    fig = go.Figure(data=go.Heatmap(z=pivot.values, x=pivot.columns, y=pivot.index, colorscale="Magma"))
    fig.update_layout(
        title="License Mismatch Matrix (A vs B)",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=tokens["text"]),
        height=420
    )
    return fig


def plot_waterfall_reconciliation(a_total: int, missing: int, unexpected: int, b_total: int, tokens: Dict[str, str]) -> go.Figure:
    fig = go.Figure(go.Waterfall(
        name="Reconciliation",
        orientation="v",
        measure=["absolute", "relative", "relative", "absolute"],
        x=["Starting (A)", "Minus Missing", "Plus Unexpected", "Ending (B)"],
        textposition="outside",
        y=[a_total, -missing, unexpected, b_total],
        connector={"line": {"color": tokens["muted"]}},
        increasing={"marker": {"color": tokens["accent"]}},
        decreasing={"marker": {"color": "#FF3B30"}},
        totals={"marker": {"color": tokens["coral"]}},
    ))
    fig.update_layout(
        title="Waterfall Reconciliation: A → Missing/Unexpected → B",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=tokens["text"]), height=380
    )
    return fig


# =========================
# PDF helpers
# =========================

def parse_pages_spec(spec: str, max_pages: int) -> List[int]:
    spec = (spec or "").strip()
    if not spec:
        return list(range(1, max_pages+1))
    pages: List[int] = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            try:
                start, end = int(a), int(b)
                for p in range(start, end+1):
                    if 1 <= p <= max_pages:
                        pages.append(p)
            except Exception:
                continue
        else:
            try:
                p = int(part)
                if 1 <= p <= max_pages:
                    pages.append(p)
            except Exception:
                continue
    pages = sorted(list(dict.fromkeys(pages)))
    return pages


def pdf_preview_iframe(pdf_bytes: bytes, height: int = 520) -> str:
    b64 = base64.b64encode(pdf_bytes).decode("utf-8")
    return f"""
    <iframe
      src="data:application/pdf;base64,{b64}"
      width="100%"
      height="{height}"
      style="border: 1px solid rgba(120,120,120,0.25); border-radius: 14px;"
    ></iframe>
    """


def extract_pdf_text(pdf_bytes: bytes, pages: List[int]) -> str:
    if PdfReader is None:
        return "[PDF disabled] pypdf not installed."
    try:
        reader = PdfReader(io.BytesIO(pdf_bytes))
        out = []
        for p in pages:
            if 1 <= p <= len(reader.pages):
                out.append(reader.pages[p-1].extract_text() or "")
        return "\n\n".join(out).strip()
    except Exception as e:
        return f"[PDF extract error] {e}"


def trim_pdf_first_page(pdf_bytes: bytes) -> bytes:
    if PdfReader is None or PdfWriter is None:
        return pdf_bytes
    reader = PdfReader(io.BytesIO(pdf_bytes))
    writer = PdfWriter()
    if len(reader.pages) > 0:
        writer.add_page(reader.pages[0])
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


# =========================
# WOW CSS
# =========================

def inject_css(tokens: Dict[str, str]):
    css = f"""
    <style>
      /* App background */
      .stApp {{
        background: radial-gradient(1200px 800px at 10% 10%, {tokens['glow']}, transparent 55%),
                    radial-gradient(1200px 800px at 90% 10%, rgba(255,111,97,0.18), transparent 55%),
                    radial-gradient(1200px 800px at 50% 90%, rgba(90,90,255,0.12), transparent 60%),
                    {tokens['bg']};
        color: {tokens['text']};
      }}

      /* Sidebar */
      section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, {tokens['panel']}, rgba(0,0,0,0));
        border-right: 1px solid {tokens['border']};
      }}

      /* Glass panels (use containers) */
      .rcc-glass {{
        background: {tokens['panel']};
        border: 1px solid {tokens['border']};
        border-radius: 18px;
        padding: 14px 16px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.12);
        backdrop-filter: blur(10px);
      }}

      .rcc-strip {{
        background: linear-gradient(90deg, {tokens['panel']}, rgba(0,0,0,0));
        border: 1px solid {tokens['border']};
        border-radius: 18px;
        padding: 10px 14px;
        margin: 8px 0 14px 0;
        box-shadow: 0 12px 32px rgba(0,0,0,0.12);
        backdrop-filter: blur(10px);
      }}

      .rcc-dot {{
        display:inline-block; width:10px; height:10px; border-radius: 999px;
        margin-right: 8px; box-shadow: 0 0 18px {tokens['glow']};
      }}
      .rcc-green {{ background: #2AD66B; }}
      .rcc-red {{ background: #FF3B30; }}
      .rcc-amber {{ background: #FFB000; }}

      /* Button polish */
      button[kind="primary"] {{
        border-radius: 14px !important;
      }}
      button {{
        border-radius: 12px !important;
      }}

      /* Markdown highlights */
      span[style*="color:coral"] {{
        color: {tokens['coral']} !important;
        font-weight: 700;
      }}

      /* Dataframe border */
      .stDataFrame {{
        border: 1px solid {tokens['border']};
        border-radius: 14px;
        overflow: hidden;
      }}

      /* Make headers slightly more premium */
      h1, h2, h3 {{
        letter-spacing: 0.2px;
      }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


# =========================
# Session init
# =========================

def init_session():
    if "lang" not in st.session_state:
        st.session_state.lang = "en"
    if "style" not in st.session_state:
        st.session_state.style = "Van Gogh"
    if "mode" not in st.session_state:
        st.session_state.mode = "dark" if os.environ.get("PREFER_DARK", "").lower() in ("1","true","yes") else "light"
    if "agent_state" not in st.session_state:
        st.session_state.agent_state = tr("idle")
    if "token_used" not in st.session_state:
        st.session_state.token_used = 0
    if "last_data_ts" not in st.session_state:
        st.session_state.last_data_ts = None
    if "df_a" not in st.session_state:
        st.session_state.df_a = pd.DataFrame(columns=CANONICAL_COLS)
    if "df_b" not in st.session_state:
        st.session_state.df_b = pd.DataFrame(columns=CANONICAL_COLS)
    if "doc_markdown" not in st.session_state:
        st.session_state.doc_markdown = ""
    if "chain_input" not in st.session_state:
        st.session_state.chain_input = ""
    if "chain_output" not in st.session_state:
        st.session_state.chain_output = ""
    if "chain_history" not in st.session_state:
        st.session_state.chain_history = []  # list of dict steps
    if "default_model" not in st.session_state:
        st.session_state.default_model = "gpt-4o-mini"
    if "temperature" not in st.session_state:
        st.session_state.temperature = 0.2
    if "max_tokens" not in st.session_state:
        st.session_state.max_tokens = 12000


# =========================
# UI: Status Strip
# =========================

def api_heartbeat_status() -> Tuple[str, Dict[str, bool]]:
    # Green if at least one provider key exists (env or session)
    providers = ["openai", "gemini", "anthropic", "xai"]
    present = {p: bool(resolve_api_key(p)) for p in providers}
    if any(present.values()):
        return "green", present
    return "red", present


def render_status_strip(tokens: Dict[str, str]):
    hb_color, present = api_heartbeat_status()
    hb_dot = "rcc-green" if hb_color == "green" else "rcc-red"

    state = st.session_state.get("agent_state", tr("idle"))
    freshness = st.session_state.get("last_data_ts")
    freshness_str = freshness.strftime("%Y-%m-%d %H:%M:%S") if freshness else "—"
    token_used = st.session_state.get("token_used", 0)

    detail = []
    for p, ok in present.items():
        detail.append(f"{p}:{'OK' if ok else '—'}")
    detail_str = "  ".join(detail)

    st.markdown(
        f"""
        <div class="rcc-strip">
          <div style="display:flex; gap:18px; align-items:center; flex-wrap:wrap;">
            <div style="min-width:220px;">
              <span class="rcc-dot {hb_dot}"></span>
              <b>{tr('api_heartbeat')}</b>
              <span style="color:{tokens['muted']}; margin-left:10px;">{detail_str}</span>
            </div>
            <div><b>{tr('agent_state')}:</b> <span style="color:{tokens['accent']};">{state}</span></div>
            <div><b>{tr('data_freshness')}:</b> <span style="color:{tokens['muted']};">{freshness_str}</span></div>
            <div><b>{tr('token_usage')}:</b> <span style="color:{tokens['muted']};">{token_used}</span></div>
          </div>
        </div>
        """,
        unsafe_allow_html=True
    )


# =========================
# Agents loading
# =========================

@dataclass
class Agent:
    id: str
    name: str
    description: str
    provider: str
    model: str
    input_schema: Dict[str, Any]
    prompt_template: str


def load_agents() -> List[Agent]:
    txt = read_text_file(AGENTS_PATH, DEFAULT_AGENTS_YAML)
    if yaml is None:
        # minimal fallback
        return [Agent(
            id="fallback",
            name="Fallback Agent",
            description="pyyaml not installed; using fallback.",
            provider="openai",
            model="gpt-4o-mini",
            input_schema={"type":"text"},
            prompt_template="You are a helpful assistant.\n\n{{input}}"
        )]
    try:
        obj = safe_load_yaml(txt) or {}
        agents_obj = obj.get("agents", [])
        agents: List[Agent] = []
        for a in agents_obj:
            agents.append(Agent(
                id=str(a.get("id","")).strip(),
                name=str(a.get("name","")).strip(),
                description=str(a.get("description","") or ""),
                provider=str(a.get("provider","openai")).strip(),
                model=str(a.get("model","gpt-4o-mini")).strip(),
                input_schema=a.get("input_schema") or {"type":"text"},
                prompt_template=str(a.get("prompt_template","")).strip(),
            ))
        return [x for x in agents if x.id]
    except Exception:
        return []


def render_jinja_like(template: str, **kwargs) -> str:
    # Minimal {{var}} replacement (no full jinja dependency)
    out = template
    for k, v in kwargs.items():
        out = out.replace("{{"+k+"}}", str(v))
    return out


# =========================
# Sidebar: Global controls
# =========================

def sidebar_global_controls():
    st.sidebar.markdown(f"## {tr('nav')}")
    page = st.sidebar.radio(
        label="",
        options=[tr("module_a"), tr("module_b"), tr("module_c"), tr("brains")],
        index=0,
        key="page_choice"
    )

    st.sidebar.markdown("---")
    st.sidebar.markdown(f"## {tr('theme')}")

    c1, c2 = st.sidebar.columns([1, 1])
    with c1:
        st.session_state.mode = st.selectbox(tr("mode"), [tr("light"), tr("dark")],
                                             index=0 if st.session_state.mode == "light" else 1)
        # normalize back to internal
        st.session_state.mode = "light" if st.session_state.mode == tr("light") else "dark"
    with c2:
        st.session_state.lang = st.selectbox(tr("language"), ["en", "zh"], index=0 if st.session_state.lang == "en" else 1,
                                             format_func=lambda x: "English" if x == "en" else "繁體中文")

    st.session_state.style = st.sidebar.selectbox(tr("style"), PAINTER_STYLES, index=PAINTER_STYLES.index(st.session_state.style))

    if st.sidebar.button(tr("jackpot"), use_container_width=True):
        import random
        st.session_state.style = random.choice(PAINTER_STYLES)
        st.rerun()

    st.sidebar.markdown("---")
    st.sidebar.markdown(f"## {tr('config_hub')}")

    st.session_state.default_model = st.sidebar.selectbox(tr("default_model"), DEFAULT_MODELS,
                                                         index=DEFAULT_MODELS.index(st.session_state.default_model)
                                                         if st.session_state.default_model in DEFAULT_MODELS else 0)

    st.session_state.temperature = st.sidebar.slider(tr("temperature"), 0.0, 1.0, float(st.session_state.temperature), 0.05)
    st.session_state.max_tokens = st.sidebar.number_input(tr("max_tokens"), min_value=256, max_value=20000,
                                                          value=int(st.session_state.max_tokens), step=256)

    # API key inputs only if missing in env (and never show env value)
    st.sidebar.markdown(f"### {tr('api_keys')}")
    env_openai = bool(os.environ.get("OPENAI_API_KEY"))
    env_gemini = bool(os.environ.get("GEMINI_API_KEY"))
    env_anth = bool(os.environ.get("ANTHROPIC_API_KEY"))
    env_xai = bool(os.environ.get("XAI_API_KEY"))

    if not env_openai:
        st.session_state.openai_api_key = st.sidebar.text_input(tr("openai_key"), type="password")
    else:
        st.sidebar.caption("OpenAI key: loaded from environment (hidden).")

    if not env_gemini:
        st.session_state.gemini_api_key = st.sidebar.text_input(tr("gemini_key"), type="password")
    else:
        st.sidebar.caption("Gemini key: loaded from environment (hidden).")

    if not env_anth:
        st.session_state.anthropic_api_key = st.sidebar.text_input(tr("anthropic_key"), type="password")
    else:
        st.sidebar.caption("Anthropic key: loaded from environment (hidden).")

    if not env_xai:
        st.session_state.xai_api_key = st.sidebar.text_input(tr("xai_key"), type="password")
    else:
        st.sidebar.caption("Grok key: loaded from environment (hidden).")

    return page


# =========================
# Module A: Distribution Consistency Lab
# =========================

def render_filters(df_a: pd.DataFrame, df_b: pd.DataFrame) -> Dict[str, List[str]]:
    # Apply same filters to both datasets
    st.markdown(f"### {tr('filters')}")
    cols = ["SupplierID", "Category", "LicenseNo", "Model", "LotNO", "SerialNo", "CustomerID", "TimeZone"]

    # Build options from union
    options = {}
    for c in cols:
        union = sorted(set(df_a[c].unique().tolist()) | set(df_b[c].unique().tolist()))
        union = [u for u in union if u != ""]
        options[c] = union

    selected = {}
    grid = st.columns(4)
    for i, c in enumerate(cols):
        with grid[i % 4]:
            selected[c] = st.multiselect(c, options[c], default=[])

    return selected


def apply_filters(df: pd.DataFrame, selected: Dict[str, List[str]]) -> pd.DataFrame:
    x = df.copy()
    for c, vals in selected.items():
        if vals:
            x = x[x[c].isin(vals)]
    return x


def module_a(tokens: Dict[str, str], agents: List[Agent]):
    st.markdown(f"## {tr('module_a')}")
    st.markdown(f"<div class='rcc-glass'>{tr('tagline')}</div>", unsafe_allow_html=True)
    st.write("")

    top = st.columns([1.3, 1.3, 1])
    with top[0]:
        st.markdown(f"### {tr('dataset_a')}")
        up_a = st.file_uploader(f"{tr('upload')} (A)", type=["csv","xlsx","json"], key="upload_a")
        paste_a = st.text_area(f"{tr('paste')} (A) CSV/JSON", height=120, key="paste_a")
    with top[1]:
        st.markdown(f"### {tr('dataset_b')}")
        up_b = st.file_uploader(f"{tr('upload')} (B)", type=["csv","xlsx","json"], key="upload_b")
        paste_b = st.text_area(f"{tr('paste')} (B) CSV/JSON", height=120, key="paste_b")
    with top[2]:
        st.markdown("### Defaults")
        if st.button(tr("load_default"), use_container_width=True):
            a, b = load_default_datasets()
            st.session_state.df_a = a
            st.session_state.df_b = b
            st.session_state.last_data_ts = datetime.now()
            st.rerun()

    # Load data from upload/paste
    if up_a is not None:
        st.session_state.df_a = load_uploaded_file(up_a)
        st.session_state.last_data_ts = datetime.now()
    elif paste_a.strip():
        st.session_state.df_a = parse_user_table(paste_a)
        st.session_state.last_data_ts = datetime.now()

    if up_b is not None:
        st.session_state.df_b = load_uploaded_file(up_b)
        st.session_state.last_data_ts = datetime.now()
    elif paste_b.strip():
        st.session_state.df_b = parse_user_table(paste_b)
        st.session_state.last_data_ts = datetime.now()

    df_a = st.session_state.df_a
    df_b = st.session_state.df_b

    # Preview
    prev = st.columns(2)
    with prev[0]:
        st.markdown("#### Preview A")
        st.dataframe(df_a.head(50), use_container_width=True)
    with prev[1]:
        st.markdown("#### Preview B")
        st.dataframe(df_b.head(50), use_container_width=True)

    # Filters
    selected = render_filters(df_a, df_b)
    fa = apply_filters(df_a, selected)
    fb = apply_filters(df_b, selected)

    st.markdown("---")
    st.markdown(f"### {tr('visuals')}")

    tabs = st.tabs([
        "A: 6 WOW Graphs",
        "Audit: 5 Graphs",
        tr("summary"),
    ])

    with tabs[0]:
        c = st.columns(2)
        with c[0]:
            st.plotly_chart(plot_sankey(fa, tokens), use_container_width=True)
        with c[1]:
            st.plotly_chart(plot_temporal_pulse(fa, tokens), use_container_width=True)

        c = st.columns(2)
        with c[0]:
            st.plotly_chart(plot_mosaic_heatmap(fa, tokens), use_container_width=True)
        with c[1]:
            st.plotly_chart(plot_treemap(fa, tokens), use_container_width=True)

        c = st.columns(2)
        with c[0]:
            st.plotly_chart(plot_timezone_map(fa, tokens), use_container_width=True)
        with c[1]:
            pareto_by = st.selectbox("Pareto by", ["CustomerID", "Model"], index=0, key="pareto_by")
            st.plotly_chart(plot_pareto(fa, pareto_by, tokens), use_container_width=True)

    with tabs[1]:
        col = st.columns([1, 1, 1.2])
        with col[0]:
            match_mode = st.radio(tr("run_check"), [tr("exact_match"), tr("fuzzy_match")], index=0, key="match_mode_ui")
            match_mode_norm = "exact" if match_mode == tr("exact_match") else "fuzzy"
        with col[1]:
            thr = st.slider(tr("fuzzy_threshold"), 70, 99, 92, 1, disabled=(match_mode_norm == "exact"))
        with col[2]:
            run = st.button(tr("run_check"), type="primary", use_container_width=True)

        if run:
            st.session_state.agent_state = tr("verifying")
            rec = reconcile_datasets(fa, fb, match_mode=match_mode_norm, fuzzy_threshold=thr)
            st.session_state.agent_state = tr("idle")

            # Audit charts
            m1 = st.columns(2)
            with m1[0]:
                st.plotly_chart(plot_gap_bar(rec["agg_a"], rec["agg_b"], tokens), use_container_width=True)
            with m1[1]:
                st.plotly_chart(plot_venn_like(len(rec["missing_in_b"]), len(rec["unexpected_in_b"]), tokens), use_container_width=True)

            m2 = st.columns(2)
            with m2[0]:
                st.plotly_chart(plot_discrepancy_scatter(fa, fb, tokens), use_container_width=True)
            with m2[1]:
                st.plotly_chart(plot_license_mismatch_matrix(rec["mismatch_rows"], tokens), use_container_width=True)

            a_total = int(fa["Number"].sum())
            b_total = int(fb["Number"].sum())
            missing = len(rec["missing_in_b"])
            unexpected = len(rec["unexpected_in_b"])
            st.plotly_chart(plot_waterfall_reconciliation(a_total, missing, unexpected, b_total, tokens), use_container_width=True)

            # Exception tables
            ex = st.columns(2)
            with ex[0]:
                st.markdown("#### Missing in B (A only keys)")
                st.code("\n".join(rec["missing_in_b"][:200]) or "—")
            with ex[1]:
                st.markdown("#### Unexpected in B (B only keys)")
                st.code("\n".join(rec["unexpected_in_b"][:200]) or "—")

            if rec["mismatch_rows"] is not None and not rec["mismatch_rows"].empty:
                st.markdown("#### Attribute mismatch rows (sample)")
                st.dataframe(rec["mismatch_rows"].head(50), use_container_width=True)

            st.session_state["last_reconcile"] = rec

    with tabs[2]:
        st.markdown("#### AI Summaries (optional)")
        a_agent = next((x for x in agents if x.id == "distribution_storyteller"), None)
        d_agent = next((x for x in agents if x.id == "discrepancy_reporter"), None)

        c = st.columns(2)
        with c[0]:
            if st.button("Generate Distribution Summary", use_container_width=True):
                st.session_state.agent_state = tr("generating")
                skill = read_text_file(SKILL_PATH, DEFAULT_SKILL_MD)
                prompt = render_jinja_like(
                    a_agent.prompt_template if a_agent else "Summarize the dataset:\n\n{{input}}",
                    input=fa.head(500).to_csv(index=False)
                )
                out = llm_generate(
                    provider=(a_agent.provider if a_agent else "openai"),
                    model=(a_agent.model if a_agent else st.session_state.default_model),
                    system_skill=skill,
                    prompt=prompt,
                    max_tokens=int(st.session_state.max_tokens),
                    temperature=float(st.session_state.temperature),
                )
                st.session_state.token_used += estimate_tokens(prompt) + estimate_tokens(out)
                st.session_state.agent_state = tr("idle")
                st.session_state["dist_summary"] = out

        with c[1]:
            if st.button("Generate Discrepancy Report", use_container_width=True):
                st.session_state.agent_state = tr("generating")
                skill = read_text_file(SKILL_PATH, DEFAULT_SKILL_MD)
                rec = st.session_state.get("last_reconcile")
                if rec is None:
                    base = "No reconciliation results yet. Please run consistency check first."
                    st.warning(base)
                else:
                    payload = {
                        "A_monthly": rec["agg_a"].to_dict(orient="records"),
                        "B_monthly": rec["agg_b"].to_dict(orient="records"),
                        "missing_in_b_keys": rec["missing_in_b"][:200],
                        "unexpected_in_b_keys": rec["unexpected_in_b"][:200],
                        "mismatch_rows_sample": (rec["mismatch_rows"].head(30).to_dict(orient="records")
                                                 if rec["mismatch_rows"] is not None else []),
                    }
                    prompt = render_jinja_like(
                        d_agent.prompt_template if d_agent else "Write a discrepancy report:\n\n{{input}}",
                        input=json.dumps(payload, ensure_ascii=False, indent=2)
                    )
                    out = llm_generate(
                        provider=(d_agent.provider if d_agent else "anthropic"),
                        model=(d_agent.model if d_agent else "claude-3-5-sonnet-latest"),
                        system_skill=skill,
                        prompt=prompt,
                        max_tokens=int(st.session_state.max_tokens),
                        temperature=float(st.session_state.temperature),
                    )
                    st.session_state.token_used += estimate_tokens(prompt) + estimate_tokens(out)
                    st.session_state["disc_report"] = out
                st.session_state.agent_state = tr("idle")

        dist_summary = st.session_state.get("dist_summary", "")
        disc_report = st.session_state.get("disc_report", "")
        if dist_summary:
            st.markdown("### Distribution Landscape Summary")
            st.markdown(dist_summary, unsafe_allow_html=True)
        if disc_report:
            st.markdown("### Discrepancy Report")
            st.markdown(disc_report, unsafe_allow_html=True)


# =========================
# Module B: Intelligent Document Factory
# =========================

def module_b(tokens: Dict[str, str], agents: List[Agent]):
    st.markdown(f"## {tr('module_b')}")
    st.markdown(f"<div class='rcc-glass'>{tr('tagline')}</div>", unsafe_allow_html=True)
    st.write("")

    tabs = st.tabs([tr("doc_input"), tr("editor"), tr("agent_chain")])

    with tabs[0]:
        st.markdown(f"### {tr('text_md')}")
        text = st.text_area(tr("text_md"), height=220, value=st.session_state.doc_markdown, key="doc_text_area")
        st.session_state.doc_markdown = text

        st.markdown("---")
        st.markdown(f"### {tr('pdf_upload')}")
        pdf = st.file_uploader(tr("pdf_upload"), type=["pdf"], key="pdf_upload_b")
        if pdf is not None:
            pdf_bytes = pdf.read()
            st.markdown(pdf_preview_iframe(pdf_bytes), unsafe_allow_html=True)

            if PdfReader is None:
                st.error("pypdf is not installed; PDF extraction is disabled.")
            else:
                reader = PdfReader(io.BytesIO(pdf_bytes))
                max_pages = len(reader.pages)
                pages_spec = st.text_input(tr("pages"), value="1", key="pages_spec_b")
                pages = parse_pages_spec(pages_spec, max_pages)
                st.caption(f"Selected pages: {pages} / total {max_pages}")

                if st.button(tr("extract"), type="primary"):
                    st.session_state.agent_state = tr("verifying")
                    raw_text = extract_pdf_text(pdf_bytes, pages)
                    st.session_state.agent_state = tr("idle")

                    # Optionally transform OCR->structured markdown with agent (even though it's text extraction)
                    a = next((x for x in agents if x.id == "ocr_to_structured_md"), None)
                    skill = read_text_file(SKILL_PATH, DEFAULT_SKILL_MD)
                    prompt = render_jinja_like(
                        a.prompt_template if a else "Convert to markdown:\n\n{{input}}",
                        input=raw_text[:20000]
                    )
                    st.session_state.agent_state = tr("generating")
                    out = llm_generate(
                        provider=(a.provider if a else "gemini"),
                        model=(a.model if a else "gemini-2.5-flash-lite"),
                        system_skill=skill,
                        prompt=prompt,
                        max_tokens=int(st.session_state.max_tokens),
                        temperature=float(st.session_state.temperature),
                    )
                    st.session_state.token_used += estimate_tokens(prompt) + estimate_tokens(out)
                    st.session_state.agent_state = tr("idle")
                    st.session_state.doc_markdown = out or raw_text
                    st.rerun()

    with tabs[1]:
        st.markdown(f"### {tr('editor')}")
        col = st.columns(2)
        with col[0]:
            md_raw = st.text_area(tr("raw"), height=520, value=st.session_state.doc_markdown, key="md_raw_editor")
            st.session_state.doc_markdown = md_raw
        with col[1]:
            st.markdown(f"#### {tr('rendered')}")
            st.markdown(st.session_state.doc_markdown or "—", unsafe_allow_html=True)

    with tabs[2]:
        st.markdown(f"### {tr('agent_chain')}")
        st.caption("Run agents step-by-step; edit each output as the next input. Prompt/model/max_tokens are editable per step.")

        agent_map = {a.name: a for a in agents}
        agent_names = list(agent_map.keys()) if agent_map else ["(no agents loaded)"]

        c0 = st.columns([1.2, 1.2, 1])
        with c0[0]:
            agent_name = st.selectbox(tr("select_agent"), agent_names, key="chain_agent")
        with c0[1]:
            model = st.selectbox("Model (this step)", DEFAULT_MODELS, index=DEFAULT_MODELS.index(st.session_state.default_model)
                                 if st.session_state.default_model in DEFAULT_MODELS else 0, key="chain_model")
        with c0[2]:
            provider = "openai"
            if agent_name in agent_map:
                provider = agent_map[agent_name].provider
            provider = st.selectbox("Provider (this step)", ["openai","gemini","anthropic","xai"], index=["openai","gemini","anthropic","xai"].index(provider), key="chain_provider")

        st.session_state.chain_input = st.text_area("Input to this step", height=160,
                                                    value=(st.session_state.chain_input or st.session_state.doc_markdown),
                                                    key="chain_input_area")

        # Load editable base skill + agent template
        skill_default = read_text_file(SKILL_PATH, DEFAULT_SKILL_MD)
        agent = agent_map.get(agent_name)
        prompt_template = agent.prompt_template if agent else "{{input}}"

        exp = st.expander("Prompt & System Skill (editable)", expanded=True)
        with exp:
            system_skill = st.text_area("System SKILL.md (this step)", height=160, value=skill_default, key="chain_skill")
            prompt = st.text_area(tr("prompt"), height=180,
                                  value=render_jinja_like(prompt_template, input=st.session_state.chain_input),
                                  key="chain_prompt")

            pcols = st.columns(2)
            with pcols[0]:
                temp = st.slider(tr("temperature"), 0.0, 1.0, float(st.session_state.temperature), 0.05, key="chain_temp")
            with pcols[1]:
                max_t = st.number_input(tr("max_tokens"), min_value=256, max_value=20000,
                                        value=int(st.session_state.max_tokens), step=256, key="chain_max_tokens")

        if st.button(tr("execute_step"), type="primary", use_container_width=True):
            st.session_state.agent_state = tr("reasoning")
            time.sleep(0.15)
            st.session_state.agent_state = tr("generating")
            out = llm_generate(provider=provider, model=model, system_skill=system_skill,
                               prompt=prompt, max_tokens=int(max_t), temperature=float(temp))
            st.session_state.token_used += estimate_tokens(prompt) + estimate_tokens(out)
            st.session_state.agent_state = tr("idle")

            st.session_state.chain_output = out
            st.session_state.chain_history.append({
                "ts": datetime.now().isoformat(timespec="seconds"),
                "agent": agent_name,
                "provider": provider,
                "model": model,
                "max_tokens": int(max_t),
                "temperature": float(temp),
                "prompt": prompt,
                "input": st.session_state.chain_input,
                "output": out,
            })

        # Output + editable next input
        st.markdown(f"### {tr('output')}")
        out_tabs = st.tabs(["Markdown", "Text", tr("edit_for_next"), "History"])
        with out_tabs[0]:
            st.markdown(st.session_state.chain_output or "—", unsafe_allow_html=True)
        with out_tabs[1]:
            st.code(st.session_state.chain_output or "—")
        with out_tabs[2]:
            next_in = st.text_area(tr("edit_for_next"), height=220,
                                   value=(st.session_state.chain_output or st.session_state.chain_input),
                                   key="chain_next_input")
            c = st.columns(3)
            with c[0]:
                if st.button("Use as next step input"):
                    st.session_state.chain_input = next_in
                    st.rerun()
            with c[1]:
                if st.button("Copy into editor markdown"):
                    st.session_state.doc_markdown = next_in
                    st.rerun()
            with c[2]:
                if st.button("Clear chain"):
                    st.session_state.chain_history = []
                    st.session_state.chain_input = ""
                    st.session_state.chain_output = ""
                    st.rerun()
        with out_tabs[3]:
            hist = st.session_state.chain_history
            st.caption(f"Steps: {len(hist)}")
            for i, h in enumerate(hist[::-1][:15], start=1):
                with st.expander(f"{h['ts']} — {h['agent']} ({h['provider']}/{h['model']})", expanded=False):
                    st.markdown("**Prompt**")
                    st.code(h["prompt"][:4000])
                    st.markdown("**Output**")
                    st.code((h["output"] or "")[:8000])


# =========================
# Module C: Batch PDF Auto-Processor
# =========================

def module_c(tokens: Dict[str, str], agents: List[Agent]):
    st.markdown(f"## {tr('module_c')}")
    st.markdown(f"<div class='rcc-glass'>Batch pipeline: scan folder → trim 1st page → summarize → ToC → meta-agent.</div>", unsafe_allow_html=True)
    st.write("")

    if PdfReader is None:
        st.error("pypdf is not installed; batch PDF processing is disabled.")
        return

    work = st.text_input(tr("working_folder"), value=".", key="work_folder")
    scan = st.button(tr("scan_folder"), use_container_width=True)

    if scan:
        pdfs = []
        for root, _, files in os.walk(work):
            for fn in files:
                if fn.lower().endswith(".pdf"):
                    pdfs.append(os.path.join(root, fn))
        st.session_state["batch_pdfs"] = sorted(pdfs)
        st.session_state["batch_status"] = {p: "Pending" for p in st.session_state["batch_pdfs"]}
        st.session_state["batch_summaries"] = {}
        st.session_state["batch_toc"] = ""

    pdfs = st.session_state.get("batch_pdfs", [])
    status = st.session_state.get("batch_status", {})

    if pdfs:
        st.markdown("### Status Dashboard")
        df = pd.DataFrame([{"file": p, "status": status.get(p, "—")} for p in pdfs])
        st.dataframe(df, use_container_width=True, height=260)

        if st.button(tr("process_all"), type="primary"):
            # Use a fast model by default
            agent = next((x for x in agents if x.id == "ocr_to_structured_md"), None)
            skill = read_text_file(SKILL_PATH, DEFAULT_SKILL_MD)

            for p in pdfs:
                status[p] = "Processing"
                st.session_state["batch_status"] = status
                st.session_state.agent_state = tr("generating")
                st.rerun()

                try:
                    with open(p, "rb") as f:
                        pdf_bytes = f.read()
                    first = trim_pdf_first_page(pdf_bytes)
                    # extract text
                    txt = extract_pdf_text(first, [1])
                    # summarize using LLM
                    # Minimal standardized summary format
                    base_prompt = textwrap.dedent(f"""
                    Create a standardized first-page regulatory summary in Markdown:
                    - Title
                    - Date (if present)
                    - Key Entities (suppliers, regulators, device names/models)
                    - Abstract (5-8 bullets)
                    - Risk Flags (if any)
                    Highlight key entities in <span style="color:coral">coral</span>.

                    Content:
                    {txt[:18000]}
                    """).strip()

                    out = llm_generate(
                        provider=(agent.provider if agent else "gemini"),
                        model=(agent.model if agent else "gemini-2.5-flash-lite"),
                        system_skill=skill,
                        prompt=base_prompt,
                        max_tokens=min(int(st.session_state.max_tokens), 6000),
                        temperature=float(st.session_state.temperature),
                    )
                    st.session_state.token_used += estimate_tokens(base_prompt) + estimate_tokens(out)

                    md_path = p + "_summary.md"
                    write_text_file(md_path, out)

                    st.session_state["batch_summaries"][p] = out
                    status[p] = "Done"
                except Exception as e:
                    status[p] = f"Error: {e}"
                finally:
                    st.session_state["batch_status"] = status
                    st.session_state.agent_state = tr("idle")

            # Build ToC
            toc_lines = ["# Master Table of Contents (Auto-Generated)\n"]
            for p in pdfs:
                summ = st.session_state["batch_summaries"].get(p, "")
                title = re.search(r"^#\s+(.+)$", summ, re.M).group(1) if re.search(r"^#\s+(.+)$", summ, re.M) else os.path.basename(p)
                toc_lines.append(f"- **{os.path.basename(p)}** — {title}")
            toc = "\n".join(toc_lines).strip()
            st.session_state["batch_toc"] = toc
            write_text_file(os.path.join(work, "MASTER_TOC.md"), toc)
            st.rerun()

        st.markdown("---")
        st.markdown(f"### {tr('toc')}")
        toc = st.session_state.get("batch_toc", "")
        st.text_area("MASTER_TOC.md", value=toc, height=220)

        st.markdown("### Meta-Agent Execution")
        question = st.text_input("Question for Global Insight Agent", value="Summarize key themes and count device areas.", key="meta_q")
        if st.button("Run Global Insight Agent", use_container_width=True):
            agent = next((x for x in agents if x.id == "global_insight_agent"), None)
            skill = read_text_file(SKILL_PATH, DEFAULT_SKILL_MD)
            payload = f"{toc}\n\nUser question:\n{question}"
            prompt = render_jinja_like(agent.prompt_template if agent else "{{input}}", input=payload)
            st.session_state.agent_state = tr("generating")
            out = llm_generate(
                provider=(agent.provider if agent else "xai"),
                model=(agent.model if agent else "grok-3-mini"),
                system_skill=skill,
                prompt=prompt,
                max_tokens=int(st.session_state.max_tokens),
                temperature=float(st.session_state.temperature),
            )
            st.session_state.token_used += estimate_tokens(prompt) + estimate_tokens(out)
            st.session_state.agent_state = tr("idle")
            st.session_state["meta_out"] = out

        if st.session_state.get("meta_out"):
            st.markdown("#### Meta-Analysis Output")
            st.markdown(st.session_state["meta_out"], unsafe_allow_html=True)

    else:
        st.info("No PDFs scanned yet. Choose a working folder and click Scan.")


# =========================
# Brains: agents.yaml + SKILL.md management
# =========================

def brains_page(tokens: Dict[str, str]):
    st.markdown(f"## {tr('brains')}")
    st.markdown("<div class='rcc-glass'>Edit, download, upload, and standardize your agent and skill configurations.</div>", unsafe_allow_html=True)
    st.write("")

    tab = st.tabs(["agents.yaml", "SKILL.md"])

    with tab[0]:
        st.markdown("### agents.yaml")
        content = read_text_file(AGENTS_PATH, DEFAULT_AGENTS_YAML)
        edited = st.text_area("agents.yaml editor", value=content, height=420, key="agents_editor")

        c = st.columns(4)
        with c[0]:
            if st.button("Save agents.yaml", type="primary"):
                write_text_file(AGENTS_PATH, edited)
                st.success("Saved agents.yaml")
        with c[1]:
            std_btn = st.button(tr("standardize"))
        with c[2]:
            dl = edited.encode("utf-8")
            st.download_button(tr("download"), data=dl, file_name="agents.yaml", mime="text/yaml")
        with c[3]:
            up = st.file_uploader("Upload agents.yaml", type=["yaml","yml"], key="agents_upload")

        if std_btn:
            try:
                standardized, notes = standardize_agents_yaml(edited)
                st.session_state["agents_editor"] = standardized
                write_text_file(AGENTS_PATH, standardized)
                st.success("Standardized and saved agents.yaml")
                if notes:
                    st.caption("Notes:")
                    st.code("\n".join(notes))
                st.rerun()
            except Exception as e:
                st.error(str(e))

        if up is not None:
            raw = up.read().decode("utf-8", errors="replace")
            try:
                standardized, notes = standardize_agents_yaml(raw)
                st.session_state["agents_editor"] = standardized
                write_text_file(AGENTS_PATH, standardized)
                st.success("Uploaded, standardized, and saved agents.yaml")
                if notes:
                    st.caption("Notes:")
                    st.code("\n".join(notes))
                st.rerun()
            except Exception as e:
                st.error(str(e))

    with tab[1]:
        st.markdown("### SKILL.md")
        sk = read_text_file(SKILL_PATH, DEFAULT_SKILL_MD)
        sk_edit = st.text_area("SKILL.md editor", value=sk, height=420, key="skill_editor")

        c = st.columns(3)
        with c[0]:
            if st.button("Save SKILL.md", type="primary"):
                write_text_file(SKILL_PATH, sk_edit)
                st.success("Saved SKILL.md")
        with c[1]:
            st.download_button(tr("download"), data=sk_edit.encode("utf-8"), file_name="SKILL.md", mime="text/markdown")
        with c[2]:
            up2 = st.file_uploader("Upload SKILL.md", type=["md","txt"], key="skill_upload")

        if up2 is not None:
            raw = up2.read().decode("utf-8", errors="replace")
            write_text_file(SKILL_PATH, raw)
            st.session_state["skill_editor"] = raw
            st.success("Uploaded and saved SKILL.md")
            st.rerun()


# =========================
# Main
# =========================

def main():
    st.set_page_config(page_title="RCC — WOW UI", layout="wide")

    ensure_default_files()
    init_session()

    # Normalize display mode label translation (after language is set)
    # Sidebar selects language; we need to render it first
    page = sidebar_global_controls()

    # Apply theme
    style = st.session_state.style
    mode = st.session_state.mode
    tokens = THEME_TOKENS.get(style, THEME_TOKENS["Kandinsky"]).get(mode, THEME_TOKENS["Kandinsky"]["light"])
    inject_css(tokens)

    # Header
    st.markdown(f"# {tr('app_title')}")
    st.caption(tr("tagline"))
    render_status_strip(tokens)

    agents = load_agents()

    if page == tr("module_a"):
        module_a(tokens, agents)
    elif page == tr("module_b"):
        module_b(tokens, agents)
    elif page == tr("module_c"):
        module_c(tokens, agents)
    else:
        brains_page(tokens)


if __name__ == "__main__":
    main()

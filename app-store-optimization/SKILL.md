---
name: app-store-optimization
description: >-
  Complete App Store Optimization (ASO) toolkit for mobile applications on Apple App Store and Google Play Store. Provides automated Python tools and strategies for keyword research, metadata optimization (character limit compliance, keyword density), competitor reverse-engineering, ASO health scoring, review sentiment mining, A/B test planning, and pre-launch submission checklists. Activate when launching a mobile app, optimizing App Store or Play Store titles/descriptions, selecting keywords, or analyzing mobile competitor rankings.
---

# App Store Optimization (ASO) Skill for Antigravity IDE

A complete, production-grade ASO engineering and marketing toolkit designed for Google Antigravity IDE to maximize organic discoverability, keyword ranking, and conversion rates across the Apple App Store and Google Play Store.

---

## 1. Bundled Automation Tools & Scripts

This skill includes 8 zero-dependency Python tools ready to run directly via `run_command`:

| Tool | Primary Function | Command Example |
| :--- | :--- | :--- |
| [`metadata_optimizer.py`](./metadata_optimizer.py) | Optimizes titles, subtitles, and descriptions with strict character limit enforcement | `python ~/.gemini/config/skills/app-store-optimization/metadata_optimizer.py` |
| [`aso_scorer.py`](./aso_scorer.py) | Calculates a composite 0-100 ASO health score across metadata, ratings, and rankings | `python ~/.gemini/config/skills/app-store-optimization/aso_scorer.py sample_input.json` |
| [`keyword_analyzer.py`](./keyword_analyzer.py) | Evaluates search volume, difficulty, relevance, and long-tail keyword combinations | `python ~/.gemini/config/skills/app-store-optimization/keyword_analyzer.py` |
| [`competitor_analyzer.py`](./competitor_analyzer.py) | Reverse-engineers competitor keyword density and category positioning | `python ~/.gemini/config/skills/app-store-optimization/competitor_analyzer.py` |
| [`review_analyzer.py`](./review_analyzer.py) | Extracts sentiment, top bugs, and feature requests from user reviews | `python ~/.gemini/config/skills/app-store-optimization/review_analyzer.py` |
| [`ab_test_planner.py`](./ab_test_planner.py) | Designs statistically valid A/B tests for icons, screenshots, and metadata | `python ~/.gemini/config/skills/app-store-optimization/ab_test_planner.py` |
| [`launch_checklist.py`](./launch_checklist.py) | Generates pre-submission validation checklist for App Store Connect & Play Console | `python ~/.gemini/config/skills/app-store-optimization/launch_checklist.py` |
| [`localization_helper.py`](./localization_helper.py) | Localizes keywords and metadata for tier-1 international markets | `python ~/.gemini/config/skills/app-store-optimization/localization_helper.py` |

---

## 2. Store Requirements & Character Boundaries

```mermaid
graph TD
    A[App Store Listing] --> B[Apple App Store]
    A --> C[Google Play Store]
    
    B --> B1[Title: 30 chars]
    B --> B2[Subtitle: 30 chars]
    B --> B3[Keyword Field: 100 chars comma-separated]
    B --> B4[Description: 4,000 chars]
    
    C --> C1[Title: 50 chars]
    C --> C2[Short Description: 80 chars]
    C --> C3[Full Description: 4,000 chars with 2-3% keyword density]
```

> [!IMPORTANT]
> **Apple Keyword Field Optimization Rules:**
> - Strictly comma-separated **without spaces** (`task,todo,planner`).
> - Do not duplicate words already in your Title or Subtitle (Apple indexes them automatically).
> - Use singular forms only (Apple automatically indexes plural equivalents).

---

## 3. Antigravity ASO Optimization Workflow

Follow this procedure when advising or optimizing app store metadata in Antigravity IDE:

### Phase 1: Keyword Discovery & Intent Mapping
1. Identify high-intent, moderate-competition terms using [`keyword_analyzer.py`](./keyword_analyzer.py).
2. Group keywords into **Primary** (for Title/Subtitle), **Secondary** (for Apple Keyword Field / Google Short Desc), and **Long-tail** (for Full Description body).

### Phase 2: Metadata Generation & Strict Boundary Verification
1. Run [`metadata_optimizer.py`](./metadata_optimizer.py) to generate candidates.
2. Verify all field lengths do not exceed limits.

### Phase 3: Health Scoring & Gap Analysis
1. Run [`aso_scorer.py`](./aso_scorer.py) against proposed metadata.
2. Ensure overall ASO score exceeds 85/100 before deployment.

### Phase 4: Verification & Delivery
1. Present side-by-side Before/After tables with character counts.
2. Highlight strategic choices using `> [!TIP]` for search positioning or `> [!CAUTION]` for policy violation risks (e.g. using competitor trademarks in Apple keywords).

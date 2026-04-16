# Municipal GO Bond Credit Assessment Tool
### Illustrative Rating Framework · Riverton Case Study
**UChicago Harris Center for Municipal Finance | S&P Global Executive Demo | April 2026**

---

## Purpose

This tool provides a lightweight, demonstrable credit rating engine for U.S. municipal
general obligation bonds, built specifically around the *City of Riverton, Heartlandia*
teaching case. It is designed for a live executive demonstration with an S&P Global
Managing Director, showcasing how structured credit analysis can be expressed in a
transparent, digital-native format.

The tool does **not** replace analyst judgment — it makes the analytical logic explicit,
auditable, and interactive, complementing traditional rating workflows.

---

## Analytical Approach

The framework is inspired by (but does not copy) the R&O Global Ratings methodology
described in Part E of the Riverton case, which evaluates municipal GO bonds across
four analytical pillars:

| Pillar | Global Weight | Key Sub-factors |
|---|---|---|
| **Economy** | 30% | Market position & growth; wealth & income; employment diversity |
| **Management** | 20% | Financial management practices; long-term planning; budget flexibility |
| **Financial Performance** | 30% | Operating balance & reserves; revenue stability; cash & liquidity |
| **Debt & Contingent Liabilities** | 20% | Overall debt burden; debt service carrying charges; pension/OPEB |

Each sub-factor is scored 1–10 using explicit, rule-based scoring rubrics (documented
inline in `app.py`). Qualitative inputs (e.g., succession planning, servicing quality)
are converted to ordinal scores via structured assessment protocols with defined anchors.

**Scoring calibration:** The Riverton baseline inputs produce an illustrative composite
of ~7.82/10.00, mapping to an **AA** tier — consistent with the AA (Stable Outlook)
rating assigned by R&O Global Ratings on September 3, 2026 in the case study. This
validates the calibration against a known outcome.

**Three analytical scenarios are preloaded:**
- **Baseline:** FY 2025 actuals + pro forma post-$50M issuance → **AA**
- **Economic Stress:** Recession scenario (elevated unemployment, eroded reserves,
  weakened DS coverage) → **AA−** (consistent with R&O's stated downgrade conditions)
- **Upgrade Path:** Sustained surpluses, growing reserves, DS below 10% of revenue
  → **AA+** (consistent with R&O's stated upgrade conditions)

---

## How to Run

### Prerequisites
- Python 3.9 or higher
- pip

### Installation

```bash
# Navigate to the Riverton Case Study folder
cd "Riverton Case Study"

# Install dependencies
pip install -r requirements.txt

# Launch the app
streamlit run app.py
```

The app will open automatically in your browser at `http://localhost:8501`.

### For the Demo
1. Launch with `streamlit run app.py`
2. The app opens pre-loaded with Riverton baseline data
3. Use the **Scenario** radio button to switch between Baseline / Stress / Upgrade
4. Use the sidebar expanders to adjust individual inputs live
5. The radar chart, pillar cards, peer comparison, and narrative all update instantly

---

## Alignment with Traditional Rating Workflows

| Rating Agency Process | This Tool's Equivalent |
|---|---|
| Rating submission package (financials, demographics, debt analysis) | Sidebar inputs, pre-populated from case data |
| Analyst scoring of each factor | Rules-based sub-factor scoring engine (`score_economy()`, etc.) |
| Rating committee weighting | Transparent global pillar weights (30/20/30/20) |
| Rating rationale document | Auto-generated narrative in the style of the R&O announcement |
| Upside/downside scenario analysis | Scenario toggle (Baseline / Stress / Upgrade) |
| Peer comparison analysis | Heartlandia comparable cities table and scatter plots |

---

## Limitations & Where Human Analyst Judgment Intervenes

This tool intentionally simplifies several dimensions where experienced analysts add value:

1. **Qualitative assessments** — Succession planning, governance quality, and
   management depth are scored by an analyst before input; the tool does not independently
   assess institutional quality.

2. **Macro overlays** — The tool does not incorporate forward-looking economic
   forecasts or sector-level stress scenarios beyond the preloaded cases.

3. **Structural features** — Bond security structure, legal provisions, covenant
   strength, and state-level intercept programs are not modeled.

4. **Peer selection** — The appropriate comparable universe requires analyst judgment
   about market segment, state law context, and economic comparability.

5. **Notching** — Movement within a rating category (e.g., AA vs. AA+) involves
   fine-grained judgments that a simplified scoring model cannot fully replicate.

---

## Extension & Governance in a Production Environment

To evolve this tool toward production use, the following enhancements would be required:

- **Data connectivity:** API integration with EMMA (MSRB), Census Bureau, and BLS for
  automated data population
- **Model governance:** Version control of scoring rubrics, committee review of weight
  assumptions, audit log of input changes
- **Validation backtesting:** Systematic comparison of tool outputs against historical
  R&O/S&P/Moody's rating actions across a broad municipal issuer sample
- **Role-based access:** Analyst vs. reviewer permissions; read-only output views for
  senior reviewers and committee members
- **Scenario library:** Pre-built stress scenarios (recession, property tax compression,
  pension funding deterioration) calibrated to historical municipal credit cycles

---

## Talking Points for the S&P Global Demo

**On methodology:**
> "The four-pillar structure — Economy, Management, Financial Performance, and Debt —
> mirrors the analytical architecture used by major rating agencies for GO credits.
> Every scoring rule is visible in the code; there are no black boxes."

**On calibration:**
> "The Riverton baseline produces AA, which matches the R&O outcome in the case study.
> That's not a coincidence — it validates that the scoring rubrics are directionally
> aligned with established agency practice."

**On scenario analysis:**
> "The stress scenario encodes R&O's own stated downgrade conditions — reserve drawdowns
> and weakening coverage — and produces AA−. The upgrade path encodes their upgrade
> conditions and produces AA+. The tool is internally consistent with the case's
> own analytical narrative."

**On the role of the tool:**
> "This is a decision-support instrument, not a replacement for analyst judgment.
> It makes the analytical process explicit, auditable, and reproducible — which
> is exactly what you want when defending a rating in committee or to an issuer."

**On extension:**
> "In a production environment, you'd connect this to live EMMA data, run it against
> a portfolio of 200 issuers, and use the outputs to flag watchlist candidates or
> guide analyst bandwidth toward the credits that have moved most since last review."

---

*All characters, institutions, and financial data referenced in this tool are drawn from the
Riverton Municipal Bond Issue case study (UChicago Harris Center for Municipal Finance, 2026),
which is entirely fictional. This tool is for educational and demonstration purposes only.*

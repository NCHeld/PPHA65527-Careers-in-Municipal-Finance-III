# ============================================================
# Municipal GO Bond Credit Assessment Tool
# Riverton Municipal Bond Case Study | S&P Global Executive Demo
# UChicago Harris Center for Municipal Finance | April 2026
#
# Analytical Framework: Inspired by R&O Global Ratings' four-factor
# methodology for U.S. municipal general obligation bonds.
# - Economy (30%)
# - Management (20%)
# - Financial Performance (30%)
# - Debt & Contingent Liabilities (20%)
#
# Preloaded case: City of Riverton, Heartlandia
# $50,000,000 General Obligation Bonds of 2026
# Actual R&O outcome: AA (Stable Outlook) — used to validate calibration.
#
# DISCLAIMER: This tool produces illustrative assessments only.
# Results do not constitute official credit ratings or investment advice.
# ============================================================

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from dataclasses import dataclass
import html
from typing import List, Tuple, Dict

# ============================================================
# CONFIGURATION & CONSTANTS
# ============================================================

APP_TITLE  = "Municipal General Obligation Bond Credit Assessment"
SUBTITLE   = "Illustrative Rating Framework  ·  R&O-Inspired Methodology  ·  For Demonstration Purposes Only"
CASE_NAME  = "City of Riverton, Heartlandia"
CASE_ISSUE = "$50,000,000 General Obligation Bonds of 2026"
FONT_STACK = "'Avenir Next', 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
BRAND_NAVY = "#163a63"
BRAND_BLUE = "#2f5f8f"
BRAND_SKY  = "#7b98b7"
BRAND_RED  = "#d62d2d"
SURFACE    = "#ffffff"
SURFACE_ALT = "#f4f7fb"
BORDER     = "#d6deea"
TEXT_MAIN  = "#12263f"
TEXT_MUTED = "#52677d"

SUMMARY_HELP = {
    "Composite Score": (
        "The composite score aggregates the case-study inputs across the four analytical "
        "pillars using the fixed 30/20/30/20 weighting structure shown on this page. "
        "In municipal credit analysis, the combined profile helps summarize economic "
        "capacity, management quality, financial performance, and debt burden. This tool "
        "uses a rule-based proxy rather than a full rating-committee process."
    ),
    "Illustrative Assessment": (
        "The assessment shown here is mapped directly from the composite score under the "
        "predefined rating grid in this teaching tool. It reflects the Riverton case inputs "
        "and selected scenario assumptions, but it is not an agency opinion, committee "
        "outcome, or surveillance determination."
    ),
    "Scenario Output": (
        "Scenario output applies the same methodology to different case-study assumptions. "
        "The tool changes the input values associated with the selected scenario, then "
        "recomputes the same sub-factor scores and rating mapping. This is a simplified "
        "scenario overlay rather than a full stress-testing framework."
    ),
    "Issuer Profile": (
        "This section distinguishes direct case facts, the selected scenario overlay, and the "
        "fixed framework applied by the tool. The issuer and issue labels come from the case "
        "study context; the framework label reflects the unchanged structure of the model."
    ),
    "Pillar Weights": (
        "These are the fixed model weights used in the dashboard: Economy 30%, Management 20%, "
        "Financial Performance 30%, and Debt & Contingent Liabilities 20%. In practice, rating "
        "agencies also apply qualitative judgment around factor interaction; this tool keeps the "
        "published weighting structure static for transparency."
    ),
    "Factor Breakdown": (
        "The factor breakdown shows how Riverton case inputs are translated into the four "
        "analytical pillars. Each pillar uses rule-based sub-factor proxies drawn from the "
        "case data. The treatment is intentionally simplified to make the scoring logic visible."
    ),
    "Rating Rationale": (
        "The narrative synthesizes the current case inputs, the model's strongest and weakest "
        "pillars, and the selected scenario. It is a structured explanatory output generated "
        "from the model results and is not intended to replicate a full published rating report."
    ),
    "Contribution": (
        "This chart shows the weighted contribution of each pillar to the composite score. "
        "It improves transparency by separating raw pillar strength from the fixed pillar weight "
        "applied in the model."
    ),
    "Key Drivers": (
        "Key drivers highlight the highest- and lowest-scoring sub-factors under the current "
        "case inputs. They are intended to show which modeled proxies are most supportive or "
        "most constraining, not to replace qualitative credit judgment."
    ),
    "Peer Comparables": (
        "The peer display uses the Heartlandia comparison set included in the case materials. "
        "It provides an analytical reference point for debt burden, carrying charges, and reserves. "
        "Peer selection and peer relevance are simplified relative to a full rating-agency process."
    ),
    "Cross-Pillar Profile": (
        "The radar plot compares pillar scores across the four analytical areas using the same "
        "case inputs and fixed weighting framework. It is intended to show relative balance within "
        "the profile rather than to imply a separate rating methodology."
    ),
}

PILLAR_HELP = {
    "Economy": (
        "Economy uses the case-study measures of 10-year population growth, assessed value growth, "
        "income relative to the state median, unemployment, and employer diversity. These inputs matter "
        "because municipal GO credit quality depends on the depth, resilience, and wealth of the tax base. "
        "The tool converts these items into market position, income, and employment sub-factor scores. "
        "This is a simplified proxy for a broader economic assessment."
    ),
    "Management": (
        "Management uses consecutive surplus performance, fund balance policy, budget conservatism, capital "
        "planning horizon, leadership tenure, succession planning, and disclosure status from the case. "
        "These elements matter because management discipline can stabilize credit through changing economic "
        "conditions. The tool translates them into management practice, planning depth, and flexibility "
        "sub-factors. The treatment is a structured proxy rather than a full governance review."
    ),
    "Financial Performance": (
        "Financial Performance uses operating margin, fund balance, unrestricted reserves, days cash, "
        "revenue growth, and revenue concentration from the Riverton case. These measures matter because "
        "they indicate recurring budgetary balance, reserve adequacy, and liquidity. The tool scores them "
        "through reserve, stability, and liquidity sub-factors. It is a simplified quantitative treatment."
    ),
    "Debt & Contingent Liabilities": (
        "Debt & Contingent Liabilities uses direct debt, overlapping debt, debt service burden, coverage, "
        "amortization, and pension measures from the case. These items matter because debt burden and "
        "fixed-cost pressure affect future budget flexibility. The tool converts them into debt burden, "
        "carrying charge, and pension sub-factor scores. This is a transparent proxy rather than a full "
        "capital liability analysis."
    ),
}

# Pillar weights — must sum to 1.0
PILLAR_WEIGHTS: Dict[str, float] = {
    "Economy":                       0.30,
    "Management":                    0.20,
    "Financial Performance":         0.30,
    "Debt & Contingent Liabilities": 0.20,
}

# Rating scale: (min_score_inclusive, max_score_inclusive, label, hex_color)
RATING_SCALE = [
    (9.00, 10.00, "AAA",        "#0d3b6e"),
    (8.25,  9.00, "AA+",        "#1a5276"),
    (7.50,  8.25, "AA",         "#1f618d"),
    (6.75,  7.50, "AA\u2212",   "#2874a6"),
    (6.00,  6.75, "A+",         "#2e86c1"),
    (5.25,  6.00, "A",          "#d68910"),
    (4.50,  5.25, "A\u2212",    "#ca6f1e"),
    (3.75,  4.50, "BBB+",       "#cb4335"),
    (0.00,  3.75, "BBB/Below",  "#922b21"),
]

# ============================================================
# PRELOADED CASE DATA
# ============================================================

# Baseline: FY 2025 actuals + pro forma after $50M new issue
RIVERTON_BASELINE: Dict = {
    # ---- Economy ----
    "pop_growth_10yr":     8.3,    # % 10-yr population growth
    "av_growth_cagr":      3.1,    # % assessed value CAGR (10-yr)
    "median_hh_income":    62400,  # $
    "state_median_income": 61100,  # $
    "unemployment_rate":   4.1,    # % local
    "state_unemployment":  3.8,    # % state
    "employer_diversity":  7,      # 1–10: 10 = very diverse, 1 = highly concentrated

    # ---- Management ----
    "years_surplus":        5,     # consecutive operating surplus years
    "has_fb_policy":        1,     # 1=yes, 0=no
    "budget_conservatism":  8,     # 1–10 vs. actual performance
    "capital_plan_years":  10,     # horizon of capital improvement plan
    "cm_tenure":            6,     # City Manager years in role
    "fd_tenure":            8,     # Finance Director years in role
    "succession_score":     8,     # 1–10
    "disclosure_current":   1,     # 1=current EMMA filings, 0=delinquent

    # ---- Financial Performance ----
    "operating_margin":    3.7,    # % (operating surplus / GF revenue)
    "fb_pct_exp":         23.7,    # % fund balance / GF expenditures
    "unres_fb_pct_exp":   12.9,    # % unrestricted FB / GF expenditures
    "days_cash":          183,     # days of cash on hand
    "revenue_growth_5yr":  4.5,    # % 5-yr average annual revenue growth
    "rev_concentration":  70.0,    # % property + income tax share of GF revenue

    # ---- Debt & Contingent Liabilities (pro forma, post-$50M issue) ----
    "direct_debt_per_cap": 940,    # $ direct GO debt per capita
    "direct_debt_pct_av":  2.46,   # % direct debt / assessed value
    "total_debt_per_cap":  3216,   # $ total debt (incl. overlapping) per capita
    "total_debt_pct_av":   8.42,   # % total debt / AV
    "peak_ds_pct_rev":    10.6,    # % peak annual debt service / GF revenue (FY 2030)
    "ds_coverage":         1.32,   # x debt service coverage (pro forma peak)
    "amortization_10yr":  62.0,    # % of debt retired within 10 years
    "pension_funded":     82.4,    # % funded ratio (PERF statewide)
    "pension_pct_rev":     8.8,    # % net pension liability / GF revenue
}

# Economic stress scenario — recession / revenue contraction
RIVERTON_STRESS: Dict = {
    **RIVERTON_BASELINE,
    # Economy weakens
    "pop_growth_10yr":    5.5,
    "av_growth_cagr":     0.8,
    "unemployment_rate":  6.2,
    "employer_diversity": 6,
    # Financial performance erodes
    "operating_margin":   1.2,
    "fb_pct_exp":        17.4,
    "unres_fb_pct_exp":   8.1,
    "days_cash":         130,
    "revenue_growth_5yr": 1.5,
    # Debt service coverage falls as revenue declines
    "peak_ds_pct_rev":   12.4,
    "ds_coverage":        1.08,
    "pension_funded":    76.0,
}

# Upgrade path scenario — sustained surpluses, debt absorption
RIVERTON_UPGRADE: Dict = {
    **RIVERTON_BASELINE,
    # Economy strengthens
    "av_growth_cagr":     4.2,
    "unemployment_rate":  3.6,
    "employer_diversity": 8,
    # Financial performance improves
    "operating_margin":   5.8,
    "fb_pct_exp":        29.0,
    "unres_fb_pct_exp":  16.4,
    "days_cash":         210,
    "revenue_growth_5yr": 5.5,
    # Debt service stays below 10% as revenues grow
    "peak_ds_pct_rev":    8.8,
    "ds_coverage":        1.60,
    "pension_funded":    84.5,
}

SCENARIOS: Dict[str, Dict] = {
    "Baseline":          RIVERTON_BASELINE,
    "Economic Stress":   RIVERTON_STRESS,
    "Upgrade Path":      RIVERTON_UPGRADE,
}

# Heartlandia peer comparables (from R&O rating agency analysis)
PEER_TABLE = pd.DataFrame([
    {"City": "Riverton",    "Population": "75,240",  "Rating": "[Model]", "Debt/Capita": "$940",   "DS/Revenue": "10.6%", "FB/Exp": "23.7%"},
    {"City": "Harmel",      "Population": "99,757",  "Rating": "AAA",     "Debt/Capita": "$1,247", "DS/Revenue": "8.9%",  "FB/Exp": "28.4%"},
    {"City": "Vishers",     "Population": "95,340",  "Rating": "AA+",     "Debt/Capita": "$824",   "DS/Revenue": "7.2%",  "FB/Exp": "31.2%"},
    {"City": "Bestfield",   "Population": "46,280",  "Rating": "AA",      "Debt/Capita": "$1,105", "DS/Revenue": "9.8%",  "FB/Exp": "19.5%"},
    {"City": "Breenwood",   "Population": "59,490",  "Rating": "AA",      "Debt/Capita": "$687",   "DS/Revenue": "6.4%",  "FB/Exp": "22.1%"},
    {"City": "Goblesville", "Population": "69,720",  "Rating": "AA+",     "Debt/Capita": "$892",   "DS/Revenue": "7.8%",  "FB/Exp": "26.8%"},
    {"City": "Pawnee",      "Population": "49,370",  "Rating": "AA\u2212","Debt/Capita": "$423",   "DS/Revenue": "5.1%",  "FB/Exp": "15.3%"},
    {"City": "Columbus",    "Population": "50,474",  "Rating": "AA",      "Debt/Capita": "$1,156", "DS/Revenue": "11.2%", "FB/Exp": "18.9%"},
    {"City": "Peer Median", "Population": "—",       "Rating": "AA",      "Debt/Capita": "$916",   "DS/Revenue": "8.4%",  "FB/Exp": "20.8%"},
])

# ============================================================
# DATA STRUCTURES
# ============================================================

@dataclass
class SubFactor:
    name:       str
    score:      float   # 1–10
    weight:     float   # within-pillar weight (sums to 1.0 per pillar)
    commentary: str = ""
    benchmark:  str = ""

@dataclass
class Pillar:
    name:          str
    sub_factors:   List[SubFactor]
    global_weight: float            # weight in composite score

    @property
    def score(self) -> float:
        """Weighted average of sub-factor scores."""
        total_w = sum(sf.weight for sf in self.sub_factors)
        if total_w == 0:
            return 0.0
        return sum(sf.score * sf.weight for sf in self.sub_factors) / total_w

    @property
    def contribution(self) -> float:
        return self.score * self.global_weight

# ============================================================
# SCORING ENGINE — ECONOMY
# ============================================================

def _clamp(v: float, lo: float = 1.0, hi: float = 10.0) -> float:
    return max(lo, min(hi, v))

def score_economy(inp: Dict) -> List[SubFactor]:
    """
    Economy pillar (30% global weight).
    Key signals: population/AV growth trajectory, income vs. state peers,
    unemployment stability, employer base diversification.

    Analytical rationale: A diverse, growing local economy strengthens the
    property tax base and provides resilience to cyclical revenue shocks — the
    primary repayment source for GO pledges.
    """
    sfs = []

    # ── Sub-factor 1: Market Position & Growth (35%) ──────────────────────
    pg = inp["pop_growth_10yr"]
    avcg = inp["av_growth_cagr"]

    if   pg >= 15: pg_s = 9.5
    elif pg >= 10: pg_s = 8.5
    elif pg >=  6: pg_s = 7.5
    elif pg >=  3: pg_s = 6.5
    elif pg >=  0: pg_s = 6.0
    elif pg >= -3: pg_s = 5.0
    else:          pg_s = 3.5

    av_adj = (0.5  if avcg >= 5 else
              0.25 if avcg >= 3 else
              0.0  if avcg >= 1 else
             -0.5  if avcg >= -1 else -1.0)

    mp_score = _clamp(pg_s + av_adj)
    sfs.append(SubFactor(
        name="Market Position & Growth", score=round(mp_score, 2), weight=0.35,
        commentary=(f"10-yr population growth: {pg:.1f}%  ·  "
                    f"Assessed value CAGR (10-yr): {avcg:.1f}%"),
        benchmark="AA peer context: ~5–10% growth, AV CAGR ≥2%"
    ))

    # ── Sub-factor 2: Wealth & Income Levels (35%) ────────────────────────
    mhi   = inp["median_hh_income"]
    smhi  = inp["state_median_income"]
    ratio = mhi / smhi if smhi > 0 else 1.0

    if   ratio >= 1.30: inc_s = 9.5
    elif ratio >= 1.20: inc_s = 9.0
    elif ratio >= 1.10: inc_s = 8.5
    elif ratio >= 1.05: inc_s = 8.0
    elif ratio >= 1.00: inc_s = 7.5
    elif ratio >= 0.95: inc_s = 7.0
    elif ratio >= 0.90: inc_s = 6.5
    elif ratio >= 0.85: inc_s = 6.0
    elif ratio >= 0.80: inc_s = 5.0
    else:               inc_s = 3.5

    sfs.append(SubFactor(
        name="Wealth & Income Levels", score=round(inc_s, 2), weight=0.35,
        commentary=(f"Median HH income: ${mhi:,.0f}  ·  "
                    f"{ratio:.2f}x state median (${smhi:,.0f})"),
        benchmark="AA context: 0.95–1.15x state median"
    ))

    # ── Sub-factor 3: Employment Base Diversity (30%) ─────────────────────
    unemp     = inp["unemployment_rate"]
    st_unemp  = inp["state_unemployment"]
    diversity = inp["employer_diversity"]   # 1-10, higher = more diverse

    if   unemp <= 3.0: emp_s = 9.5
    elif unemp <= 4.0: emp_s = 8.5
    elif unemp <= 5.0: emp_s = 7.5
    elif unemp <= 6.0: emp_s = 6.5
    elif unemp <= 7.0: emp_s = 5.5
    elif unemp <= 9.0: emp_s = 4.5
    else:              emp_s = 3.0

    u_ratio = unemp / st_unemp if st_unemp > 0 else 1.0
    ratio_adj = (-0.5 if u_ratio > 1.20 else 0.5 if u_ratio < 0.80 else 0.0)
    div_adj   = ((diversity - 5) * 0.25)   # centred at 5; ±1.25 max swing

    emp_score = _clamp(emp_s + ratio_adj + div_adj)
    sfs.append(SubFactor(
        name="Employment Base Diversity", score=round(emp_score, 2), weight=0.30,
        commentary=(f"Unemployment: {unemp:.1f}% (state: {st_unemp:.1f}%)  ·  "
                    f"Employer diversity index: {diversity}/10"),
        benchmark="AA context: unemployment ≤5%, diversified employer base"
    ))

    return sfs


# ============================================================
# SCORING ENGINE — MANAGEMENT
# ============================================================

def score_management(inp: Dict) -> List[SubFactor]:
    """
    Management pillar (20% global weight).
    Key signals: reserve policies, consecutive surpluses, budget conservatism,
    capital planning depth, leadership tenure/succession, disclosure.

    Analytical rationale: Strong management converts adequate financial metrics
    into durable credit quality; it also mitigates economic risk through
    proactive reserve-building and multi-year planning discipline.
    """
    sfs = []

    # ── Sub-factor 1: Financial Management Practices (40%) ────────────────
    yrs  = inp["years_surplus"]
    pol  = inp["has_fb_policy"]
    cons = inp["budget_conservatism"]   # 1–10

    base = (9.0 if yrs >= 7 else
            8.0 if yrs >= 5 else
            7.0 if yrs >= 3 else
            6.0 if yrs >= 1 else 4.0)

    fm_score = _clamp(base + (0.5 if pol else -0.5) + (cons - 5) * 0.15)
    sfs.append(SubFactor(
        name="Financial Management Practices", score=round(fm_score, 2), weight=0.40,
        commentary=(f"Consecutive surplus years: {yrs}  ·  "
                    f"Formal fund balance policy: {'Yes' if pol else 'No'}  ·  "
                    f"Budget conservatism vs. actuals: {cons}/10"),
        benchmark="AA context: ≥3 consecutive surpluses, formal FB policy"
    ))

    # ── Sub-factor 2: Long-term Planning & Institutional Depth (35%) ──────
    cap   = inp["capital_plan_years"]
    cm_t  = inp["cm_tenure"]
    fd_t  = inp["fd_tenure"]
    succ  = inp["succession_score"]

    base = 6.0
    base += (1.5 if cap >= 10 else 0.75 if cap >= 5 else 0.0)
    base += (0.5 if cm_t >= 10 else 0.25 if cm_t >= 5 else 0.0)
    base += (0.5 if fd_t >= 10 else 0.25 if fd_t >= 5 else 0.0)
    base += (succ - 5) * 0.20

    lt_score = _clamp(base)
    sfs.append(SubFactor(
        name="Long-term Planning & Institutional Depth", score=round(lt_score, 2), weight=0.35,
        commentary=(f"Capital plan horizon: {cap} years  ·  "
                    f"City Manager tenure: {cm_t} yrs  ·  "
                    f"Finance Director tenure: {fd_t} yrs  ·  "
                    f"Succession planning: {succ}/10"),
        benchmark="AA context: ≥5-yr capital plan, experienced leadership, succession protocols"
    ))

    # ── Sub-factor 3: Budget Flexibility & Disclosure (25%) ───────────────
    rev_c = inp["rev_concentration"]    # % property + income tax share
    disc  = inp["disclosure_current"]

    flex_s = (9.0 if rev_c <= 50 else
              8.0 if rev_c <= 60 else
              7.0 if rev_c <= 70 else
              6.5 if rev_c <= 75 else
              6.0 if rev_c <= 80 else
              5.5 if rev_c <= 85 else 5.0)

    flex_s = _clamp(flex_s + (0.0 if disc else -1.5))
    sfs.append(SubFactor(
        name="Budget Flexibility & Disclosure", score=round(flex_s, 2), weight=0.25,
        commentary=(f"Property + income tax revenue share: {rev_c:.0f}%  ·  "
                    f"EMMA continuing disclosure: {'Current' if disc else 'Delinquent'}"),
        benchmark="AA context: <70% concentration in any two revenue sources"
    ))

    return sfs


# ============================================================
# SCORING ENGINE — FINANCIAL PERFORMANCE
# ============================================================

def score_financial_performance(inp: Dict) -> List[SubFactor]:
    """
    Financial Performance pillar (30% global weight).
    Key signals: operating margin, fund balance levels, revenue growth trend,
    days of cash on hand.

    Analytical rationale: Consistent operating surpluses and well-funded reserves
    are the primary analytical anchors for GO bond creditworthiness. Days of
    cash provides the most directly comparable cross-issuer liquidity metric.
    """
    sfs = []

    # ── Sub-factor 1: Operating Balance & Reserves (45%) ─────────────────
    om   = inp["operating_margin"]
    fb   = inp["fb_pct_exp"]
    urfb = inp["unres_fb_pct_exp"]

    om_s = (9.5 if om >= 8 else
            9.0 if om >= 5 else
            8.0 if om >= 3 else
            7.0 if om >= 1 else
            6.0 if om >= 0 else
            5.0 if om >= -2 else 3.5)

    fb_s = (9.5 if fb >= 30 else
            9.0 if fb >= 25 else
            8.0 if fb >= 20 else
            7.0 if fb >= 15 else
            6.0 if fb >= 10 else
            5.0 if fb >= 7  else 3.5)

    ur_adj = (0.5 if urfb >= 15 else 0.25 if urfb >= 10 else -0.75 if urfb < 5 else 0.0)

    ob_score = _clamp((om_s * 0.5 + fb_s * 0.5) + ur_adj)
    sfs.append(SubFactor(
        name="Operating Balance & Reserves", score=round(ob_score, 2), weight=0.45,
        commentary=(f"Operating margin: {om:.1f}%  ·  "
                    f"Fund balance: {fb:.1f}% of expenditures  ·  "
                    f"Unrestricted FB: {urfb:.1f}%"),
        benchmark="AA context: FB ≥18–22% of expenditures; positive operating margin"
    ))

    # ── Sub-factor 2: Revenue & Expenditure Stability (35%) ───────────────
    rg   = inp["revenue_growth_5yr"]
    rc   = inp["rev_concentration"]

    rg_s = (9.0 if rg >= 6 else
            8.0 if rg >= 4 else
            7.0 if rg >= 2.5 else
            6.0 if rg >= 1 else
            5.0 if rg >= 0 else
            4.0 if rg >= -2 else 3.0)

    conc_adj = (-0.75 if rc > 80 else -0.5 if rc > 70 else 0.0)

    rs_score = _clamp(rg_s + conc_adj)
    sfs.append(SubFactor(
        name="Revenue & Expenditure Stability", score=round(rs_score, 2), weight=0.35,
        commentary=(f"5-yr avg revenue growth: {rg:.1f}%  ·  "
                    f"Revenue concentration (prop + income tax): {rc:.0f}%"),
        benchmark="AA context: consistent revenue growth ≥2%, diversified sources"
    ))

    # ── Sub-factor 3: Cash & Liquidity Position (20%) ─────────────────────
    dc = inp["days_cash"]

    liq_s = (9.5 if dc >= 250 else
             9.0 if dc >= 200 else
             8.0 if dc >= 150 else
             7.0 if dc >= 100 else
             6.0 if dc >= 60  else
             5.0 if dc >= 30  else 3.5)

    sfs.append(SubFactor(
        name="Cash & Liquidity Position", score=round(liq_s, 2), weight=0.20,
        commentary=f"Days of cash on hand: {dc:.0f}",
        benchmark="AA context: ≥120 days cash on hand"
    ))

    return sfs


# ============================================================
# SCORING ENGINE — DEBT & CONTINGENT LIABILITIES
# ============================================================

def score_debt(inp: Dict) -> List[SubFactor]:
    """
    Debt & Contingent Liabilities pillar (20% global weight).
    Key signals: debt per capita and as % of AV, peak debt service as % of
    revenue, coverage ratio, amortization speed, pension funded status.

    Analytical rationale: Post-issuance debt metrics are evaluated on both
    absolute burden and revenue-relative carrying cost. Rapid amortization
    reduces long-term exposure. Pension/OPEB obligations are an increasingly
    material component of total issuer liability.
    """
    sfs = []

    # ── Sub-factor 1: Overall Debt Burden (40%) ───────────────────────────
    dc   = inp["direct_debt_per_cap"]
    dav  = inp["direct_debt_pct_av"]
    tdav = inp["total_debt_pct_av"]

    dpc_s = (9.5 if dc <= 500 else
             8.5 if dc <= 750 else
             7.5 if dc <= 1000 else
             6.5 if dc <= 1500 else
             5.5 if dc <= 2000 else 4.0)

    dav_s = (9.5 if dav <= 1.0 else
             8.5 if dav <= 2.0 else
             7.5 if dav <= 3.0 else
             6.5 if dav <= 4.0 else
             5.5 if dav <= 5.0 else 4.0)

    tot_adj = (-1.0 if tdav > 15 else -0.5 if tdav > 10 else 0.0)

    db_score = _clamp((dpc_s * 0.5 + dav_s * 0.5) + tot_adj)
    sfs.append(SubFactor(
        name="Overall Debt Burden", score=round(db_score, 2), weight=0.40,
        commentary=(f"Direct debt/capita: ${dc:,.0f}  ·  "
                    f"Direct debt/AV: {dav:.2f}%  ·  "
                    f"Total debt (incl. overlapping)/AV: {tdav:.2f}%"),
        benchmark="AA context: direct debt/capita $500–$1,200; direct debt/AV <3%"
    ))

    # ── Sub-factor 2: Debt Service Carrying Charges (35%) ─────────────────
    pds  = inp["peak_ds_pct_rev"]
    cov  = inp["ds_coverage"]
    amrt = inp["amortization_10yr"]

    ds_s = (9.5 if pds <= 5  else
            9.0 if pds <= 7  else
            8.0 if pds <= 9  else
            7.0 if pds <= 10 else
            6.5 if pds <= 11 else
            6.0 if pds <= 13 else
            5.0 if pds <= 15 else 4.0)

    cov_adj  = (0.75 if cov >= 2.0 else
                0.50 if cov >= 1.5 else
                0.25 if cov >= 1.25 else
               -0.75 if cov <  1.10 else 0.0)

    amrt_adj = (0.5  if amrt >= 70 else
                0.25 if amrt >= 60 else
               -0.5  if amrt <  40 else 0.0)

    ds_score = _clamp(ds_s + cov_adj + amrt_adj)
    sfs.append(SubFactor(
        name="Debt Service Carrying Charges", score=round(ds_score, 2), weight=0.35,
        commentary=(f"Peak DS/revenue: {pds:.1f}% (pro forma)  ·  "
                    f"DS coverage: {cov:.2f}x  ·  "
                    f"10-yr amortization: {amrt:.0f}%"),
        benchmark="AA context: DS <10% of revenue, coverage ≥1.3x, rapid amortization"
    ))

    # ── Sub-factor 3: Pension & OPEB Obligations (25%) ────────────────────
    pfund = inp["pension_funded"]
    ppr   = inp["pension_pct_rev"]

    pen_s = (9.5 if pfund >= 90 else
             8.0 if pfund >= 80 else
             7.0 if pfund >= 70 else
             6.0 if pfund >= 60 else
             5.0 if pfund >= 50 else 3.5)

    pen_adj = (-1.5 if ppr > 25 else -1.0 if ppr > 15 else -0.5 if ppr > 10 else 0.0)

    pen_score = _clamp(pen_s + pen_adj)
    sfs.append(SubFactor(
        name="Pension & OPEB Obligations", score=round(pen_score, 2), weight=0.25,
        commentary=(f"Pension funded ratio: {pfund:.1f}%  ·  "
                    f"Net pension liability / GF revenue: {ppr:.1f}%"),
        benchmark="AA context: funded ratio ≥75%; NPL <15% of revenue"
    ))

    return sfs


# ============================================================
# MASTER RATING COMPUTATION
# ============================================================

def compute_rating(inp: Dict) -> Tuple[List[Pillar], float, str, str]:
    """
    Assemble all pillars, compute weighted composite, map to rating tier.
    Returns: (pillars, composite_score, rating_label, hex_color)
    """
    pillars = [
        Pillar("Economy",                       score_economy(inp),              PILLAR_WEIGHTS["Economy"]),
        Pillar("Management",                    score_management(inp),           PILLAR_WEIGHTS["Management"]),
        Pillar("Financial Performance",         score_financial_performance(inp),PILLAR_WEIGHTS["Financial Performance"]),
        Pillar("Debt & Contingent Liabilities", score_debt(inp),                 PILLAR_WEIGHTS["Debt & Contingent Liabilities"]),
    ]
    composite = sum(p.contribution for p in pillars)
    for lo, hi, label, color in RATING_SCALE:
        if lo <= composite <= hi:
            return pillars, round(composite, 2), label, color
    return pillars, round(composite, 2), "N/A", "#777"


# ============================================================
# NARRATIVE GENERATION
# ============================================================

def generate_rationale(inp: Dict, pillars: List[Pillar], composite: float,
                        rating: str, scenario: str) -> str:
    """
    Produce a plain-English rating rationale in the style of a credit opinion.
    Mirrors the structure of the R&O announcement in the Riverton case.
    """
    sorted_p   = sorted(pillars, key=lambda p: p.score)
    weakest    = sorted_p[0]
    strongest  = sorted_p[-1]

    scenario_ctx = {
        "Baseline":        ("reflecting FY 2025 actual financial metrics and pro forma "
                            "debt service following the $50 million GO bond issuance"),
        "Economic Stress": ("reflecting a recession scenario incorporating declining "
                            "revenue growth, eroded fund balance levels, and reduced "
                            "debt service coverage"),
        "Upgrade Path":    ("reflecting a scenario of sustained operating surpluses, "
                            "growing reserves, and debt service absorption consistent "
                            "with R&O's stated upside conditions"),
    }.get(scenario, "")

    outlook_text = {
        "Baseline":        ("The stable outlook reflects the expectation that Riverton "
                            "will maintain fund balance levels above peer medians while "
                            "absorbing elevated debt service from the new issuance. "
                            "Debt service at 10.6% of revenue—while at the upper bound "
                            "of the AA range—is offset by the city's strong reserve "
                            "cushion and conservative budgeting practices."),
        "Economic Stress": ("Under stress conditions, declining revenue and compressed "
                            "reserves drive the assessment toward AA−, consistent with "
                            "R&O's stated downgrade scenario: material reserve drawdowns "
                            "and weakening debt service coverage. Management quality "
                            "remains a partial offset."),
        "Upgrade Path":    ("The upgrade path scenario yields AA+, consistent with R&O's "
                            "stated upgrade conditions: debt service sustained below 10% "
                            "of revenue, growing reserves, and continued operating surpluses. "
                            "This outcome would likely materialize over 2–3 years of "
                            "demonstrated fiscal performance post-issuance."),
    }.get(scenario, "")

    text = f"""**{CASE_NAME}** — Credit Assessment Rationale  |  Scenario: {scenario}

---

**Overall Assessment: {rating}  ·  Composite Score: {composite:.2f} / 10.00**

The City of Riverton, Heartlandia has been assigned an illustrative credit assessment of **{rating}**, {scenario_ctx}. The assessment applies the four-factor analytical framework used by major municipal rating agencies, with Economy and Financial Performance weighted at 30% each, and Management and Debt & Contingent Liabilities at 20% each.

**Credit Strengths:** The **{strongest.name}** pillar is the strongest analytical anchor (pillar score: {strongest.score:.2f}/10). {"The city's fund balance of " + str(inp["fb_pct_exp"]) + "% of general fund expenditures significantly exceeds the Heartlandia AA-rated peer median of approximately 20.8%, providing a substantial cushion against unforeseen revenue shortfalls. Consistent operating surpluses over five consecutive years, combined with 183 days of cash on hand, underscore the city's financial discipline." if strongest.name == "Financial Performance" else "Prudent financial management—including a formal fund balance policy, conservative revenue projections relative to actuals, and a ten-year capital improvement plan—reinforces the city's creditworthiness and provides a management offset against the elevated post-issuance debt service profile." if strongest.name == "Management" else "A growing and diversified local economy, anchored by healthcare, education, and light manufacturing, provides a resilient revenue base. Ten-year population growth of 8.3% and a stable assessed value trajectory support the long-term tax base underpinning the GO pledge." if strongest.name == "Economy" else "The overall debt profile, while elevated post-issuance, remains within AA-category norms on a per-capita and assessed-value basis, and rapid amortization (62% within 10 years) limits long-term exposure."}

**Key Constraints:** The **{weakest.name}** pillar is the principal constraining factor (pillar score: {weakest.score:.2f}/10). {"Pro forma annual debt service is projected to reach " + str(inp["peak_ds_pct_rev"]) + "% of general fund revenue at peak (FY 2030), approaching—and in the stress scenario exceeding—the upper end of the AA category range. Continued revenue growth at or above projected levels will be required to maintain comfortable debt service coverage. Revenue concentration in property and local income taxes (70% of general fund revenue) creates some volatility risk." if weakest.name == "Debt & Contingent Liabilities" else "Unemployment modestly above the state average and employer concentration in the healthcare sector represent areas of watchfulness, though the overall economic profile remains consistent with investment-grade municipal credits." if weakest.name == "Economy" else ""}

**Outlook:** {outlook_text}

---
*This assessment is illustrative only and does not constitute an official credit rating, credit opinion, or investment recommendation from any rating agency. All data are drawn from the Riverton Municipal Bond Case Study (UChicago Harris Center for Municipal Finance, 2026). For educational and demonstration purposes only.*"""

    return text


# ============================================================
# STREAMLIT APPLICATION
# ============================================================

def apply_css():
    st.markdown("""
    <style>
    /* ── Base ────────────────────────────────────────────── */
    .stApp, .main { background: #f4f7fb; color: #12263f; }
    .stApp, [class*="css"]  {
        font-family: 'Avenir Next', 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
    }
    #MainMenu, footer { visibility: hidden; }
    header {
        background: rgba(244, 247, 251, 0.92) !important;
        border-bottom: 1px solid #dde4ee;
    }
    [data-testid="stHeader"] {
        background: rgba(244, 247, 251, 0.92) !important;
    }
    [data-testid="collapsedControl"] {
        margin-left: 0.55rem;
        margin-top: 0.35rem;
    }
    [data-testid="collapsedControl"] button,
    [data-testid="baseButton-headerNoPadding"] {
        border-radius: 999px !important;
        border: 1px solid #ccd7e5 !important;
        background: #ffffff !important;
        box-shadow: 0 2px 10px rgba(18, 38, 63, 0.08);
    }
    [data-testid="stAppViewContainer"] > .main .block-container {
        padding-top: 2.75rem;
        padding-bottom: 2rem;
        max-width: 1460px;
    }

    /* ── Sidebar ─────────────────────────────────────────── */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #f8fbff 0%, #f3f7fc 100%);
        border-right: 1px solid #d8e0eb;
    }
    [data-testid="stSidebar"] > div:first-child {
        background: linear-gradient(180deg, #f8fbff 0%, #f3f7fc 100%);
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span {
        color: #163a63;
    }
    [data-testid="stSidebar"] .stTextInput input,
    [data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] > div,
    [data-testid="stSidebar"] .stSlider {
        background: transparent;
    }
    [data-testid="stSidebar"] [data-testid="stExpander"] {
        border: 1px solid #d8e0eb;
        border-radius: 12px;
        background: rgba(255, 255, 255, 0.78);
        box-shadow: 0 8px 20px rgba(18, 38, 63, 0.04);
    }
    [data-testid="stSidebar"] [data-testid="stExpander"] details summary p {
        font-size: 0.84rem;
        font-weight: 700;
        letter-spacing: 0.02em;
    }
    [data-testid="stSidebar"] .stRadio > div {
        gap: 0.25rem;
    }
    [data-testid="stSidebar"] .stCaption {
        color: #5b6d82;
    }

    /* ── App header ──────────────────────────────────────── */
    .app-header {
        background: linear-gradient(135deg, #ffffff 0%, #f6f9fd 100%);
        border: 1px solid #d7e0eb;
        border-top: 5px solid #d62d2d;
        box-shadow: 0 20px 40px rgba(18, 38, 63, 0.06);
        padding: 20px 24px 16px 24px;
        border-radius: 14px;
        margin-bottom: 20px;
    }
    .app-header h1 {
        color: #163a63 !important;
        font-size: 1.48rem;
        font-weight: 700;
        margin: 0 0 4px 0;
        letter-spacing: 0.3px;
    }
    .app-header p {
        color: #61778f;
        font-size: 0.73rem;
        margin: 0;
        letter-spacing: 1.2px;
        text-transform: uppercase;
    }

    /* ── Section labels ──────────────────────────────────── */
    .sec-label {
        font-size: 0.67rem;
        text-transform: uppercase;
        letter-spacing: 1.7px;
        color: #4d6177;
        font-weight: 700;
        border-bottom: 1px solid #dbe3ed;
        padding-bottom: 5px;
        margin-bottom: 12px;
    }
    .sec-label-row {
        display: flex;
        align-items: center;
        gap: 0.42rem;
    }
    .info-dot {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 1rem;
        height: 1rem;
        border-radius: 999px;
        border: 1px solid #b7c5d8;
        background: #ffffff;
        color: #36597f;
        font-size: 0.68rem;
        font-weight: 700;
        line-height: 1;
        cursor: help;
        flex: 0 0 auto;
    }
    .metric-card {
        background: #ffffff;
        color: #12263f;
        text-align: center;
        padding: 18px 12px 16px;
        border-radius: 14px;
        border: 1px solid #d6deea;
        box-shadow: 0 16px 30px rgba(18, 38, 63, 0.05);
    }
    .metric-label {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 0.35rem;
        font-size: 0.62rem;
        text-transform: uppercase;
        letter-spacing: 2px;
        color: #52677d;
        margin-bottom: 4px;
    }
    .analysis-card {
        background: #ffffff;
        border: 1px solid #d6deea;
        border-radius: 12px;
        box-shadow: 0 12px 24px rgba(18, 38, 63, 0.04);
        padding: 14px 16px;
        height: 100%;
    }
    .analysis-card h3 {
        margin: 0 0 0.4rem 0;
        color: #163a63;
        font-size: 0.84rem;
        letter-spacing: 0.04em;
        text-transform: uppercase;
    }
    .analysis-card p {
        margin: 0;
        color: #3a4e64;
        font-size: 0.77rem;
        line-height: 1.55;
    }
    .tab-note {
        margin-top: 0.25rem;
        margin-bottom: 1rem;
        color: #55697f;
        font-size: 0.78rem;
        line-height: 1.55;
    }
    .mini-note {
        color: #63778d;
        font-size: 0.72rem;
        line-height: 1.5;
        margin-top: 0.3rem;
    }
    .sidebar-note {
        background: rgba(214, 45, 45, 0.06);
        border: 1px solid rgba(214, 45, 45, 0.14);
        border-radius: 10px;
        padding: 10px 12px;
        margin-bottom: 12px;
        color: #734646;
        font-size: 0.74rem;
        line-height: 1.5;
    }

    /* ── Pillar cards ────────────────────────────────────── */
    .pillar-card {
        background: #ffffff;
        border: 1px solid #d6deea;
        border-radius: 12px;
        box-shadow: 0 12px 28px rgba(18, 38, 63, 0.05);
        padding: 16px 16px 12px 16px;
        margin-bottom: 0;
    }
    .pillar-score {
        font-size: 2.1rem;
        font-weight: 800;
        line-height: 1.1;
    }
    .pillar-label {
        font-size: 0.65rem;
        text-transform: uppercase;
        letter-spacing: 1.2px;
        font-weight: 600;
    }

    /* ── Sub-factor rows ─────────────────────────────────── */
    .sf-row {
        background: #f7faff;
        border: 1px solid #e0e7f0;
        border-radius: 10px;
        padding: 9px 11px;
        margin-top: 6px;
        font-size: 0.73rem;
    }

    /* ── Disclaimer ──────────────────────────────────────── */
    .disclaimer {
        background: #fff7f5;
        border: 1px solid #f0d9d4;
        border-left: 4px solid #d62d2d;
        border-radius: 12px;
        padding: 12px 16px;
        font-size: 0.76rem;
        color: #6f4b4b;
        margin-top: 14px;
    }

    /* ── Peer table ──────────────────────────────────────── */
    .peer-table th {
        background: #163a63 !important;
        color: white !important;
        font-size: 0.72rem !important;
    }
    .peer-table td { font-size: 0.75rem; }

    /* ── Metric cards ────────────────────────────────────── */
    [data-testid="metric-container"] {
        background: white;
        border: 1px solid #d6deea;
        border-radius: 12px;
        padding: 10px 14px;
    }
    [data-testid="stDataFrame"] {
        border: 1px solid #d6deea;
        border-radius: 12px;
        overflow: hidden;
    }
    [data-testid="stTabs"] [data-baseweb="tab-list"] {
        gap: 0.25rem;
    }
    [data-testid="stTabs"] button[role="tab"] {
        border-radius: 999px;
        padding: 0.4rem 0.85rem;
        border: 1px solid #d8e0eb;
        background: #ffffff;
        color: #3e556f;
        font-size: 0.78rem;
    }
    [data-testid="stTabs"] button[aria-selected="true"] {
        background: #163a63;
        color: #ffffff;
        border-color: #163a63;
    }
    </style>
    """, unsafe_allow_html=True)


def help_dot(help_text: str) -> str:
    """Render a small inline help marker using the browser tooltip."""
    return f'<span class="info-dot" title="{html.escape(help_text, quote=True)}">i</span>'


def labeled_html(label: str, help_text: str | None = None) -> str:
    safe_label = html.escape(label)
    if help_text:
        return f'<span>{safe_label}</span>{help_dot(help_text)}'
    return f"<span>{safe_label}</span>"


def render_section_label(label: str, help_text: str | None = None, extra_style: str = ""):
    st.markdown(
        f'<div class="sec-label sec-label-row" style="{extra_style}">{labeled_html(label, help_text)}</div>',
        unsafe_allow_html=True,
    )


def render_analysis_card(title: str, body: str):
    st.markdown(
        f"""
        <div class="analysis-card">
            <h3>{title}</h3>
            <p>{body}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_explanatory_tabs(inp: Dict, scenario: str, rating: str, comp: float):
    """Provide institutional-style methodology context without altering model outputs."""
    overview_tab, methodology_tab, mapping_tab, scenario_tab, limits_tab = st.tabs([
        "Overview",
        "Methodology",
        "Case Study Mapping",
        "Scenario Interpretation",
        "Limitations / Analytical Judgment",
    ])

    with overview_tab:
        st.markdown(
            '<div class="tab-note">This dashboard presents the Riverton case as a transparent, '
            'rule-based municipal credit assessment. It separates direct case evidence from model '
            'treatment so users can see how the current score and illustrative rating are produced.</div>',
            unsafe_allow_html=True,
        )
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            render_analysis_card(
                "Direct Case Facts",
                "Issuer demographics, reserve levels, debt burden, pension indicators, and management "
                "attributes are drawn from the Riverton case materials and preloaded scenario assumptions.",
            )
        with col2:
            render_analysis_card(
                "Modeled Assumptions",
                "Each case input is translated into sub-factor scores using fixed rule-based thresholds. "
                "No committee override, surveillance overlay, or bespoke peer weighting is applied.",
            )
        with col3:
            render_analysis_card(
                "Rating Implications",
                f"The current scenario produces a composite score of {comp:.2f} and maps to an illustrative "
                f"{rating} assessment under the unchanged rating grid shown in the tool.",
            )
        with col4:
            render_analysis_card(
                "Qualitative Judgment Overlay",
                "The dashboard shows where human analytical judgment would ordinarily sit, including governance "
                "quality, legal structure, economic trajectory, and peer relevance beyond the simplified model.",
            )

    with methodology_tab:
        st.markdown(
            '<div class="tab-note">The methodological note below explains how the existing dashboard '
            'uses Riverton case inputs. The analytical framework, scoring rules, weights, and rating '
            'mapping remain unchanged.</div>',
            unsafe_allow_html=True,
        )
        col1, col2 = st.columns([1.3, 1.7])
        with col1:
            weights_df = pd.DataFrame(
                {
                    "Pillar": list(PILLAR_WEIGHTS.keys()),
                    "Weight": [f"{w:.0%}" for w in PILLAR_WEIGHTS.values()],
                }
            )
            st.dataframe(weights_df, hide_index=True, use_container_width=True)
        with col2:
            st.markdown(
                """
                - Economy and Financial Performance each carry 30% of the composite; Management and Debt & Contingent Liabilities each carry 20%.
                - Within each pillar, case-study inputs are converted into weighted sub-factor scores using explicit threshold rules already embedded in the code.
                - The composite score is mapped directly to the illustrative rating scale shown on the page.
                - The tool is designed for comparability and transparency, not for replicating a full rating committee or surveillance process.
                """.strip()
            )

    with mapping_tab:
        st.markdown(
            '<div class="tab-note">This mapping links the Riverton case evidence to the tool’s existing '
            'analytical structure so users can trace where individual case facts enter the framework.</div>',
            unsafe_allow_html=True,
        )
        mapping_df = pd.DataFrame(
            [
                {
                    "Case study input": "Population growth, assessed value growth, income, unemployment, employer diversity",
                    "Mapped factor": "Economy",
                    "Why it matters": "Supports tax-base breadth, wealth, and economic resilience.",
                    "Model treatment": "Converted into growth, income, and employment sub-factor scores through fixed thresholds.",
                },
                {
                    "Case study input": "Surplus history, fund balance policy, budget conservatism, planning horizon, leadership tenure, disclosure",
                    "Mapped factor": "Management",
                    "Why it matters": "Indicates institutional discipline and flexibility under stress.",
                    "Model treatment": "Translated into management practice, planning depth, and disclosure/flexibility proxies.",
                },
                {
                    "Case study input": "Operating margin, fund balance, unrestricted reserves, days cash, revenue growth, revenue concentration",
                    "Mapped factor": "Financial Performance",
                    "Why it matters": "Frames recurring budgetary balance, reserve strength, and liquidity.",
                    "Model treatment": "Scored as reserve, stability, and liquidity sub-factors using rule-based cutoffs.",
                },
                {
                    "Case study input": "Debt per capita, debt to assessed value, debt service, coverage, amortization, pension metrics",
                    "Mapped factor": "Debt & Contingent Liabilities",
                    "Why it matters": "Measures leverage, carrying charges, and fixed-cost pressure on the budget.",
                    "Model treatment": "Mapped into debt burden, carrying charge, and pension proxy scores.",
                },
            ]
        )
        st.dataframe(mapping_df, hide_index=True, use_container_width=True)

        fact_col, assumption_col = st.columns(2)
        with fact_col:
            st.markdown("**Direct case facts in the current view**")
            st.markdown(
                f"""
                - Operating margin: {inp["operating_margin"]:.1f}%
                - Fund balance / expenditures: {inp["fb_pct_exp"]:.1f}%
                - Peak debt service / revenue: {inp["peak_ds_pct_rev"]:.1f}%
                - Pension funded ratio: {inp["pension_funded"]:.1f}%
                """.strip()
            )
        with assumption_col:
            st.markdown("**How the tool treats those facts**")
            st.markdown(
                """
                - Reserve, debt, and economic inputs are converted into sub-factor scores using fixed thresholds.
                - The current scenario changes input values, but not formulas or weights.
                - Qualitative conditions are represented through structured proxies rather than open-ended narrative judgment.
                """.strip()
            )

    with scenario_tab:
        st.markdown(
            '<div class="tab-note">Scenario interpretation focuses on how the selected case assumptions '
            'affect the unchanged framework. It does not introduce any alternative methodology.</div>',
            unsafe_allow_html=True,
        )
        scenario_notes = {
            "Baseline": (
                "Baseline reflects FY 2025 actuals and the pro forma debt profile following the $50 million issuance. "
                "It is the reference case for comparison and represents the central fact pattern in the case study."
            ),
            "Economic Stress": (
                "Economic Stress weakens growth, employment, reserves, and debt service coverage. "
                "It is intended to show how reserve erosion and higher fixed-cost pressure can affect the same scoring structure."
            ),
            "Upgrade Path": (
                "Upgrade Path assumes sustained surpluses, reserve growth, and improved debt absorption. "
                "It illustrates the conditions under which the unchanged model would generate upward rating movement."
            ),
        }
        implication_notes = {
            "Baseline": "The baseline result should be read as the model's central teaching-case output, not as an external rating opinion.",
            "Economic Stress": "The stress result highlights downside sensitivity to weaker operating performance and higher carrying charges.",
            "Upgrade Path": "The upgrade-path result highlights the degree to which stronger reserves and lower debt pressure support the profile.",
        }
        st.markdown(f"**Selected scenario: {scenario}**")
        st.markdown(f"- {scenario_notes[scenario]}")
        st.markdown(f"- {implication_notes[scenario]}")
        st.markdown(
            """
            - Scenario changes in this tool are deterministic and input-driven.
            - The methodology, sub-factor definitions, and rating grid do not change across scenarios.
            - In practice, scenario analysis would also consider broader macro, policy, and market-access conditions not modeled here.
            """.strip()
        )

    with limits_tab:
        st.markdown(
            '<div class="tab-note">These limitations identify where professional municipal credit judgment '
            'would normally extend beyond the dashboard’s quantitative treatment.</div>',
            unsafe_allow_html=True,
        )
        left, right = st.columns(2)
        with left:
            st.markdown(
                """
                - Governance quality, political cohesion, and management responsiveness are simplified into structured input fields.
                - Legal security features, bond covenants, and state-level support mechanisms are not modeled.
                - Peer selection is fixed to the case-study comparator set rather than analyst-selected comparables.
                """.strip()
            )
        with right:
            st.markdown(
                """
                - Economic directionality is represented through static inputs rather than a full forward-looking macro view.
                - Pension and liability treatment is simplified and does not replicate enterprise-wide balance-sheet review.
                - Published ratings typically incorporate committee discussion, outlook considerations, and qualitative overlays beyond this tool.
                """.strip()
            )


def rating_color_map(rating: str) -> str:
    """Return hex color for a given rating string."""
    for _, _, label, color in RATING_SCALE:
        if label == rating:
            return color
    return "#777"


def make_radar(pillars_a: List[Pillar], label_a: str, color_a: str,
               pillars_b: List[Pillar] = None, label_b: str = None,
               color_b: str = None) -> go.Figure:
    cats   = [p.name for p in pillars_a]
    vals_a = [p.score for p in pillars_a]

    fig = go.Figure()

    if pillars_b is not None:
        vals_b = [p.score for p in pillars_b]
        r_b, g_b, bl_b = int(color_b[1:3],16), int(color_b[3:5],16), int(color_b[5:7],16)
        fig.add_trace(go.Scatterpolar(
            r=vals_b + [vals_b[0]], theta=cats + [cats[0]],
            fill="toself", name=label_b,
            line=dict(color=color_b, width=2),
            fillcolor=f"rgba({r_b},{g_b},{bl_b},0.10)",
        ))

    r_a, g_a, bl_a = int(color_a[1:3],16), int(color_a[3:5],16), int(color_a[5:7],16)
    fig.add_trace(go.Scatterpolar(
        r=vals_a + [vals_a[0]], theta=cats + [cats[0]],
        fill="toself", name=label_a,
        line=dict(color=color_a, width=2.5),
        fillcolor=f"rgba({r_a},{g_a},{bl_a},0.18)",
    ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0,10],
                            tickfont=dict(size=8, color="#888"),
                            gridcolor="#e0e4ea", linecolor="#e0e4ea"),
            angularaxis=dict(tickfont=dict(size=9.5, color="#1a2744"),
                             gridcolor="#dde2ea", linecolor="#ccc"),
            bgcolor="white",
        ),
        showlegend=(pillars_b is not None),
        legend=dict(font=dict(size=10), x=0.78, y=1.12),
        paper_bgcolor="white",
        margin=dict(l=40, r=40, t=28, b=16),
        height=295,
        font=dict(family=FONT_STACK),
    )
    return fig


def make_contribution_bar(pillars: List[Pillar], color: str) -> go.Figure:
    names  = [p.name for p in pillars]
    contribs = [round(p.contribution, 3) for p in pillars]
    scores   = [round(p.score, 2) for p in pillars]

    bar_colors = [BRAND_NAVY, BRAND_BLUE, "#4c789f", BRAND_SKY]
    fig = go.Figure(go.Bar(
        y=names, x=contribs, orientation="h",
        marker_color=bar_colors,
        text=[f"  {c:.2f}  (pillar: {s:.2f})" for c, s in zip(contribs, scores)],
        textposition="outside",
        textfont=dict(size=9, color="#333"),
        cliponaxis=False,
    ))
    fig.update_layout(
        xaxis=dict(range=[0, 3.5], title="Weighted Score Contribution",
                   tickfont=dict(size=9), gridcolor="#dde5ef"),
        yaxis=dict(tickfont=dict(size=9.5)),
        height=195,
        margin=dict(l=10, r=80, t=8, b=28),
        paper_bgcolor="white",
        plot_bgcolor=SURFACE_ALT,
        showlegend=False,
        font=dict(family=FONT_STACK),
    )
    return fig


def sf_color(score: float) -> str:
    if score >= 8.0: return BRAND_NAVY
    if score >= 6.5: return BRAND_BLUE
    if score >= 5.0: return "#b37a1f"
    return BRAND_RED


def render_pillar_card(pillar: Pillar, top_color: str):
    """Render a pillar card with sub-factor breakdown."""
    score     = pillar.score
    bar_pct   = score / 10 * 100

    st.markdown(f"""
    <div class="pillar-card" style="border-top: 3px solid {top_color};">
        <div class="pillar-label sec-label-row" style="color:{top_color}; margin-bottom:6px;">
            {labeled_html(pillar.name, PILLAR_HELP.get(pillar.name))}
        </div>
        <div style="display:flex; align-items:baseline; gap:6px; margin-bottom:4px;">
            <span class="pillar-score" style="color:{top_color};">{score:.2f}</span>
            <span style="font-size:0.72rem; color:#888;">/ 10  ·  weight {pillar.global_weight:.0%}</span>
        </div>
        <div style="background:#eef1f6; border-radius:3px; height:4px; margin-bottom:10px;">
            <div style="background:{top_color}; width:{bar_pct:.0f}%; height:4px; border-radius:3px;"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    for sf in pillar.sub_factors:
        sc  = sf.score
        clr = sf_color(sc)
        bp  = sc / 10 * 100
        st.markdown(f"""
        <div class="sf-row">
            <div style="display:flex; justify-content:space-between; margin-bottom:3px;">
                <span style="color:#333; font-weight:600;">{sf.name}</span>
                <span style="font-weight:800; color:{clr};">{sc:.1f}</span>
            </div>
            <div style="background:#dde2ea; border-radius:2px; height:3px; margin-bottom:5px;">
                <div style="background:{clr}; width:{bp:.0f}%; height:3px; border-radius:2px;"></div>
            </div>
            <div style="color:#666; font-size:0.68rem; line-height:1.4;">{sf.commentary}</div>
            <div style="color:#999; font-size:0.65rem; margin-top:2px; font-style:italic;">{sf.benchmark}</div>
        </div>
        """, unsafe_allow_html=True)


# ============================================================
# SIDEBAR INPUT BUILDER
# ============================================================

def build_inputs(defaults: Dict) -> Dict:
    """Render sidebar sliders and return the current input dict."""
    inp = dict(defaults)

    with st.sidebar.expander("Economy", expanded=False):
        inp["pop_growth_10yr"]    = st.slider("10-yr Population Growth (%)",     -5.0,  20.0, float(inp["pop_growth_10yr"]),    0.1)
        inp["av_growth_cagr"]     = st.slider("Assessed Value CAGR (%)",         -3.0,  10.0, float(inp["av_growth_cagr"]),     0.1)
        inp["median_hh_income"]   = st.slider("Median HH Income ($)",         30000, 120000, int(inp["median_hh_income"]),      500)
        inp["state_median_income"]= st.slider("State Median HH Income ($)",    30000, 120000, int(inp["state_median_income"]),   500)
        inp["unemployment_rate"]  = st.slider("Local Unemployment Rate (%)",      1.0,  15.0, float(inp["unemployment_rate"]),  0.1)
        inp["state_unemployment"] = st.slider("State Unemployment Rate (%)",      1.0,  12.0, float(inp["state_unemployment"]),  0.1)
        inp["employer_diversity"] = st.slider("Employer Diversity (1=conc, 10=diverse)", 1, 10, int(inp["employer_diversity"]),  1)

    with st.sidebar.expander("Management", expanded=False):
        inp["years_surplus"]       = st.slider("Consecutive Surplus Years",       0,  15, int(inp["years_surplus"]),       1)
        inp["has_fb_policy"]       = st.selectbox("Formal Fund Balance Policy",   [1, 0], format_func=lambda x: "Yes" if x else "No")
        inp["budget_conservatism"] = st.slider("Budget Conservatism (1–10)",      1,  10, int(inp["budget_conservatism"]),  1)
        inp["capital_plan_years"]  = st.slider("Capital Plan Horizon (years)",    0,  20, int(inp["capital_plan_years"]),   1)
        inp["cm_tenure"]           = st.slider("City Manager Tenure (years)",     0,  25, int(inp["cm_tenure"]),            1)
        inp["fd_tenure"]           = st.slider("Finance Director Tenure (years)", 0,  25, int(inp["fd_tenure"]),            1)
        inp["succession_score"]    = st.slider("Succession Planning (1–10)",      1,  10, int(inp["succession_score"]),     1)
        inp["disclosure_current"]  = st.selectbox("EMMA Disclosure Current",      [1, 0], format_func=lambda x: "Yes" if x else "No", key="disc2")

    with st.sidebar.expander("Financial Performance", expanded=False):
        inp["operating_margin"]    = st.slider("Operating Margin (%)",           -5.0, 15.0, float(inp["operating_margin"]),   0.1)
        inp["fb_pct_exp"]          = st.slider("Fund Balance / Expenditures (%)  ", 3.0, 45.0, float(inp["fb_pct_exp"]),       0.5)
        inp["unres_fb_pct_exp"]    = st.slider("Unrestricted FB / Expenditures (%)", 1.0, 30.0, float(inp["unres_fb_pct_exp"]), 0.5)
        inp["days_cash"]           = st.slider("Days of Cash on Hand",            10, 400, int(inp["days_cash"]),               5)
        inp["revenue_growth_5yr"]  = st.slider("5-yr Avg Revenue Growth (%)",    -5.0, 12.0, float(inp["revenue_growth_5yr"]), 0.5)
        inp["rev_concentration"]   = st.slider("Property + Income Tax Share of Revenue (%)", 30.0, 95.0, float(inp["rev_concentration"]), 1.0)

    with st.sidebar.expander("Debt & Contingent Liabilities", expanded=False):
        inp["direct_debt_per_cap"] = st.slider("Direct Debt Per Capita ($)",     100, 4000, int(inp["direct_debt_per_cap"]),  10)
        inp["direct_debt_pct_av"]  = st.slider("Direct Debt / Assessed Value (%)  ", 0.1, 10.0, float(inp["direct_debt_pct_av"]),0.05)
        inp["total_debt_per_cap"]  = st.slider("Total Debt Per Capita (incl. overlap) ($)", 500, 10000, int(inp["total_debt_per_cap"]), 50)
        inp["total_debt_pct_av"]   = st.slider("Total Debt / AV (incl. overlap) (%)", 1.0, 25.0, float(inp["total_debt_pct_av"]),0.1)
        inp["peak_ds_pct_rev"]     = st.slider("Peak Debt Service / Revenue (%)", 1.0, 25.0, float(inp["peak_ds_pct_rev"]),  0.1)
        inp["ds_coverage"]         = st.slider("Debt Service Coverage (x)",       0.5,  4.0, float(inp["ds_coverage"]),      0.05)
        inp["amortization_10yr"]   = st.slider("10-yr Amortization (%)",          10.0, 95.0, float(inp["amortization_10yr"]), 1.0)
        inp["pension_funded"]      = st.slider("Pension Funded Ratio (%)",        20.0, 110.0, float(inp["pension_funded"]),  0.5)
        inp["pension_pct_rev"]     = st.slider("Net Pension Liability / GF Revenue (%)", 0.0, 50.0, float(inp["pension_pct_rev"]),0.5)

    return inp


# ============================================================
# MAIN APPLICATION
# ============================================================

def main():
    st.set_page_config(page_title=APP_TITLE, layout="wide",
                       initial_sidebar_state="expanded")
    apply_css()

    # ── Header ────────────────────────────────────────────────────────────
    st.markdown(f"""
    <div class="app-header">
        <h1>{APP_TITLE}</h1>
        <p>{SUBTITLE}</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Sidebar: scenario & entity ─────────────────────────────────────────
    with st.sidebar:
        st.markdown('<div class="sec-label">Case & Scenario</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="sidebar-note">The control panel stays on the left in light mode. '
            'If you collapse it, use the top-left arrow to reopen it.</div>',
            unsafe_allow_html=True,
        )
        entity_name = st.text_input("Issuer Name", value=CASE_NAME)
        issue_desc  = st.text_input("Issue", value=CASE_ISSUE)

        scenario = st.radio("Analytical Scenario",
                            ["Baseline", "Economic Stress", "Upgrade Path"],
                            horizontal=False)

        st.markdown("---")
        st.caption("Adjust individual inputs below, or switch scenario above to load preset values.")
        st.caption("All inputs are pre-populated with Riverton case data (FY 2025 / pro forma post-$50M issue).")

        defaults = SCENARIOS[scenario]
        inp      = build_inputs(defaults)

    # ── Compute ratings ────────────────────────────────────────────────────
    pillars,  comp,  rating,  r_color  = compute_rating(inp)
    b_pillars, b_comp, b_rating, b_color = compute_rating(RIVERTON_BASELINE)

    show_compare = (scenario != "Baseline")

    # Add methodology tabs above the live outputs so users can separate case facts from model treatment.
    render_explanatory_tabs(inp, scenario, rating, comp)
    st.markdown('<div class="mini-note">All analytical outputs below are generated from the existing scoring engine, '
                'with no changes to formulas, weights, or rating mappings.</div>', unsafe_allow_html=True)

    # ── Row 1: Score badge | Entity profile | Radar ───────────────────────
    col_badge, col_meta, col_radar = st.columns([1.1, 1.6, 2.8])

    with col_badge:
        delta_html = ""
        if show_compare:
            delta = comp - b_comp
            d_clr = "#c0392b" if delta < 0 else "#1e8449"
            delta_html = f"""
            <div style="background:#f8f9fb; border:1px solid #dde2ea; border-radius:5px;
                        padding:8px; text-align:center; margin-top:8px;">
                <div class="metric-label" style="letter-spacing:1px; color:#888; margin-bottom:2px;">
                    {labeled_html("Scenario Output", SUMMARY_HELP["Scenario Output"])}
                </div>
                <div style="font-size:1.35rem; font-weight:800; color:{d_clr};">
                    {delta:+.2f}</div>
                <div style="font-size:0.68rem; color:#888;">{b_rating} → {rating}</div>
            </div>"""

        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{labeled_html("Composite Score", SUMMARY_HELP["Composite Score"])}</div>
            <div style="font-size:2.8rem; font-weight:900; line-height:1; color:{BRAND_NAVY};">{comp:.2f}</div>
            <div style="font-size:0.68rem; color:{TEXT_MUTED}; margin-top:2px;">out of 10.00</div>
        </div>
        <div class="metric-card" style="padding:12px; margin-top:8px;">
            <div class="metric-label" style="letter-spacing:1.5px;">
                {labeled_html("Illustrative Assessment", SUMMARY_HELP["Illustrative Assessment"])}
            </div>
            <div style="font-size:1.6rem; font-weight:800; color:{r_color};">{rating}</div>
            <div class="metric-label" style="font-size:0.68rem; letter-spacing:0.04em; text-transform:none; margin-top:4px; margin-bottom:0;">
                {labeled_html(f"{scenario} Scenario", SUMMARY_HELP["Scenario Output"])}
            </div>
        </div>
        {delta_html}
        """, unsafe_allow_html=True)

    with col_meta:
        render_section_label("Issuer Profile", SUMMARY_HELP["Issuer Profile"])
        meta_rows = [
            ("Issuer",         entity_name),
            ("Issue",          issue_desc),
            ("Scenario",       scenario),
            ("Analysis Date",  "April 2026"),
            ("Framework",      "R&O-Inspired 4-Factor"),
        ]
        for lbl, val in meta_rows:
            st.markdown(f"""
            <div style="display:flex; justify-content:space-between; padding:5px 0;
                        border-bottom:1px solid #f0f2f5; font-size:0.80rem;">
                <span style="color:#5d6d8a; font-weight:500;">{lbl}</span>
                <span style="color:#1a2744; font-weight:600; text-align:right;
                             max-width:58%; word-wrap:break-word;">{val}</span>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        render_section_label("Pillar Weights", SUMMARY_HELP["Pillar Weights"])
        for nm, w in PILLAR_WEIGHTS.items():
            st.markdown(f"""
            <div style="display:flex; justify-content:space-between; padding:3px 0;
                        font-size:0.75rem;">
                <span style="color:#444;">{nm}</span>
                <span style="font-weight:700; color:#1a3d6e;">{w:.0%}</span>
            </div>""", unsafe_allow_html=True)

    with col_radar:
        render_section_label("Cross-Pillar Profile", SUMMARY_HELP["Cross-Pillar Profile"])
        if show_compare:
            fig_radar = make_radar(pillars, scenario, r_color,
                                   b_pillars, "Baseline", b_color)
        else:
            fig_radar = make_radar(pillars, "Baseline", r_color)
        st.plotly_chart(fig_radar, use_container_width=True,
                        config={"displayModeBar": False})

    st.markdown("---")

    # ── Row 2: 4 pillar cards ─────────────────────────────────────────────
    render_section_label("Analytical Factor Breakdown", SUMMARY_HELP["Factor Breakdown"])
    pillar_colors = [BRAND_NAVY, BRAND_BLUE, "#4f7499", BRAND_SKY]
    col0, col1, col2, col3 = st.columns(4)
    for i, (col, pillar) in enumerate(zip([col0, col1, col2, col3], pillars)):
        with col:
            render_pillar_card(pillar, pillar_colors[i])

    st.markdown("---")

    # ── Row 3: Narrative | Contribution chart + Key drivers ───────────────
    col_narr, col_right = st.columns([3, 2])

    with col_narr:
        render_section_label("Rating Rationale", SUMMARY_HELP["Rating Rationale"])
        narrative = generate_rationale(inp, pillars, comp, rating, scenario)
        st.markdown(f"""
        <div style="background:white; border:1px solid #dde2ea; border-radius:5px;
                    padding:18px 20px; font-size:0.82rem; line-height:1.7; color:#2c3e50;">
        """, unsafe_allow_html=True)
        st.markdown(narrative)
        st.markdown("</div>", unsafe_allow_html=True)

    with col_right:
        render_section_label("Score Contribution by Pillar", SUMMARY_HELP["Contribution"])
        st.plotly_chart(make_contribution_bar(pillars, r_color),
                        use_container_width=True, config={"displayModeBar": False})

        render_section_label("Key Drivers", SUMMARY_HELP["Key Drivers"], extra_style="margin-top:12px;")

        all_sfs = [(sf, p.name) for p in pillars for sf in p.sub_factors]
        sorted_sfs = sorted(all_sfs, key=lambda x: x[0].score)

        st.markdown("**Constraining Factors** *(3 lowest sub-factor scores)*")
        for sf, pname in sorted_sfs[:3]:
            clr = sf_color(sf.score)
            st.markdown(f"""
            <div style="background:white; border:1px solid #dde2ea; border-left:3px solid {clr};
                        border-radius:4px; padding:7px 11px; margin-bottom:5px;">
                <div style="display:flex; justify-content:space-between;">
                    <span style="font-size:0.75rem; font-weight:600; color:#333;">{sf.name}</span>
                    <span style="font-size:0.82rem; font-weight:800; color:{clr};">{sf.score:.1f}</span>
                </div>
                <div style="font-size:0.67rem; color:#888; margin-top:1px;">{pname}</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("**Supporting Factors** *(3 highest sub-factor scores)*")
        for sf, pname in sorted_sfs[-3:][::-1]:
            st.markdown(f"""
            <div style="background:white; border:1px solid #dde2ea; border-left:3px solid #1e8449;
                        border-radius:4px; padding:7px 11px; margin-bottom:5px;">
                <div style="display:flex; justify-content:space-between;">
                    <span style="font-size:0.75rem; font-weight:600; color:#333;">{sf.name}</span>
                    <span style="font-size:0.82rem; font-weight:800; color:#1e8449;">{sf.score:.1f}</span>
                </div>
                <div style="font-size:0.67rem; color:#888; margin-top:1px;">{pname}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")

    # ── Row 4: Peer Comparison ────────────────────────────────────────────
    render_section_label("Heartlandia Peer Comparables — R&O Analysis", SUMMARY_HELP["Peer Comparables"])

    styled_peer = PEER_TABLE.copy()
    # Highlight Riverton row
    def highlight_riverton(row):
        if row["City"] == "Riverton":
            return ["background-color: #e8f0fa; font-weight: bold"] * len(row)
        if row["City"] == "Peer Median":
            return ["background-color: #f5f5f5; font-style: italic"] * len(row)
        return [""] * len(row)

    # Inject model rating
    styled_peer.loc[styled_peer["City"] == "Riverton", "Rating"] = rating

    st.dataframe(
        styled_peer.style.apply(highlight_riverton, axis=1),
        hide_index=True,
        use_container_width=True,
        height=310,
    )

    col_pc1, col_pc2 = st.columns(2)
    with col_pc1:
        # DS/Revenue scatter
        peer_num = pd.DataFrame([
            {"City": "Harmel",      "DS/Revenue": 8.9,  "FB/Exp": 28.4, "Rating": "AAA"},
            {"City": "Vishers",     "DS/Revenue": 7.2,  "FB/Exp": 31.2, "Rating": "AA+"},
            {"City": "Bestfield",   "DS/Revenue": 9.8,  "FB/Exp": 19.5, "Rating": "AA"},
            {"City": "Breenwood",   "DS/Revenue": 6.4,  "FB/Exp": 22.1, "Rating": "AA"},
            {"City": "Goblesville", "DS/Revenue": 7.8,  "FB/Exp": 26.8, "Rating": "AA+"},
            {"City": "Pawnee",      "DS/Revenue": 5.1,  "FB/Exp": 15.3, "Rating": "AA\u2212"},
            {"City": "Columbus",    "DS/Revenue": 11.2, "FB/Exp": 18.9, "Rating": "AA"},
        ])
        fig_peer = px.scatter(peer_num, x="DS/Revenue", y="FB/Exp",
                              text="City", color="Rating",
                              labels={"DS/Revenue": "Peak DS / Revenue (%)",
                                      "FB/Exp": "Fund Balance / Expenditures (%)"},
                              title="Peer Positioning: DS/Revenue vs. Fund Balance",
                              height=260)
        fig_peer.add_scatter(x=[inp["peak_ds_pct_rev"]], y=[inp["fb_pct_exp"]],
                             mode="markers+text",
                             marker=dict(size=14, color=r_color, symbol="star"),
                             text=["Riverton"], textposition="top right",
                             name="Riverton (Model)", showlegend=True)
        fig_peer.add_vline(x=10.0, line_dash="dash", line_color="#c0392b",
                           annotation_text="10% DS threshold", annotation_position="top left",
                           annotation_font_size=9)
        fig_peer.update_traces(textfont_size=9)
        fig_peer.update_layout(margin=dict(l=10,r=10,t=36,b=10),
                               paper_bgcolor="white", plot_bgcolor=SURFACE_ALT,
                               font=dict(size=9, family=FONT_STACK),
                               legend=dict(font=dict(size=8)))
        st.plotly_chart(fig_peer, use_container_width=True,
                        config={"displayModeBar": False})

    with col_pc2:
        # Debt/capita bar
        peer_debt = pd.DataFrame([
            {"City": "Pawnee",      "Debt/Capita": 423,  "Rating": "AA\u2212"},
            {"City": "Breenwood",   "Debt/Capita": 687,  "Rating": "AA"},
            {"City": "Goblesville", "Debt/Capita": 892,  "Rating": "AA+"},
            {"City": "Peer Median", "Debt/Capita": 916,  "Rating": "Median"},
            {"City": "Riverton",    "Debt/Capita": inp["direct_debt_per_cap"], "Rating": rating},
            {"City": "Vishers",     "Debt/Capita": 824,  "Rating": "AA+"},
            {"City": "Bestfield",   "Debt/Capita": 1105, "Rating": "AA"},
            {"City": "Columbus",    "Debt/Capita": 1156, "Rating": "AA"},
            {"City": "Harmel",      "Debt/Capita": 1247, "Rating": "AAA"},
        ]).sort_values("Debt/Capita")

        bar_clrs = [r_color if c == "Riverton" else
                    "#aaaaaa" if c == "Peer Median" else "#2874a6"
                    for c in peer_debt["City"]]
        fig_bar = go.Figure(go.Bar(
            y=peer_debt["City"], x=peer_debt["Debt/Capita"],
            orientation="h", marker_color=bar_clrs,
            text=[f"${v:,}" for v in peer_debt["Debt/Capita"]],
            textposition="outside", textfont_size=9,
        ))
        fig_bar.add_vline(x=916, line_dash="dash", line_color="#888",
                          annotation_text="AA median $916", annotation_position="top right",
                          annotation_font_size=9)
        fig_bar.update_layout(
            title="Direct Debt Per Capita vs. Peer Group",
            xaxis=dict(title="$ Per Capita", gridcolor="#dde5ef"),
            height=260, margin=dict(l=10,r=60,t=36,b=10),
            paper_bgcolor="white", plot_bgcolor=SURFACE_ALT,
            font=dict(size=9, family=FONT_STACK), showlegend=False,
        )
        st.plotly_chart(fig_bar, use_container_width=True,
                        config={"displayModeBar": False})

    # ── Disclaimer ────────────────────────────────────────────────────────
    st.markdown("""
    <div class="disclaimer">
        <strong>Disclaimer:</strong> This tool produces illustrative credit assessments
        for educational and demonstration purposes only. Results do not constitute official
        credit ratings, credit opinions, or investment recommendations from any rating agency.
        The analytical framework is a simplified representation of publicly described
        methodologies; it does not replicate any proprietary rating model. All data are
        drawn from the <em>Riverton Municipal Bond Issue</em> case study
        (UChicago Harris Center for Municipal Finance, 2026), which is entirely fictional.
        This tool should not be relied upon for regulatory, transactional, or
        investment decisions.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="text-align:center; margin-top:12px; font-size:0.65rem; color:#aaa;
                border-top:1px solid #e8ecf1; padding-top:10px;">
        Municipal GO Bond Credit Assessment Tool  ·  Conceptual Pilot  ·
        UChicago Harris / S&P Global Demo  ·  April 2026
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()

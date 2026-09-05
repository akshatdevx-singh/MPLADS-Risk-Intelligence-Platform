"""Evidence Fusion and Risk Profile Intelligence Engine (Stage 5B).

Authoritative Specification: data/methodology/STAGE_5A_EVIDENCE_FUSION_METHODOLOGY_v1.2.md
Project: SIH 2026 MPLADS Risk Intelligence & Early Warning Platform

SAFETY POLICY:
- This module computes risk prioritization and verification recommendations.
- It does NOT detect fraud, accuse any individual, infer criminal intent, or determine guilt.
- Human review is strictly mandatory.
"""

from typing import List, Dict, Any, Optional, Tuple, Set
from collections import defaultdict
import math

from backend.models.schemas import (
    FiredSignalSummary,
    EvidenceFamilyContribution,
    DimensionScoreDetail,
    DataCoverageDetail,
    DependencyGraphComponent,
    RiskProfile,
    RiskProfileDetail,
)

# ==============================================================================
# FROZEN CONFIGURATION CONSTANTS (Methodology §23)
# ==============================================================================

DIMENSION_WEIGHTS: Dict[str, float] = {
    "Financial": 25.0,
    "Compliance": 20.0,
    "Operational": 20.0,
    "Relationship": 15.0,
    "Evidence": 20.0,
}

SEVERITY_SCORES: Dict[str, float] = {
    "VERY_HIGH": 90.0,
    "HIGH": 70.0,
    "MEDIUM": 45.0,
    "LOW": 25.0,
    "INFO": 10.0,
}

RELIABILITY_MULTIPLIERS: Dict[str, float] = {
    "R1": 1.0,
    "R2": 0.9,
    "R3": 0.8,
    "R4": 0.6,
}

SIGNAL_RELIABILITY: Dict[str, str] = {
    "SANCTIONED_WITHOUT_ACTIVITY": "R2",
    "SANCTION_DELAY_OBSERVATION": "R1",
    "PEER_COST_DEVIATION": "R3",
    "EXPENDITURE_WITHOUT_COMPLETION": "R2",
    "STATUS_SYNC_OBSERVATION": "R2",
    "REPEATED_VENDOR_ENGAGEMENT": "R2",
    "EVIDENCE_IMAGE_UNAVAILABLE": "R1",
    "HIGH_UTILISATION": "R2",
    "MISSING_DESCRIPTION": "R1",
    "COMPLETION_AMOUNT_MISMATCH": "R1",
    "SAME_DAY_SANCTION_OBSERVATION": "R1",
    "ML_ANOMALY_SCORE": "R4",
}

PCD_WEIGHTS: List[float] = [1.00, 0.30, 0.10]
DEPENDENCY_DISCOUNT: float = 0.50

# Declared undirected dependency edges (§8.2)
CORROBORATING_PAIRS: List[Tuple[str, str]] = [
    ("ML_ANOMALY", "TIMELINE_COMPLIANCE"),
    ("ML_ANOMALY", "FINANCIAL_BENCHMARK"),
    ("ML_ANOMALY", "VENDOR_CONCENTRATION"),
    ("STATUS_CONSISTENCY", "ACTIVITY_STALL"),
    ("ML_ANOMALY", "FINANCIAL_UTILISATION"),
    ("ML_ANOMALY", "ACTIVITY_STALL"),
]

FAMILY_REGISTRY_ORDER: Dict[str, int] = {
    "TIMELINE_COMPLIANCE": 1,
    "STATUS_CONSISTENCY": 2,
    "FINANCIAL_BENCHMARK": 3,
    "FINANCIAL_UTILISATION": 4,
    "FINANCIAL_MISMATCH": 5,
    "ML_ANOMALY": 6,
    "ACTIVITY_STALL": 7,
    "VENDOR_CONCENTRATION": 8,
    "DOC_COMPLETENESS": 9,
}

SIGNAL_REGISTRY_ORDER: Dict[str, int] = {
    "SANCTION_DELAY_OBSERVATION": 1,
    "SAME_DAY_SANCTION_OBSERVATION": 2,
    "STATUS_SYNC_OBSERVATION": 3,
    "PEER_COST_DEVIATION": 4,
    "HIGH_UTILISATION": 5,
    "COMPLETION_AMOUNT_MISMATCH": 6,
    "ML_ANOMALY_SCORE": 7,
    "SANCTIONED_WITHOUT_ACTIVITY": 8,
    "EXPENDITURE_WITHOUT_COMPLETION": 9,
    "REPEATED_VENDOR_ENGAGEMENT": 10,
    "EVIDENCE_IMAGE_UNAVAILABLE": 11,
    "MISSING_DESCRIPTION": 12,
}

# Signal taxonomy mapping (§5.2): signal_type -> (dimension, family, category)
SIGNAL_TAXONOMY: Dict[str, Tuple[str, str, str]] = {
    "SANCTIONED_WITHOUT_ACTIVITY": ("Operational", "ACTIVITY_STALL", "Substantive"),
    "SANCTION_DELAY_OBSERVATION": ("Compliance", "TIMELINE_COMPLIANCE", "Substantive"),
    "PEER_COST_DEVIATION": ("Financial", "FINANCIAL_BENCHMARK", "Substantive"),
    "EXPENDITURE_WITHOUT_COMPLETION": ("Operational", "ACTIVITY_STALL", "Substantive"),
    "STATUS_SYNC_OBSERVATION": ("Compliance", "STATUS_CONSISTENCY", "Substantive"),
    "REPEATED_VENDOR_ENGAGEMENT": ("Relationship", "VENDOR_CONCENTRATION", "Substantive"),
    "HIGH_UTILISATION": ("Financial", "FINANCIAL_UTILISATION", "Substantive"),
    "COMPLETION_AMOUNT_MISMATCH": ("Financial", "FINANCIAL_MISMATCH", "Substantive"),
    "EVIDENCE_IMAGE_UNAVAILABLE": ("Evidence", "DOC_COMPLETENESS", "Data-Gap"),
    "MISSING_DESCRIPTION": ("Evidence", "DOC_COMPLETENESS", "Data-Gap"),
    "SAME_DAY_SANCTION_OBSERVATION": ("Compliance", "TIMELINE_COMPLIANCE", "Informational"),
    "ML_ANOMALY_SCORE": ("Financial", "ML_ANOMALY", "ML-Statistical"),
}

SEVERITY_RANK: Dict[str, int] = {
    "VERY_HIGH": 5,
    "HIGH": 4,
    "MEDIUM": 3,
    "LOW": 2,
    "INFO": 1,
}


# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================

def compute_data_coverage(
    source_sanctioned: bool,
    source_expenditure: bool,
    source_completed: bool,
    evidence_image_available: bool,
) -> Tuple[float, DataCoverageDetail]:
    """Computes the 5-component data availability coverage percentage (§12.2).

    Components (20% each):
    1. Sanction Data Available (source_sanctioned)
    2. Expenditure Data Available (source_expenditure)
    3. Completion Data Available (source_completed)
    4. Vendor Data Available (source_expenditure)
    5. Evidence Data Available (source_completed AND evidence_image_available)
    """
    c_sanc = bool(source_sanctioned)
    c_exp = bool(source_expenditure)
    c_comp = bool(source_completed)
    c_vendor = bool(source_expenditure)
    c_evi = bool(source_completed and evidence_image_available)

    pct = (int(c_sanc) + int(c_exp) + int(c_comp) + int(c_vendor) + int(c_evi)) * 20.0

    detail = DataCoverageDetail(
        sanction_data_available=c_sanc,
        expenditure_data_available=c_exp,
        completion_data_available=c_comp,
        vendor_data_available=c_vendor,
        evidence_data_available=c_evi,
        data_coverage_percentage=pct,
    )
    return pct, detail


def determine_dimension_availability(
    source_sanctioned: bool,
    source_expenditure: bool,
    source_completed: bool,
) -> Dict[str, bool]:
    """Determines dimension availability by subpopulation (§11.1 - §11.3).

    - Financial: Available if sanctioned or expenditure data exists.
    - Compliance: Available if sanctioned data exists.
    - Operational: Always available (ACTIVITY_STALL lifecycle assessable).
    - Relationship: Available if expenditure data exists.
    - Evidence: Available if completion data exists.
    """
    s_sanc = bool(source_sanctioned)
    s_exp = bool(source_expenditure)
    s_comp = bool(source_completed)

    return {
        "Financial": s_sanc or s_exp,
        "Compliance": s_sanc,
        "Operational": True,
        "Relationship": s_exp,
        "Evidence": False,
    }


def aggregate_family_pcd(
    signals: List[Dict[str, Any]],
    family_id: str,
) -> Dict[str, Any]:
    """Performs intra-family PCD aggregation (§9.3 - §9.5).

    Deterministic sorting:
    1. Effective strength = severity_score * reliability (desc)
    2. Severity score (desc)
    3. Reliability multiplier (desc)
    4. Signal registry order (asc)
    """
    if family_id == "DOC_COMPLETENESS":
        # Data-gap signals do not generate substantive risk or evidence strength
        summaries = []
        for s in signals:
            st = s["signal_type"]
            sev = s.get("severity", "INFO")
            sev_sc = SEVERITY_SCORES.get(sev, 10.0)
            rel_code = SIGNAL_RELIABILITY.get(st, "R1")
            rel_m = RELIABILITY_MULTIPLIERS.get(rel_code, 1.0)
            summaries.append(
                FiredSignalSummary(
                    signal_id=s.get("signal_id", ""),
                    signal_type=st,
                    category="Data-Gap",
                    severity=sev,
                    severity_score=sev_sc,
                    reliability=rel_code,
                    reliability_multiplier=rel_m,
                    pcd_weight=0.0,
                    pcd_contribution=0.0,
                    explanation=s.get("explanation", ""),
                )
            )
        return {
            "family_id": family_id,
            "dimension": "Evidence",
            "category": "Data-Gap",
            "family_score": 0.0,
            "max_severity": "INFO",
            "max_severity_score": 0.0,
            "max_reliability": "R1",
            "max_reliability_multiplier": 0.0,
            "is_substantive_active": False,
            "fired_signals": summaries,
        }

    # Sort candidates
    candidates = []
    for s in signals:
        st = s["signal_type"]
        sev = s.get("severity", "INFO")
        sev_sc = SEVERITY_SCORES.get(sev, 10.0)
        rel_code = SIGNAL_RELIABILITY.get(st, "R1")
        rel_m = RELIABILITY_MULTIPLIERS.get(rel_code, 1.0)
        eff_str = sev_sc * rel_m
        reg_ord = SIGNAL_REGISTRY_ORDER.get(st, 99)
        candidates.append((eff_str, sev_sc, rel_m, reg_ord, rel_code, sev, s))

    # Sort descending by eff_str, sev_sc, rel_m, ascending by reg_ord
    candidates.sort(key=lambda x: (-x[0], -x[1], -x[2], x[3]))

    fam_score = 0.0
    primary_contrib = 0.0
    summaries = []

    for i, c in enumerate(candidates):
        eff_str, sev_sc, rel_m, reg_ord, rel_code, sev_str, s_obj = c
        if i == 0:
            pcd_w = PCD_WEIGHTS[0]
            primary_contrib = sev_sc * rel_m * pcd_w
            contrib = primary_contrib
        elif i == 1:
            pcd_w = PCD_WEIGHTS[1]
            contrib = sev_sc * rel_m * pcd_w
        else:
            pcd_w = PCD_WEIGHTS[2]
            contrib = sev_sc * rel_m * pcd_w

        fam_score += contrib
        st = s_obj["signal_type"]
        cat = SIGNAL_TAXONOMY[st][2]

        summaries.append(
            FiredSignalSummary(
                signal_id=s_obj.get("signal_id", ""),
                signal_type=st,
                category=cat,
                severity=sev_str,
                severity_score=sev_sc,
                reliability=rel_code,
                reliability_multiplier=rel_m,
                pcd_weight=pcd_w,
                pcd_contribution=round(contrib, 2),
                explanation=s_obj.get("explanation", ""),
            )
        )

    # Apply 5-signal cap: family_score <= max_primary_contribution * 1.6
    fam_score = min(100.0, primary_contrib * 1.60, fam_score)
    fam_score = round(fam_score, 2)

    primary_signal_type = candidates[0][6]["signal_type"]
    dim = SIGNAL_TAXONOMY[primary_signal_type][0]
    cat = SIGNAL_TAXONOMY[primary_signal_type][2]

    max_sev_str = max(candidates, key=lambda x: SEVERITY_RANK.get(x[5], 0))[5]
    max_sev_sc = max(x[1] for x in candidates)
    max_rel_code = max(candidates, key=lambda x: x[2])[4]
    max_rel_m = max(x[2] for x in candidates)

    # Active substantive rule (§13.1): >= 1 signal with severity > INFO
    # and category is Substantive or ML-Statistical
    has_substantive_sev = any(x[1] > 10.0 for x in candidates)
    is_active = has_substantive_sev and (cat in ["Substantive", "ML-Statistical"])

    return {
        "family_id": family_id,
        "dimension": dim,
        "category": cat,
        "family_score": fam_score,
        "max_severity": max_sev_str,
        "max_severity_score": max_sev_sc,
        "max_reliability": max_rel_code,
        "max_reliability_multiplier": max_rel_m,
        "is_substantive_active": is_active,
        "fired_signals": summaries,
    }


def build_global_dependency_graph(
    active_families: List[str],
    family_data: Dict[str, Dict[str, Any]],
) -> Tuple[List[List[str]], Dict[str, str], Dict[str, float]]:
    """Builds the authoritative Global Evidence-Dependency Graph (§8.3).

    Returns:
    - components: List of connected components (lists of family IDs)
    - anchors: Map of component anchor family -> component members
    - family_multipliers: Map of family ID -> multiplier (1.00 for anchor, 0.50 for non-anchor)
    """
    if not active_families:
        return [], {}, {}

    # Adjacency list for active families
    adj: Dict[str, List[str]] = {f: [] for f in active_families}
    for u, v in CORROBORATING_PAIRS:
        if u in adj and v in adj:
            adj[u].append(v)
            adj[v].append(u)

    # Connected components
    visited: Set[str] = set()
    components: List[List[str]] = []

    # Deterministic traversal order
    for f in sorted(active_families, key=lambda x: FAMILY_REGISTRY_ORDER.get(x, 99)):
        if f not in visited:
            comp: List[str] = []
            queue = [f]
            visited.add(f)
            while queue:
                curr = queue.pop(0)
                comp.append(curr)
                # Deterministic neighbor order
                neighbors = sorted(adj[curr], key=lambda x: FAMILY_REGISTRY_ORDER.get(x, 99))
                for neighbor in neighbors:
                    if neighbor not in visited:
                        visited.add(neighbor)
                        queue.append(neighbor)
            components.append(comp)

    # Anchor selection and multiplier assignment
    anchors: Dict[str, str] = {}  # family -> anchor
    family_multipliers: Dict[str, float] = {}

    for comp in components:
        # Sort candidates deterministically per §8.3:
        # 1. family_score desc
        # 2. max_severity_score desc
        # 3. max_reliability_multiplier desc
        # 4. registry order asc
        comp_sorted = sorted(
            comp,
            key=lambda f: (
                -family_data[f]["family_score"],
                -family_data[f]["max_severity_score"],
                -family_data[f]["max_reliability_multiplier"],
                FAMILY_REGISTRY_ORDER.get(f, 99),
            ),
        )
        anchor = comp_sorted[0]
        for f in comp:
            anchors[f] = anchor
            if f == anchor:
                family_multipliers[f] = 1.00
            else:
                family_multipliers[f] = DEPENDENCY_DISCOUNT  # 0.50

    return components, anchors, family_multipliers


def compute_dimension_scores(
    family_data: Dict[str, Dict[str, Any]],
    dimension_availability: Dict[str, bool],
    anchors: Dict[str, str],
) -> Dict[str, Optional[float]]:
    """Computes dimension scores with coverage awareness and dependency handling (§10.2).

    Rules:
    - Unavailable dimension: None
    - Available dimension: min(100.0, sum(effective_family_contribution))
    - Evidence dimension: 0.0 in current prototype (no substantive signals)
    - Effective contribution:
      - 1.00 if family is anchor OR in a different dimension from component anchor
      - 0.50 if family is non-anchor AND in the same dimension as component anchor
    - Non-substantive families (e.g. TIMELINE with only INFO): contributes family score * 1.00
    """
    dimension_scores: Dict[str, Optional[float]] = {}

    for dim_name in ["Financial", "Compliance", "Operational", "Relationship", "Evidence"]:
        if not dimension_availability.get(dim_name, False):
            dimension_scores[dim_name] = None
            continue

        if dim_name == "Evidence":
            # Prototype rule: Evidence score is 0.0 (only data gaps exist)
            dimension_scores[dim_name] = 0.0
            continue

        dim_score = 0.0
        for fam, fdata in family_data.items():
            if fdata["dimension"] == dim_name:
                fam_score = fdata["family_score"]
                if fam_score <= 0.0:
                    continue

                # Check if family is in dependency graph
                if fam in anchors:
                    comp_anchor = anchors[fam]
                    anchor_dim = family_data[comp_anchor]["dimension"]
                    if fam == comp_anchor or anchor_dim != dim_name:
                        dim_score += fam_score * 1.00
                    else:
                        dim_score += fam_score * DEPENDENCY_DISCOUNT
                else:
                    # Isolated family with only INFO or independent
                    dim_score += fam_score * 1.00

        dimension_scores[dim_name] = min(100.0, round(dim_score, 2))

    return dimension_scores


def compute_evidence_strength(
    active_substantive_families: List[str],
    family_multipliers: Dict[str, float],
) -> Tuple[float, str]:
    """Computes Evidence Strength from global connected components (§13.2, §13.3).

    Bands:
    - NONE: count == 0.0
    - LIMITED: 0.5 <= count < 2.0
    - MODERATE: 2.0 <= count < 3.0
    - STRONG: count >= 3.0
    """
    if not active_substantive_families:
        return 0.0, "NONE"

    effective_count = sum(family_multipliers.get(f, 1.0) for f in active_substantive_families)
    effective_count = round(effective_count, 2)

    if effective_count >= 3.0:
        band = "STRONG"
    elif effective_count >= 2.0:
        band = "MODERATE"
    elif effective_count >= 0.5:
        band = "LIMITED"
    else:
        band = "NONE"

    return effective_count, band


def compute_overall_priority(
    dimension_scores: Dict[str, Optional[float]],
    dimension_availability: Dict[str, bool],
) -> Tuple[Optional[float], str]:
    """Computes coverage-aware renormalized Overall Priority and Band (§14.1, §15)."""
    available_dims = [d for d, avail in dimension_availability.items() if avail]
    available_weight_sum = sum(DIMENSION_WEIGHTS[d] for d in available_dims)

    if available_weight_sum <= 0:
        return None, "INSUFFICIENT_DATA"

    weighted_sum = sum(
        (dimension_scores.get(d) or 0.0) * DIMENSION_WEIGHTS[d] for d in available_dims
    )
    priority = round(weighted_sum / available_weight_sum, 2)

    # Priority Bands
    if priority < 30.0:
        band = "LOW"
    elif priority < 50.0:
        band = "MODERATE"
    elif priority < 70.0:
        band = "HIGH"
    else:
        band = "SERIOUS"

    return priority, band


def get_recommended_action(
    priority_band: str,
    evidence_strength: str,
    data_coverage_pct: float,
) -> str:
    """Evaluates the frozen Recommended Action Matrix (§16.1)."""
    if priority_band == "LOW":
        return "Monitor"

    elif priority_band == "MODERATE":
        if evidence_strength == "LIMITED":
            return "Request clarification"
        else:
            return "Request clarification (with signal details)"

    elif priority_band == "HIGH":
        if data_coverage_pct < 40.0:
            return "Data completion + targeted verification"
        elif evidence_strength == "LIMITED":
            return "Targeted verification"
        elif evidence_strength == "MODERATE":
            return "Prioritize field verification"
        elif evidence_strength == "STRONG":
            return "Prioritize field verification (expedited)"
        else:
            return "Targeted verification"

    elif priority_band == "SERIOUS":
        if data_coverage_pct < 40.0:
            return "Data completion + targeted verification"
        elif evidence_strength == "LIMITED":
            return "Targeted verification"
        elif evidence_strength == "MODERATE":
            return "Prioritize field verification"
        elif evidence_strength == "STRONG":
            return "Escalate for audit"
        else:
            return "Targeted verification"

    else:
        return "Data completion"


# ==============================================================================
# CANONICAL WORK RISK FUSION ENGINE
# ==============================================================================

def fuse_work_risk(
    work_id: str,
    source_sanctioned: bool,
    source_expenditure: bool,
    source_completed: bool,
    evidence_image_available: bool,
    monitoring_signals: List[Dict[str, Any]],
    ml_signals: List[Dict[str, Any]],
    ml_score_record: Optional[Dict[str, Any]] = None,
) -> Tuple[RiskProfile, RiskProfileDetail]:
    """Executes the full Stage 5B Risk Fusion pipeline for a single work.

    Returns:
    - RiskProfile (tabular / CSV representation)
    - RiskProfileDetail (full structured explanation per §17)
    """
    # 1. Data Coverage (§12.2)
    coverage_pct, coverage_detail = compute_data_coverage(
        source_sanctioned,
        source_expenditure,
        source_completed,
        evidence_image_available,
    )

    # 2. Dimension Availability (§11.1 - §11.3)
    dim_avail = determine_dimension_availability(
        source_sanctioned,
        source_expenditure,
        source_completed,
    )

    # 3. Consolidate Signals
    all_signals: List[Dict[str, Any]] = list(monitoring_signals)
    ml_present = False
    ml_observation_detail = None

    if ml_signals:
        ml_present = True
        if len(ml_signals) == 1:
            best_ml = ml_signals[0]
        else:
            # Overlap work: max severity rule (§9.2, T23)
            best_ml = max(ml_signals, key=lambda s: SEVERITY_RANK.get(s.get("severity", "INFO"), 0))

        all_signals.append(best_ml)

        ml_observation_detail = {
            "ml_signal_id": best_ml.get("signal_id"),
            "severity": best_ml.get("severity"),
            "observed_value": best_ml.get("observed_value"),
            "explanation": best_ml.get("explanation"),
            "raw_scores": ml_score_record,
        }

    total_signal_count = len(all_signals)

    # 4. Group by Evidence Family
    family_signal_groups: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for sig in all_signals:
        st = sig["signal_type"]
        if st in SIGNAL_TAXONOMY:
            fam = SIGNAL_TAXONOMY[st][1]
            family_signal_groups[fam].append(sig)

    # 5. Intra-Family PCD Aggregation (§9.3 - §9.5)
    family_data: Dict[str, Dict[str, Any]] = {}
    active_substantive_families: List[str] = []

    for fam, sigs in family_signal_groups.items():
        fdata = aggregate_family_pcd(sigs, fam)
        family_data[fam] = fdata
        if fdata["is_substantive_active"]:
            active_substantive_families.append(fam)

    # 6. Global Evidence-Dependency Graph (§8.3)
    components, anchors, family_multipliers = build_global_dependency_graph(
        active_substantive_families,
        family_data,
    )

    # Build component models
    component_models: List[DependencyGraphComponent] = []
    for idx, comp in enumerate(components, start=1):
        anchor_f = anchors[comp[0]]
        anchor_score = family_data[anchor_f]["family_score"]
        mults = {f: family_multipliers[f] for f in comp}
        component_models.append(
            DependencyGraphComponent(
                component_id=idx,
                anchor_family=anchor_f,
                anchor_score=anchor_score,
                member_families=comp,
                multipliers=mults,
            )
        )

    # Build family contribution models
    contributing_families: Dict[str, EvidenceFamilyContribution] = {}
    for fam, fdata in family_data.items():
        is_anchor = (fam in anchors) and (anchors[fam] == fam)
        mult = family_multipliers.get(fam, 1.00)
        eff_contrib = round(fdata["family_score"] * mult, 2)

        contributing_families[fam] = EvidenceFamilyContribution(
            family_id=fam,
            dimension=fdata["dimension"],
            category=fdata["category"],
            fired_signal_count=len(fdata["fired_signals"]),
            max_severity=fdata["max_severity"],
            max_severity_score=fdata["max_severity_score"],
            max_reliability=fdata["max_reliability"],
            max_reliability_multiplier=fdata["max_reliability_multiplier"],
            family_score=fdata["family_score"],
            is_anchor=is_anchor,
            multiplier=mult,
            effective_contribution=eff_contrib,
            fired_signals=fdata["fired_signals"],
        )

    # 7. Dimension Scores (§10.2)
    dim_scores = compute_dimension_scores(family_data, dim_avail, anchors)

    # Build DimensionScoreDetail models
    dimension_models: Dict[str, DimensionScoreDetail] = {}
    for dname, w in DIMENSION_WEIGHTS.items():
        avail = dim_avail[dname]
        score_val = dim_scores[dname]

        # Assessable families
        if dname == "Financial":
            assessable = ["FINANCIAL_BENCHMARK", "FINANCIAL_UTILISATION", "FINANCIAL_MISMATCH", "ML_ANOMALY"]
        elif dname == "Compliance":
            assessable = ["TIMELINE_COMPLIANCE", "STATUS_CONSISTENCY"]
        elif dname == "Operational":
            assessable = ["ACTIVITY_STALL"]
        elif dname == "Relationship":
            assessable = ["VENDOR_CONCENTRATION"]
        else:
            assessable = ["DOC_COMPLETENESS"]

        contrib_fams = [
            fam for fam, fdata in family_data.items() if fdata["dimension"] == dname and fdata["family_score"] > 0
        ]

        dimension_models[dname] = DimensionScoreDetail(
            dimension_name=dname,
            weight=w,
            available=avail,
            score=score_val,
            assessable_families=assessable,
            contributing_families=contrib_fams,
        )

    # 8. Evidence Strength (§13.2, §13.3)
    eff_count, strength_band = compute_evidence_strength(
        active_substantive_families,
        family_multipliers,
    )

    # 9. Overall Priority (§14.1, §15)
    overall_priority, priority_band = compute_overall_priority(dim_scores, dim_avail)

    # 10. Recommended Action (§16.1)
    recommended_action = get_recommended_action(priority_band, strength_band, coverage_pct)

    # Top signals summary
    top_signals: List[str] = []
    for s in all_signals:
        st = s.get("signal_type", "")
        sev = s.get("severity", "")
        top_signals.append(f"{st} ({sev})")

    profile = RiskProfile(
        work_id=work_id,
        canonical_work_id=work_id,
        overall_priority=overall_priority,
        priority_band=priority_band,
        evidence_strength=strength_band,
        data_coverage_pct=coverage_pct,
        financial_score=dim_scores["Financial"],
        compliance_score=dim_scores["Compliance"],
        operational_score=dim_scores["Operational"],
        relationship_score=dim_scores["Relationship"],
        evidence_score=dim_scores["Evidence"],
        recommended_action=recommended_action,
        active_family_count=len(active_substantive_families),
        effective_independent_count=eff_count,
        total_signal_count=total_signal_count,
        ml_observation_present=ml_present,
    )

    detail = RiskProfileDetail(
        work_id=work_id,
        overall_priority=overall_priority,
        priority_band=priority_band,
        evidence_strength=strength_band,
        data_coverage_pct=coverage_pct,
        recommended_action=recommended_action,
        dimensions=dimension_models,
        data_coverage_detail=coverage_detail,
        active_substantive_families=active_substantive_families,
        effective_independent_count=eff_count,
        dependency_graph_components=component_models,
        contributing_families=contributing_families,
        ml_observation_present=ml_present,
        ml_observation_detail=ml_observation_detail,
        top_signals_summary=top_signals,
    )

    return profile, detail

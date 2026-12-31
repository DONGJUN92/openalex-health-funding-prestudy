"""
Offline Empirical Summary Printer for the OpenAlex Health Funding Pre-Study.

Reads the committed snapshot JSON files (`data/openalex_funding_prestudy.json` and
`data/openalex_deep_verification.json`) and prints all formatted tables, rates,
provenance breakdowns, geographic visibility gaps, funder topic-missingness benchmarks,
and concrete QA edge cases without making any network calls.

Dependencies:
    Python 3.10+ standard library only (zero third-party packages).
"""

from __future__ import annotations

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def resolve_data_file(filename: str) -> Path:
    """Locate a data JSON file relative to current working directory or repo root."""
    cwd_candidate = Path("data") / filename
    if cwd_candidate.exists():
        return cwd_candidate
    return REPO_ROOT / "data" / filename


def pct(numerator: int | float | None, denominator: int | float | None) -> str:
    """Format a safe percentage string to two decimal places."""
    if numerator is None or not denominator:
        return "N/A"
    return f"{100.0 * numerator / denominator:.2f}%"


def main() -> None:
    """Load verified pre-study JSON artifacts and print complete summary statistics."""
    prestudy_path = resolve_data_file("openalex_funding_prestudy.json")
    deep_path = resolve_data_file("openalex_deep_verification.json")

    with prestudy_path.open(encoding="utf-8") as fh:
        d = json.load(fh)

    p1 = d["pillar1_scale"]
    at = p1["awards_total"]
    wt = p1["works_total"]

    print(f"Loaded snapshot timestamp (UTC): {d.get('timestamp_utc')}")
    print("\n=== PILLAR 1: OVERALL SCALE & ENTITY LINKAGES ===")
    for k, v in p1.items():
        if isinstance(v, list):
            print(f"  {k}: {[(x['key'], x['count']) for x in v[:10]]}")
        else:
            print(f"  {k}: {v:,}" if isinstance(v, int) else f"  {k}: {v}")

    topicless_total = at - p1["awards_with_any_topic"]
    print(
        f"  -> Awards with ANY topic: {p1['awards_with_any_topic']:,} / {at:,} "
        f"({pct(p1['awards_with_any_topic'], at)})"
    )
    print(f"  -> Awards WITHOUT topic: {topicless_total:,} ({pct(topicless_total, at)})")
    print(
        f"  -> Awards with funded_outputs>0: {p1['awards_with_funded_outputs']:,} "
        f"({pct(p1['awards_with_funded_outputs'], at)})"
    )
    print(
        f"  -> Awards with start_year: {p1['awards_with_start_year']:,} "
        f"({pct(p1['awards_with_start_year'], at)})"
    )
    print(f"  -> Awards with DOI: {p1['awards_with_doi']:,} ({pct(p1['awards_with_doi'], at)})")
    print(
        f"  -> Works with awards: {p1['works_with_awards']:,} / {wt:,} "
        f"({pct(p1['works_with_awards'], wt)})"
    )
    print(
        f"  -> Works with funders: {p1['works_with_funders']:,} / {wt:,} "
        f"({pct(p1['works_with_funders'], wt)})"
    )
    print(
        f"  -> Health Works (any) with awards: {p1['works_health_any_with_awards']:,} / "
        f"{p1['works_health_any_topic']:,} "
        f"({pct(p1['works_health_any_with_awards'], p1['works_health_any_topic'])})"
    )
    print(
        f"  -> Health Works (any) with funders: {p1['works_health_any_with_funders']:,} / "
        f"{p1['works_health_any_topic']:,} "
        f"({pct(p1['works_health_any_with_funders'], p1['works_health_any_topic'])})"
    )
    print(
        f"  -> Health Works (primary) with awards: {p1['works_health_primary_with_awards']:,} / "
        f"{p1['works_health_primary_topic']:,} "
        f"({pct(p1['works_health_primary_with_awards'], p1['works_health_primary_topic'])})"
    )
    print(
        f"  -> Health Works (primary) with funders: {p1['works_health_primary_with_funders']:,} / "
        f"{p1['works_health_primary_topic']:,} "
        f"({pct(p1['works_health_primary_with_funders'], p1['works_health_primary_topic'])})"
    )

    print("\n=== PILLAR 2: AMOUNT / CURRENCY / PROVENANCE ===")
    p2 = d["pillar2_amount_currency_provenance"]
    ht = p2["health_awards_total"]
    all_missing_amt = at - p2["all_awards_amount_gt_0"] - p2["all_awards_amount_eq_0"]
    h_missing_amt = ht - p2["health_awards_amount_gt_0"] - p2["health_awards_amount_eq_0"]

    print(f"  ALL Awards ({at:,}):")
    print(f"    amount>0: {p2['all_awards_amount_gt_0']:,} ({pct(p2['all_awards_amount_gt_0'], at)})")
    print(f"    amount==0: {p2['all_awards_amount_eq_0']:,} ({pct(p2['all_awards_amount_eq_0'], at)})")
    print(f"    amount NULL/missing: {all_missing_amt:,} ({pct(all_missing_amt, at)})")
    print(
        f"    currency!null: {p2['all_awards_currency_not_null']:,} "
        f"({pct(p2['all_awards_currency_not_null'], at)})"
    )
    print(
        f"    amount_usd>0: {p2['all_awards_amount_usd_gt_0']:,} "
        f"({pct(p2['all_awards_amount_usd_gt_0'], at)})"
    )
    print(f"    amount>0 & amount_usd NULL: {p2['all_awards_amount_gt_0_but_usd_null']:,}")
    print(f"    currency!null & amount NULL: {p2['all_awards_currency_not_null_but_amount_null']:,}")

    print(f"  HEALTH Awards (topics.domain.id:4 = {ht:,}):")
    print(
        f"    amount>0: {p2['health_awards_amount_gt_0']:,} "
        f"({pct(p2['health_awards_amount_gt_0'], ht)})"
    )
    print(
        f"    amount==0: {p2['health_awards_amount_eq_0']:,} "
        f"({pct(p2['health_awards_amount_eq_0'], ht)})"
    )
    print(f"    amount NULL: {h_missing_amt:,} ({pct(h_missing_amt, ht)})")
    print(
        f"    currency!null: {p2['health_awards_currency_not_null']:,} "
        f"({pct(p2['health_awards_currency_not_null'], ht)})"
    )
    print(
        f"    amount_usd>0: {p2['health_awards_amount_usd_gt_0']:,} "
        f"({pct(p2['health_awards_amount_usd_gt_0'], ht)})"
    )
    print(f"    amount>0 & amount_usd NULL: {p2['health_awards_amount_gt_0_but_usd_null']:,}")
    print(
        f"    funded_outputs>0: {p2['health_awards_funded_outputs_gt_0']:,} "
        f"({pct(p2['health_awards_funded_outputs_gt_0'], ht)})"
    )
    print(
        f"    has_parent: {p2['health_awards_has_parent']:,} "
        f"({pct(p2['health_awards_has_parent'], ht)}), "
        f"has_sub_awards: {p2['health_awards_has_sub_awards']:,} "
        f"({pct(p2['health_awards_has_sub_awards'], ht)})"
    )
    print(
        f"    research_scope: {[(x['key'], x['count']) for x in p2['health_awards_research_scope']]}"
    )
    print(
        f"    currencies top 15: "
        f"{[(x['key'], x['count']) for x in p2['health_awards_currency_dist'][:15]]}"
    )
    print(f"    usd_basis: {[(x['key'], x['count']) for x in p2['health_awards_usd_basis']]}")

    all_amt = {x["key"]: x["count"] for x in p2["provenance_all_with_amount"]}
    h_tot = {x["key"]: x["count"] for x in p2["provenance_health"]}
    h_amt = {x["key"]: x["count"] for x in p2["provenance_health_with_amount"]}
    print("\n  --- PROVENANCE ALL TOP 20 ---")
    for x in p2["provenance_all"][:20]:
        k, c = x["key"], x["count"]
        aa, hc, ha = all_amt.get(k, 0), h_tot.get(k, 0), h_amt.get(k, 0)
        print(
            f"    {k:28s} | all={c:9,d} ({pct(c, at):>6s}) | "
            f"all_amt>0={aa:9,d} ({pct(aa, c):>6s}) | "
            f"health={hc:8,d} | h_amt>0={ha:8,d} ({pct(ha, hc):>6s})"
        )

    print("\n  --- PROVENANCE HEALTH TOP 25 ---")
    for x in p2["provenance_health"][:25]:
        k, hc = x["key"], x["count"]
        ha = h_amt.get(k, 0)
        print(
            f"    {k:28s} | health={hc:8,d} ({pct(hc, ht):>6s}) | "
            f"h_amt>0={ha:8,d} ({pct(ha, hc):>6s})"
        )

    print("\n=== PILLAR 3: HEALTH BOUNDARY (35.69% OUTSIDE HEALTH SCIENCES) ===")
    p3 = d["pillar3_health_boundary"]
    bt = p3["awards_boundary_domain4_primary_not4"]
    print(f"  topics.domain.id:4 = {p3['awards_topics_domain_4']:,}")
    print(
        f"  primary_topic.domain.id:4 = {p3['awards_primary_domain_4']:,} "
        f"({pct(p3['awards_primary_domain_4'], p3['awards_topics_domain_4'])})"
    )
    print(
        f"  boundary (topics=4, primary!=4) = {bt:,} "
        f"({pct(bt, p3['awards_topics_domain_4'])}) | "
        f"with amount>0: {p3['boundary_with_amount_gt_0']:,} "
        f"({pct(p3['boundary_with_amount_gt_0'], bt)})"
    )
    print(
        f"  SDG 3 total = {p3['awards_sdg3_total']:,}, "
        f"SDG 3 NOT domain 4 = {p3['awards_sdg3_not_domain4']:,}, "
        f"Union est = {p3['awards_domain4_or_sdg3_est']:,}"
    )
    print(
        f"  Biomed Life fields (13,24,28,30) NOT domain 4 = "
        f"{p3['awards_biomed_life_fields_not_domain4']:,} "
        f"(primary only: {p3['awards_biomed_life_fields_primary_not_domain4']:,})"
    )
    print(
        "  Core Health by primary_field:",
        [(x["key_display_name"], x["count"]) for x in p3["core_health_by_primary_field"]],
    )
    print(
        "  Boundary by primary_domain:",
        [
            (x["key_display_name"], x["count"], pct(x["count"], bt))
            for x in p3["boundary_by_primary_domain"]
        ],
    )
    print("  Boundary by primary_field top 15:")
    for x in p3["boundary_by_primary_field"][:15]:
        print(f"    {x['key_display_name']:45s} | {x['count']:7,d} ({pct(x['count'], bt)})")
    print("  Boundary by primary_topic top 15:")
    for x in p3["boundary_by_primary_topic_top25"][:15]:
        print(f"    {x['key_display_name']:55s} | {x['count']:6,d}")

    print("\n=== PILLAR 4: TOP FUNDERS ===")
    p4 = d["pillar4_funders"]
    extra = d.get("extra_enrichment") or {}
    fmeta = extra.get("health_awards_top35_funder_meta") or {}
    hf_amt = {x["key"]: x["count"] for x in p4["top_funders_health_awards_with_amount"]}
    print(
        f"  Health awards funder.ror=null: {p4['health_awards_funder_ror_null']:,} "
        f"({pct(p4['health_awards_funder_ror_null'], ht)})"
    )
    if extra.get("health_awards_funder_id_null") is not None:
        print(f"  Health awards funder.id=null: {extra['health_awards_funder_id_null']:,}")
    print("  TOP 25 HEALTH FUNDERS (in /awards with topics.domain.id:4):")
    cum = 0
    for i, x in enumerate(p4["top_funders_health_awards"][:25], 1):
        k, c = x["key"], x["count"]
        cum += c
        ha = hf_amt.get(k, 0)
        cc = str(fmeta.get(k, {}).get("country_code") or "?")
        print(
            f"    {i:2d}. [{cc:2s}] {x['key_display_name'][:48]:48s} | "
            f"{c:7,d} ({pct(c, ht):>5s}, cum {pct(cum, ht):>5s}) | "
            f"amt>0={ha:7,d} ({pct(ha, c):>6s})"
        )

    print("\n=== PILLAR 5: GEOGRAPHY & VISIBILITY GAP ===")
    p5 = d["pillar5_geography_equity"]
    print(
        "  has_recipient_country (health):",
        [(x["key"], x["count"], pct(x["count"], ht)) for x in p5["health_has_recipient_country"]],
    )
    print(
        "  recipient_countries.basis:",
        [(x["key"], x["count"]) for x in p5["health_recipient_country_basis"]],
    )
    print(
        f"  inst_awarded_country NULL: {p5['health_inst_awarded_country_null']:,} "
        f"({pct(p5['health_inst_awarded_country_null'], ht)})"
    )
    print(
        f"  DISCREPANCY: inst_awarded present BUT has_recipient_country=false: "
        f"{p5['health_inst_present_but_recipient_country_false']:,} "
        f"({pct(p5['health_inst_present_but_recipient_country_false'], ht)})"
    )
    print(
        f"  DISCREPANCY: has_recipient_country=true BUT inst_awarded NULL: "
        f"{p5['health_recipient_country_true_but_inst_null']:,} "
        f"({pct(p5['health_recipient_country_true_but_inst_null'], ht)})"
    )

    print(
        "\n  CONTINENT COMPARISON (Health Works vs Works+Awards vs "
        "Awards inst_awarded vs recipient_countries):"
    )
    w_all = {x["key_display_name"]: x["count"] for x in p5["works_health_by_continent"]}
    w_awd = {
        x["key_display_name"]: x["count"] for x in p5["works_health_with_awards_by_continent"]
    }
    a_inst = {x["key_display_name"]: x["count"] for x in p5["health_inst_awarded_continent"]}
    a_rec = {x["key_display_name"]: x["count"] for x in p5["health_recipient_continent"]}
    w_all_tot = sum(w_all.values())
    a_inst_tot = sum(a_inst.values())
    a_rec_tot = sum(a_rec.values())
    for cont, slug in [
        ("North America", "north_america"),
        ("Europe", "europe"),
        ("Asia", "asia"),
        ("Oceania", "oceania"),
        ("South America", "south_america"),
        ("Africa", "africa"),
    ]:
        wa = w_all.get(cont, 0)
        ww = w_awd.get(cont, 0)
        ai = a_inst.get(cont, 0)
        ar = a_rec.get(cont, 0)
        aia = p5.get(f"health_inst_cont_{slug}_with_amount", 0)
        print(
            f"    {cont:14s} | Works={wa:10,d} ({pct(wa, w_all_tot):>5s}) | "
            f"Works+Awd={ww:9,d} (rate {pct(ww, wa):>5s}) | "
            f"AwardInst={ai:8,d} ({pct(ai, a_inst_tot):>5s}) | "
            f"InstAmt>0={aia:8,d} | RecipCont={ar:8,d} ({pct(ar, a_rec_tot):>5s})"
        )

    print("\n=== PILLAR 6: TEMPORAL TRENDS & QA EDGE CASES ===")
    p6 = d["pillar6_temporal_and_qa"]
    ha_yr = {x["key"]: x["count"] for x in p6["health_awards_by_start_year"]}
    ha_amt_yr = {x["key"]: x["count"] for x in p6["health_awards_with_amount_by_start_year"]}
    print("  HEALTH AWARDS BY START_YEAR (2015-2027):")
    for yr in range(2015, 2028):
        sy = str(yr)
        c, ca = ha_yr.get(sy, 0), ha_amt_yr.get(sy, 0)
        print(f"    {yr}: total={c:7,d} | amount>0={ca:7,d} ({pct(ca, c):>6s})")

    wh_yr = {x["key"]: x["count"] for x in p6["works_health_by_year"]}
    wha_yr = {x["key"]: x["count"] for x in p6["works_health_with_awards_by_year"]}
    print("  HEALTH WORKS WITH AWARDS BY PUBLICATION_YEAR (2015-2026):")
    for yr in range(2015, 2027):
        sy = str(yr)
        c, ca = wh_yr.get(sy, 0), wha_yr.get(sy, 0)
        print(f"    {yr}: works={c:9,d} | with_awards={ca:8,d} ({pct(ca, c):>6s})")

    print(
        "\n  QA: amount>0 & amount_usd NULL by currency:",
        [(x["key"], x["count"]) for x in p6["qa_amount_gt0_usd_null_by_currency"][:10]],
    )
    print(
        "  QA: amount>0 & amount_usd NULL by start_year:",
        [(x["key"], x["count"]) for x in p6["qa_amount_gt0_usd_null_by_year"][:10]],
    )
    print(
        "  QA: non-research (is_research=false) in health by provenance:",
        [(x["key"], x["count"]) for x in p6["qa_non_research_in_health_by_provenance"][:10]],
    )
    print("\n  QA SAMPLES - Non-research in health:")
    for s in p6["qa_sample_non_research_in_health"][:3]:
        print(
            "   ",
            s["id"],
            "|",
            s["provenance"],
            "|",
            s["display_name"],
            "|",
            s["amount"],
            s["currency"],
            "|",
            s["research_scope"],
        )
    print("\n  QA SAMPLES - Parent with sub-awards:")
    for s in p6["qa_sample_parent_with_subawards"][:3]:
        print(
            "   ",
            s["id"],
            "|",
            s["provenance"],
            "| sub_awards:",
            s["sub_awards_count"],
            "|",
            s["display_name"],
            "| amt_usd:",
            s["amount_usd"],
        )
    print("\n  QA SAMPLES - amount>0 but amount_usd NULL:")
    for s in p6["qa_sample_amount_gt0_usd_null"][:3]:
        print(
            "   ",
            s["id"],
            "|",
            s["provenance"],
            "| yr:",
            s["start_year"],
            "|",
            s["amount"],
            s["currency"],
            "|",
            s["display_name"],
        )

    print("\n  BOUNDARY SAMPLES (35.69% Outside Health Sciences):")
    for cat, items in p3["boundary_concrete_samples"].items():
        print(f"  [{cat}]")
        for s in items[:2]:
            print(
                f"    - {s['id']} ({s['funder_name']}, {s['amount']} {s['currency']}, "
                f"{s['provenance']}): {s['display_name']}"
            )
            print(
                f"      Primary: {s['primary_topic']['domain']} > "
                f"{s['primary_topic']['field']} > {s['primary_topic']['name']} "
                f"(score={s['primary_topic']['score']})"
            )
            print(
                f"      Health topics: {[(t['name'], t['score']) for t in s['health_topics']]}"
            )

    if deep_path.exists():
        with deep_path.open(encoding="utf-8") as dfh:
            dv = json.load(dfh)
        print("\n=== DEEP VERIFICATION: TOPIC-LESS RECOVERY & GLOBAL FUNDER BENCHMARK ===")
        tl_out = dv.get("topicless_with_funded_outputs", 0)
        tl_amt = dv.get("topicless_with_amount", 0)
        print(
            f"  Topic-less awards ({topicless_total:,}) with funded_outputs>0: "
            f"{tl_out:,} ({pct(tl_out, topicless_total)}) | with amount>0: {tl_amt:,}"
        )
        print("  Major Global / Regional Funders Topic-Missingness:")
        for row in dv.get("major_funders_benchmark", []):
            tot = row["awards_total"]
            nt = row["no_topic"]
            print(
                f"    [{str(row['country'] or '--'):2s}] {row['name'][:42]:42s} ({row['id']}) | "
                f"total={tot:7,d} | health_topic={row['health_topic']:6,d} | "
                f"no_topic={nt:7,d} ({pct(nt, tot):>6s})"
            )


if __name__ == "__main__":
    main()

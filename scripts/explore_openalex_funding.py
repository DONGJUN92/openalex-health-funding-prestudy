"""
OpenAlex Funding Metadata Empirical Pre-Study Profiler.

Queries live OpenAlex REST API endpoints (/awards, /funders, /works) across six
analytical pillars to establish verified baseline counts, missingness cliffs,
interdisciplinary health boundary edge cases (the 35.69% boundary cohort), funder
hierarchy fragmentation, geographic metadata desynchronization, and concrete QA
anomalies.

Dependencies:
    Python 3.10+ standard library only (zero third-party packages).

Environment Variables (optional):
    OPENALEX_MAILTO / OPENALEX_EMAIL : Contact email for the OpenAlex polite pool User-Agent.
    OPENALEX_API_KEY                 : OpenAlex API key (if using authenticated rate limits).
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE_URL = "https://api.openalex.org"
REPO_ROOT = Path(__file__).resolve().parent.parent


def build_headers() -> dict[str, str]:
    """Construct polite User-Agent and optional API key headers."""
    mailto = (
        os.getenv("OPENALEX_MAILTO")
        or os.getenv("OPENALEX_EMAIL")
        or "holiymusic@kaist.ac.kr"
    ).strip()
    headers = {
        "User-Agent": f"OpenAlex-HealthFunding-PreStudy/1.0 (mailto:{mailto})",
        "Accept": "application/json",
    }
    api_key = (os.getenv("OPENALEX_API_KEY") or "").strip()
    if api_key:
        headers["api_key"] = api_key
    return headers


HEADERS = build_headers()
stats_meta: dict[str, object] = {"requests": 0, "total_cost_usd": 0.0, "errors": []}


def api_get(endpoint: str, params: dict[str, object] | None = None, retries: int = 3) -> dict:
    """Execute a resilient GET request against the OpenAlex REST API."""
    req_params: dict[str, object] = dict(params or {})
    api_key = (os.getenv("OPENALEX_API_KEY") or "").strip()
    if api_key and "api_key" not in req_params:
        req_params["api_key"] = api_key

    query = urllib.parse.urlencode(req_params, safe=":,!><|/.")
    url = f"{BASE_URL}/{endpoint}" + (f"?{query}" if query else "")
    redacted_url = url.replace(api_key, "***") if api_key else url

    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                stats_meta["requests"] = int(stats_meta["requests"]) + 1
                cost = data.get("meta", {}).get("cost_usd", 0.0) or 0.0
                stats_meta["total_cost_usd"] = float(stats_meta["total_cost_usd"]) + float(cost)
                time.sleep(0.12)
                return data
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")[:400]
            if exc.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                time.sleep(1.5 * (attempt + 1))
                continue
            errors_list = stats_meta["errors"]
            assert isinstance(errors_list, list)
            errors_list.append({"url": redacted_url, "code": exc.code, "body": body})
            return {"_error": exc.code, "_body": body, "_url": redacted_url}
        except Exception as exc:  # noqa: BLE001
            if attempt < retries - 1:
                time.sleep(1.5 * (attempt + 1))
                continue
            errors_list = stats_meta["errors"]
            assert isinstance(errors_list, list)
            errors_list.append({"url": redacted_url, "error": str(exc)})
            return {"_error": str(exc), "_url": redacted_url}
    return {"_error": "max_retries", "_url": redacted_url}


def get_count(endpoint: str, flt: str | None = None) -> int | None:
    """Return exact meta.count for an OpenAlex endpoint and optional filter string."""
    params: dict[str, object] = {"per-page": 1}
    if flt:
        params["filter"] = flt
    res = api_get(endpoint, params)
    return res.get("meta", {}).get("count")


def get_group_by(endpoint: str, group_by: str, flt: str | None = None) -> list[dict]:
    """Return up to 200 group_by buckets for an OpenAlex endpoint."""
    params: dict[str, object] = {"group_by": group_by, "per-page": 200}
    if flt:
        params["filter"] = flt
    res = api_get(endpoint, params)
    return res.get("group_by", [])


def slim_award(award: dict) -> dict:
    """Extract compact, audit-relevant fields from a raw OpenAlex award entity."""
    funder = award.get("funder") or {}
    pt = award.get("primary_topic") or {}
    insts = award.get("institution_awarded") or []
    return {
        "id": award.get("id"),
        "display_name": award.get("display_name"),
        "funder_award_id": award.get("funder_award_id"),
        "funder_id": funder.get("id"),
        "funder_name": funder.get("display_name"),
        "funder_ror": funder.get("ror"),
        "provenance": award.get("provenance"),
        "amount": award.get("amount"),
        "currency": award.get("currency"),
        "amount_usd": award.get("amount_usd"),
        "amount_usd_basis": award.get("amount_usd_basis"),
        "start_year": award.get("start_year"),
        "end_year": award.get("end_year"),
        "funding_type": award.get("funding_type"),
        "research_scope": award.get("research_scope"),
        "funded_outputs_count": award.get("funded_outputs_count"),
        "sub_awards_count": award.get("sub_awards_count"),
        "parent_awards_count": len(award.get("parent_awards") or []),
        "recipient_countries": award.get("recipient_countries"),
        "institution_awarded_countries": [
            i.get("country_code") for i in insts if isinstance(i, dict)
        ],
        "primary_topic": {
            "id": pt.get("id"),
            "name": pt.get("display_name"),
            "score": pt.get("score"),
            "field": (pt.get("field") or {}).get("display_name"),
            "domain": (pt.get("domain") or {}).get("display_name"),
        },
        "health_topics": [
            {
                "id": t.get("id"),
                "name": t.get("display_name"),
                "score": t.get("score"),
                "field": (t.get("field") or {}).get("display_name"),
            }
            for t in (award.get("topics") or [])
            if ((t.get("domain") or {}).get("id") or "").endswith("/4")
        ],
    }


def main() -> None:
    """Run all six pre-study empirical profiling pillars and save JSON output."""
    out: dict[str, dict] = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "pillar1_scale": {},
        "pillar2_amount_currency_provenance": {},
        "pillar3_health_boundary": {},
        "pillar4_funders": {},
        "pillar5_geography_equity": {},
        "pillar6_temporal_and_qa": {},
        "extra_enrichment": {},
    }

    print("[1/6] Pillar 1: Overall Scale & Entity Linkages...")
    p1 = out["pillar1_scale"]
    p1["awards_total"] = get_count("awards")
    p1["awards_with_funded_outputs"] = get_count("awards", "funded_outputs_count:>0")
    p1["awards_with_primary_topic"] = get_count("awards", "primary_topic.id:!null")
    p1["awards_with_any_topic"] = get_count("awards", "topics.id:!null")
    p1["awards_with_start_year"] = get_count("awards", "start_year:!null")
    p1["awards_with_doi"] = get_count("awards", "doi:!null")
    p1["awards_has_parent"] = get_count("awards", "has_parent_award:true")
    p1["awards_has_sub_awards"] = get_count("awards", "sub_awards_count:>0")
    p1["awards_research_scope_is_research"] = get_group_by("awards", "research_scope.is_research")
    p1["awards_research_scope_basis"] = get_group_by("awards", "research_scope.basis")

    p1["funders_total"] = get_count("funders")
    p1["funders_with_awards"] = get_count("funders", "awards_count:>0")
    p1["funders_with_works"] = get_count("funders", "works_count:>0")
    p1["funders_with_country"] = get_count("funders", "country_code:!null")

    p1["works_total"] = get_count("works")
    p1["works_with_awards"] = get_count("works", "awards.id:!null")
    p1["works_with_funders"] = get_count("works", "funders.id:!null")
    p1["works_health_any_topic"] = get_count("works", "topics.domain.id:4")
    p1["works_health_any_with_awards"] = get_count("works", "topics.domain.id:4,awards.id:!null")
    p1["works_health_any_with_funders"] = get_count("works", "topics.domain.id:4,funders.id:!null")
    p1["works_health_primary_topic"] = get_count("works", "primary_topic.domain.id:4")
    p1["works_health_primary_with_awards"] = get_count(
        "works", "primary_topic.domain.id:4,awards.id:!null"
    )
    p1["works_health_primary_with_funders"] = get_count(
        "works", "primary_topic.domain.id:4,funders.id:!null"
    )

    print("[2/6] Pillar 2: Amount, Currency, USD Conversion & Provenance...")
    p2 = out["pillar2_amount_currency_provenance"]
    p2["all_awards_amount_gt_0"] = get_count("awards", "amount:>0")
    p2["all_awards_amount_eq_0"] = get_count("awards", "amount:0")
    p2["all_awards_amount_usd_gt_0"] = get_count("awards", "amount_usd:>0")
    p2["all_awards_currency_not_null"] = get_count("awards", "currency:!null")
    p2["all_awards_amount_gt_0_but_usd_null"] = get_count("awards", "amount:>0,amount_usd:null")
    p2["all_awards_currency_not_null_but_amount_null"] = get_count(
        "awards", "currency:!null,amount:null"
    )
    p2["all_awards_currency_dist"] = get_group_by("awards", "currency")[:25]
    p2["all_awards_usd_basis"] = get_group_by("awards", "amount_usd_basis")

    hf = "topics.domain.id:4"
    p2["health_awards_total"] = get_count("awards", hf)
    p2["health_awards_amount_gt_0"] = get_count("awards", f"{hf},amount:>0")
    p2["health_awards_amount_eq_0"] = get_count("awards", f"{hf},amount:0")
    p2["health_awards_amount_usd_gt_0"] = get_count("awards", f"{hf},amount_usd:>0")
    p2["health_awards_currency_not_null"] = get_count("awards", f"{hf},currency:!null")
    p2["health_awards_amount_gt_0_but_usd_null"] = get_count(
        "awards", f"{hf},amount:>0,amount_usd:null"
    )
    p2["health_awards_currency_dist"] = get_group_by("awards", "currency", hf)[:20]
    p2["health_awards_usd_basis"] = get_group_by("awards", "amount_usd_basis", hf)
    p2["health_awards_funded_outputs_gt_0"] = get_count(
        "awards", f"{hf},funded_outputs_count:>0"
    )
    p2["health_awards_has_parent"] = get_count("awards", f"{hf},has_parent_award:true")
    p2["health_awards_has_sub_awards"] = get_count("awards", f"{hf},sub_awards_count:>0")
    p2["health_awards_research_scope"] = get_group_by(
        "awards", "research_scope.is_research", hf
    )

    p2["provenance_all"] = get_group_by("awards", "provenance")[:35]
    p2["provenance_all_with_amount"] = get_group_by("awards", "provenance", "amount:>0")[:35]
    p2["provenance_health"] = get_group_by("awards", "provenance", hf)[:35]
    p2["provenance_health_with_amount"] = get_group_by(
        "awards", "provenance", f"{hf},amount:>0"
    )[:35]

    print("[3/6] Pillar 3: Health Topic Boundary (35.69% Outside Health Sciences)...")
    p3 = out["pillar3_health_boundary"]
    p3["awards_topics_domain_4"] = p2["health_awards_total"]
    p3["awards_primary_domain_4"] = get_count("awards", "primary_topic.domain.id:4")
    p3["awards_boundary_domain4_primary_not4"] = get_count(
        "awards", "topics.domain.id:4,primary_topic.domain.id:!4"
    )
    p3["awards_sdg3_total"] = get_count(
        "awards", "sustainable_development_goals.id:https://metadata.un.org/sdg/3"
    )
    p3["awards_sdg3_not_domain4"] = get_count(
        "awards",
        "sustainable_development_goals.id:https://metadata.un.org/sdg/3,topics.domain.id:!4",
    )
    p3["awards_domain4_or_sdg3_est"] = (p3["awards_topics_domain_4"] or 0) + (
        p3["awards_sdg3_not_domain4"] or 0
    )
    p3["awards_biomed_life_fields_not_domain4"] = get_count(
        "awards", "topics.field.id:13|24|28|30,topics.domain.id:!4"
    )
    p3["awards_biomed_life_fields_primary_not_domain4"] = get_count(
        "awards", "primary_topic.field.id:13|24|28|30,topics.domain.id:!4"
    )

    bf = "topics.domain.id:4,primary_topic.domain.id:!4"
    p3["boundary_by_primary_domain"] = get_group_by("awards", "primary_topic.domain.id", bf)
    p3["boundary_by_primary_field"] = get_group_by("awards", "primary_topic.field.id", bf)[:25]
    p3["boundary_by_primary_topic_top25"] = get_group_by("awards", "primary_topic.id", bf)[:25]
    p3["boundary_with_amount_gt_0"] = get_count("awards", f"{bf},amount:>0")
    p3["core_health_by_primary_field"] = get_group_by(
        "awards", "primary_topic.field.id", "primary_topic.domain.id:4"
    )
    p3["core_health_by_primary_subfield_top25"] = get_group_by(
        "awards", "primary_topic.subfield.id", "primary_topic.domain.id:4"
    )[:25]

    samples: dict[str, list[dict]] = {}
    for label, field_id in [
        ("computer_science_ai", "17"),
        ("engineering", "22"),
        ("environmental_climate", "23"),
        ("social_sciences_policy", "33"),
        ("biochemistry_genetics", "13"),
        ("neuroscience", "28"),
    ]:
        res = api_get(
            "awards",
            {
                "filter": (
                    f"topics.domain.id:4,primary_topic.field.id:{field_id},"
                    "amount:>0,funded_outputs_count:>0"
                ),
                "sort": "funded_outputs_count:desc",
                "per-page": 4,
            },
        )
        samples[label] = [slim_award(a) for a in res.get("results", [])]
    p3["boundary_concrete_samples"] = samples

    print("[4/6] Pillar 4: Top Funders & Funder Coverage Concentration...")
    p4 = out["pillar4_funders"]
    p4["top_funders_all_awards"] = get_group_by("awards", "funder.id")[:30]
    p4["top_funders_health_awards"] = get_group_by("awards", "funder.id", hf)[:35]
    p4["top_funders_health_awards_with_amount"] = get_group_by(
        "awards", "funder.id", f"{hf},amount:>0"
    )[:35]
    p4["health_awards_funder_ror_null"] = get_count("awards", f"{hf},funder.ror:null")
    p4["funders_by_country_top30"] = get_group_by("funders", "country_code")[:35]
    p4["funders_with_awards_by_country_top30"] = get_group_by(
        "funders", "country_code", "awards_count:>0"
    )[:35]

    # Enrich top 35 health funders with country_code & ROR metadata
    extra = out["extra_enrichment"]
    extra["health_awards_funder_id_null"] = get_count("awards", f"{hf},funder.id:null")
    extra["all_awards_funder_id_null"] = get_count("awards", "funder.id:null")
    funder_ids = [
        x["key"].split("/")[-1]
        for x in p4["top_funders_health_awards"]
        if isinstance(x.get("key"), str)
    ]
    funder_meta: dict[str, dict] = {}
    if funder_ids:
        f_res = api_get("funders", {"filter": f"ids.openalex:{'|'.join(funder_ids)}", "per-page": 50})
        for f_obj in f_res.get("results", []):
            funder_meta[f_obj["id"]] = {
                "country_code": f_obj.get("country_code"),
                "ror": f_obj.get("ror"),
                "awards_count": f_obj.get("awards_count"),
                "works_count": f_obj.get("works_count"),
                "name": f_obj.get("display_name"),
            }
    extra["health_awards_top35_funder_meta"] = funder_meta

    print("[5/6] Pillar 5: Geographic & LMIC Coverage / Visibility Gaps...")
    p5 = out["pillar5_geography_equity"]
    p5["health_has_recipient_country"] = get_group_by("awards", "has_recipient_country", hf)
    p5["health_recipient_country_basis"] = get_group_by(
        "awards", "recipient_countries.basis", hf
    )
    p5["health_recipient_continent"] = get_group_by(
        "awards", "recipient_countries.continent", hf
    )
    p5["health_recipient_country_top35"] = get_group_by(
        "awards", "recipient_countries.country_code", hf
    )[:35]

    p5["health_inst_awarded_continent"] = get_group_by(
        "awards", "institution_awarded.continent", hf
    )
    p5["health_inst_awarded_country_top35"] = get_group_by(
        "awards", "institution_awarded.country_code", hf
    )[:35]
    p5["health_inst_awarded_country_null"] = get_count(
        "awards", f"{hf},institution_awarded.country_code:null"
    )
    p5["health_inst_present_but_recipient_country_false"] = get_count(
        "awards", f"{hf},institution_awarded.country_code:!null,has_recipient_country:false"
    )
    p5["health_recipient_country_true_but_inst_null"] = get_count(
        "awards", f"{hf},has_recipient_country:true,institution_awarded.country_code:null"
    )

    p5["works_health_by_continent"] = get_group_by(
        "works", "authorships.institutions.continent", "topics.domain.id:4"
    )
    p5["works_health_with_awards_by_continent"] = get_group_by(
        "works", "authorships.institutions.continent", "topics.domain.id:4,awards.id:!null"
    )
    for cont in ["africa", "south_america", "asia", "europe", "north_america", "oceania"]:
        p5[f"health_inst_cont_{cont}_with_amount"] = get_count(
            "awards", f"{hf},institution_awarded.continent:{cont},amount:>0"
        )

    print("[6/6] Pillar 6: Temporal Trends (2015-2027) & Concrete QA Edge Cases...")
    p6 = out["pillar6_temporal_and_qa"]
    p6["health_awards_by_start_year"] = [
        g
        for g in get_group_by("awards", "start_year", hf)
        if str(g.get("key", "")).isdigit() and 2010 <= int(g["key"]) <= 2028
    ]
    p6["health_awards_with_amount_by_start_year"] = [
        g
        for g in get_group_by("awards", "start_year", f"{hf},amount:>0")
        if str(g.get("key", "")).isdigit() and 2010 <= int(g["key"]) <= 2028
    ]
    p6["works_health_by_year"] = [
        g
        for g in get_group_by("works", "publication_year", "topics.domain.id:4")
        if str(g.get("key", "")).isdigit() and 2015 <= int(g["key"]) <= 2026
    ]
    p6["works_health_with_awards_by_year"] = [
        g
        for g in get_group_by("works", "publication_year", "topics.domain.id:4,awards.id:!null")
        if str(g.get("key", "")).isdigit() and 2015 <= int(g["key"]) <= 2026
    ]

    qa_usd_null = api_get("awards", {"filter": f"{hf},amount:>0,amount_usd:null", "per-page": 5})
    p6["qa_sample_amount_gt0_usd_null"] = [
        slim_award(a) for a in qa_usd_null.get("results", [])
    ]
    p6["qa_amount_gt0_usd_null_by_currency"] = get_group_by(
        "awards", "currency", f"{hf},amount:>0,amount_usd:null"
    )[:15]
    p6["qa_amount_gt0_usd_null_by_year"] = get_group_by(
        "awards", "start_year", f"{hf},amount:>0,amount_usd:null"
    )[:15]

    qa_nonres = api_get(
        "awards", {"filter": f"{hf},research_scope.is_research:false", "per-page": 5}
    )
    p6["qa_sample_non_research_in_health"] = [
        slim_award(a) for a in qa_nonres.get("results", [])
    ]
    p6["qa_non_research_in_health_by_provenance"] = get_group_by(
        "awards", "provenance", f"{hf},research_scope.is_research:false"
    )[:15]

    qa_parent = api_get(
        "awards",
        {
            "filter": f"{hf},sub_awards_count:>0,amount:>0",
            "sort": "sub_awards_count:desc",
            "per-page": 3,
        },
    )
    p6["qa_sample_parent_with_subawards"] = [
        slim_award(a) for a in qa_parent.get("results", [])
    ]

    qa_stubs = api_get(
        "awards", {"filter": f"{hf},provenance:crossref_work_funders", "per-page": 5}
    )
    p6["qa_sample_crossref_stubs"] = [slim_award(a) for a in qa_stubs.get("results", [])]

    out["api_usage"] = stats_meta

    data_dir = REPO_ROOT / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    out_path = data_dir / "openalex_funding_prestudy.json"
    with out_path.open("w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)

    errors_list = stats_meta["errors"]
    assert isinstance(errors_list, list)
    print(f"\nDONE! Saved to {out_path}")
    print(
        f"Total API requests: {stats_meta['requests']}, "
        f"Estimated cost_usd: ${float(stats_meta['total_cost_usd']):.4f}, "
        f"Errors: {len(errors_list)}"
    )
    if errors_list:
        print("ERRORS:", json.dumps(errors_list[:5], indent=2))


if __name__ == "__main__":
    main()

"""
Deep Verification of Topic-Less Awards, Geographic Provenances, and Global Funders.

Audits five critical structural dimensions in the live OpenAlex REST API:
  1. Provenances populating `has_recipient_country:true` on health awards.
  2. Provenances driving `topics.id:null` (the 8.60M topic-less award cohort).
  3. Top funders disproportionately affected by award-level topic missingness.
  4. Output-linkage recovery potential (`topics.id:null,funded_outputs_count:>0`).
  5. Topic-missingness benchmark across seven flagship global and regional health funders
     (Wellcome Trust, Gates Foundation, European Commission, UK MRC, Korea NRF,
     India ICMR, and WHO).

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
import urllib.parse
import urllib.request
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


def get(path_and_query: str) -> dict:
    """Execute a polite GET request against the OpenAlex REST API."""
    api_key = (os.getenv("OPENALEX_API_KEY") or "").strip()
    url = f"{BASE_URL}/{path_and_query.lstrip('/')}"
    if api_key and "api_key=" not in url:
        sep = "&" if "?" in url else "?"
        url = f"{url}{sep}api_key={urllib.parse.quote(api_key)}"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    time.sleep(0.12)
    return payload


def main() -> None:
    """Run deep verification queries and write data/openalex_deep_verification.json."""
    out: dict[str, object] = {}

    # 1. Which provenances populate has_recipient_country:true in health?
    g1 = get(
        "awards?group_by=provenance&per-page=25&filter=topics.domain.id:4,has_recipient_country:true"
    ).get("group_by", [])
    out["health_recipient_country_true_by_provenance"] = g1[:15]
    print("1. Health awards with has_recipient_country:true by provenance:")
    for row in g1[:15]:
        print(f"  {row['key']:30s} {row['count']:8,d}")

    # 2. Which provenances have topics.id:null across all awards?
    g2 = get("awards?group_by=provenance&per-page=25&filter=topics.id:null").get("group_by", [])
    out["topicless_by_provenance"] = g2[:15]
    print("\n2. ALL awards WITHOUT topics (topics.id:null) by provenance:")
    for row in g2[:15]:
        print(f"  {row['key']:30s} {row['count']:9,d}")

    # 3. Top funders among awards WITHOUT topics (topics.id:null)
    g3 = get("awards?group_by=funder.id&per-page=20&filter=topics.id:null").get("group_by", [])
    out["topicless_top_funders"] = g3[:15]
    print("\n3. Top 15 funders in topic-less awards:")
    for row in g3[:15]:
        print(f"  {row['key_display_name'][:52]:52s} {row['count']:9,d}")

    # 4. How many topic-less awards HAVE funded_outputs_count:>0?
    c4 = get("awards?per-page=1&filter=topics.id:null,funded_outputs_count:>0")["meta"]["count"]
    c4_amt = get("awards?per-page=1&filter=topics.id:null,amount:>0")["meta"]["count"]
    out["topicless_with_funded_outputs"] = c4
    out["topicless_with_amount"] = c4_amt
    print(f"\n4. Topic-less awards with funded_outputs_count>0: {c4:,} | with amount>0: {c4_amt:,}")

    # 5. Major global & regional health funders topic-missingness benchmark
    funder_queries = [
        "Wellcome Trust",
        "Bill & Melinda Gates Foundation",
        "European Commission",
        "Medical Research Council",
        "National Research Foundation of Korea",
        "Indian Council of Medical Research",
        "World Health Organization",
    ]
    funder_stats: list[dict[str, object]] = []
    print("\n5. Major Global / Regional Health Funders:")
    for query in funder_queries:
        res = get("funders?per-page=1&search=" + urllib.parse.quote(query))
        results = res.get("results") or []
        if not results:
            continue
        funder = results[0]
        fid = funder["id"].split("/")[-1]
        fname = funder["display_name"]
        cc = funder.get("country_code")
        c_all = get(f"awards?per-page=1&filter=funder.id:{fid}")["meta"]["count"]
        c_h = get(f"awards?per-page=1&filter=funder.id:{fid},topics.domain.id:4")["meta"]["count"]
        c_ha = get(
            f"awards?per-page=1&filter=funder.id:{fid},topics.domain.id:4,amount:>0"
        )["meta"]["count"]
        c_nt = get(f"awards?per-page=1&filter=funder.id:{fid},topics.id:null")["meta"]["count"]
        entry = {
            "query": query,
            "id": fid,
            "name": fname,
            "country": cc,
            "works_count": funder.get("works_count"),
            "awards_total": c_all,
            "health_topic": c_h,
            "health_amt_gt0": c_ha,
            "no_topic": c_nt,
        }
        funder_stats.append(entry)
        print(
            f"  [{str(cc):4s}] {fname[:42]:42s} ({fid}) | "
            f"total={c_all:8,d} | health={c_h:7,d} | h_amt>0={c_ha:7,d} | "
            f"no_topic={c_nt:7,d} | works={funder.get('works_count', 0):9,d}"
        )

    out["major_funders_benchmark"] = funder_stats

    data_dir = REPO_ROOT / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    out_path = data_dir / "openalex_deep_verification.json"
    with out_path.open("w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print(f"\nSaved {out_path}")


if __name__ == "__main__":
    main()

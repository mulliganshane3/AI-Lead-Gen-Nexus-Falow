#!/usr/bin/env python3
"""Nexus Flow AI Lead Generation Agent.

A lightweight, dependency-free agent that:
1) Reads prospect data from CSV
2) Scores prospects against an Ideal Customer Profile (ICP)
3) Generates personalized outreach drafts
4) Exports qualified leads to JSON for CRM or website workflows
"""

from __future__ import annotations

import argparse
import csv
import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Dict, Any


@dataclass
class ICPConfig:
    business_name: str
    website: str
    offer: str
    target_industries: List[str]
    min_company_size: int
    max_company_size: int
    high_intent_signals: List[str]


@dataclass
class Prospect:
    company: str
    industry: str
    company_size: int
    country: str
    tech_stack: str
    pain_points: str
    contact_name: str
    contact_email: str
    website: str


@dataclass
class ScoredLead:
    prospect: Prospect
    score: int
    fit_notes: List[str]
    outreach_subject: str
    outreach_body: str


DEFAULT_ICP = ICPConfig(
    business_name="Nexus Flow",
    website="https://www.nexusflow.irish",
    offer=(
        "AI workflow automation that captures inbound leads, qualifies them automatically, "
        "and routes high-intent opportunities to sales faster."
    ),
    target_industries=["saas", "agencies", "professional services", "ecommerce"],
    min_company_size=5,
    max_company_size=250,
    high_intent_signals=[
        "manual lead triage",
        "slow follow-up",
        "crm cleanup",
        "low conversion",
        "no lead scoring",
        "inbound bottleneck",
        "overloaded sales team",
    ],
)


def load_prospects(csv_path: Path) -> List[Prospect]:
    prospects: List[Prospect] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        required = {
            "company",
            "industry",
            "company_size",
            "country",
            "tech_stack",
            "pain_points",
            "contact_name",
            "contact_email",
            "website",
        }
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"CSV is missing required columns: {', '.join(sorted(missing))}")

        for row in reader:
            prospects.append(
                Prospect(
                    company=row["company"].strip(),
                    industry=row["industry"].strip(),
                    company_size=int(row["company_size"]),
                    country=row["country"].strip(),
                    tech_stack=row["tech_stack"].strip(),
                    pain_points=row["pain_points"].strip(),
                    contact_name=row["contact_name"].strip(),
                    contact_email=row["contact_email"].strip(),
                    website=row["website"].strip(),
                )
            )
    return prospects


def score_prospect(p: Prospect, icp: ICPConfig) -> ScoredLead:
    score = 0
    notes: List[str] = []

    industry = p.industry.lower()
    if any(target in industry for target in icp.target_industries):
        score += 35
        notes.append("Industry is inside target ICP")

    if icp.min_company_size <= p.company_size <= icp.max_company_size:
        score += 20
        notes.append("Company size matches best-fit segment")

    combined_text = f"{p.tech_stack} {p.pain_points}".lower()
    signal_hits = [s for s in icp.high_intent_signals if s in combined_text]
    if signal_hits:
        gained = min(35, 10 + len(signal_hits) * 5)
        score += gained
        notes.append(f"High-intent signals found: {', '.join(signal_hits[:3])}")

    if p.contact_email and "@" in p.contact_email:
        score += 10
        notes.append("Direct contact email available")

    if not notes:
        notes.append("Weak profile match - needs enrichment")

    subject = f"{p.company}: quick idea to speed up lead response"
    body = (
        f"Hi {p.contact_name or 'there'},\n\n"
        f"I noticed {p.company} may be dealing with {p.pain_points.lower() or 'lead handling bottlenecks'}. "
        f"At {icp.business_name}, we help teams automate lead capture + qualification so sales can focus on hot opportunities.\n\n"
        f"Based on your stack ({p.tech_stack}), we could set up a lightweight flow that integrates into your current tools "
        "without replacing your CRM.\n\n"
        "Open to a 15-minute walkthrough this week?\n\n"
        "Best,\n"
        f"{icp.business_name}\n{icp.website}"
    )

    return ScoredLead(
        prospect=p,
        score=min(100, score),
        fit_notes=notes,
        outreach_subject=subject,
        outreach_body=body,
    )


def run_agent(input_csv: Path, output_json: Path, min_score: int, icp: ICPConfig) -> Dict[str, Any]:
    prospects = load_prospects(input_csv)
    scored = [score_prospect(p, icp) for p in prospects]
    qualified = sorted((x for x in scored if x.score >= min_score), key=lambda x: x.score, reverse=True)

    payload = {
        "business": icp.business_name,
        "website": icp.website,
        "offer": icp.offer,
        "min_score": min_score,
        "total_prospects": len(prospects),
        "qualified_leads": [
            {
                "score": lead.score,
                "fit_notes": lead.fit_notes,
                "prospect": asdict(lead.prospect),
                "outreach_subject": lead.outreach_subject,
                "outreach_body": lead.outreach_body,
            }
            for lead in qualified
        ],
    }

    output_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run Nexus Flow lead generation AI agent")
    parser.add_argument("--input", default="prospects_sample.csv", help="Path to input prospects CSV")
    parser.add_argument("--output", default="qualified_leads.json", help="Path to output JSON")
    parser.add_argument("--min-score", type=int, default=60, help="Minimum qualification score (0-100)")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    input_csv = Path(args.input)
    output_json = Path(args.output)

    result = run_agent(
        input_csv=input_csv,
        output_json=output_json,
        min_score=args.min_score,
        icp=DEFAULT_ICP,
    )

    print(f"Processed {result['total_prospects']} prospects")
    print(f"Qualified {len(result['qualified_leads'])} leads with score >= {result['min_score']}")
    print(f"Saved output: {output_json}")


if __name__ == "__main__":
    main()

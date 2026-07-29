#!/usr/bin/env python3
"""
Cold Outreach Personalizer
---------------------------
Companion script to the icp-ideal-customer-profile-gem repo.

Takes a prospect that has ALREADY been scored (Fit / Intent, per the
ICP Builder & Lead Fit Scorer logic: GO = Fit >= 7 and Intent >= 6 and
no disqualifier) and drafts 3+ personalized first-line variants for
outreach, each tagged by channel (LinkedIn DM / Cold Email / Warm Intro).

Usage (interactive):
    python outreach_personalizer.py

Usage (flags):
    python outreach_personalizer.py \\
        --name "Jane Doe" --title "VP Marketing" --company "Acme Inc" \\
        --fit 8 --intent 7 --disqualifier no \\
        --linkedin_signal "Posted about scaling demand gen with a lean team" \\
        --site_signal "Site case-studies page emphasizes fast time-to-value" \\
        --trigger_event "Raised Series A 3 weeks ago" \\
        --offer_angle "Book a 20-min call about partner-led demand gen" \\
        --mutual_connection ""

Optional: set the ANTHROPIC_API_KEY environment variable to have Claude
write richer, more nuanced first lines. Without it, the script falls back
to a rule-based template generator (no API key or internet required).
"""

import argparse
import os
import sys
import textwrap
from dataclasses import dataclass, field
from typing import Optional


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class Prospect:
    name: str
    title: str
    company: str
    fit_score: float
    intent_score: float
    disqualifier: bool
    linkedin_signal: str = ""
    site_signal: str = ""
    trigger_event: str = ""
    offer_angle: str = ""
    mutual_connection: str = ""


@dataclass
class GateResult:
    verdict: str  # "GO", "NOT_YET", "NO_GO"
    reason: str


# ---------------------------------------------------------------------------
# Step 1 — Gate: mirrors the ICP Builder & Lead Fit Scorer recommendation logic
# ---------------------------------------------------------------------------

def check_gate(p: Prospect) -> GateResult:
    if p.disqualifier:
        return GateResult(
            "NO_GO",
            "A disqualifier is present. Per the ICP Gem's logic, a "
            "disqualifier overrides fit/intent scores regardless of how "
            "high they are. Log this lead and move on.",
        )
    if p.fit_score < 7:
        return GateResult(
            "NO_GO",
            f"Fit score is {p.fit_score}, below the 7.0 threshold. This "
            "lead isn't a strong enough match to justify personalized "
            "outreach effort right now.",
        )
    if p.intent_score < 6:
        return GateResult(
            "NOT_YET",
            f"Fit is strong ({p.fit_score}) but Intent is {p.intent_score}, "
            "below the 6.0 threshold. Good target, wrong moment — watch "
            "for a stronger timing signal before re-engaging.",
        )
    return GateResult("GO", "Fit and Intent both clear the bar, no disqualifiers.")


# ---------------------------------------------------------------------------
# Step 2/3 — Rule-based fallback generator (no API key needed)
# ---------------------------------------------------------------------------

def rule_based_variants(p: Prospect) -> list:
    variants = []

    if p.linkedin_signal:
        variants.append({
            "channel": "LinkedIn DM",
            "signal": f"LinkedIn: {p.linkedin_signal}",
            "line": (
                f"Saw your post on {p.linkedin_signal.lower()} — curious how "
                f"you're thinking about that at {p.company} right now."
            ),
        })

    if p.site_signal:
        variants.append({
            "channel": "Cold Email",
            "signal": f"Company site: {p.site_signal}",
            "line": (
                f"Noticed {p.company}'s site leans into {p.site_signal.lower()} "
                f"— wanted to flag something relevant before it becomes a "
                f"priority for the {p.title} role."
            ),
        })

    if p.trigger_event:
        channel = "Warm Intro" if p.mutual_connection else "Cold Email"
        line = (
            f"Congrats on {p.trigger_event.lower()} — teams usually hit "
            f"{textwrap.shorten(p.offer_angle or 'this exact question', 60)} "
            f"right around this stage."
        )
        if p.mutual_connection:
            line = f"{p.mutual_connection} mentioned {p.trigger_event.lower()} — " + line
        variants.append({
            "channel": channel,
            "signal": f"Trigger event: {p.trigger_event}",
            "line": line,
        })

    if not variants:
        variants.append({
            "channel": "N/A",
            "signal": "none provided",
            "line": (
                "No usable signal was provided (LinkedIn, site, or trigger "
                "event). Personalization isn't possible yet — gather at "
                "least one specific, verifiable detail before drafting outreach."
            ),
        })

    return variants


# ---------------------------------------------------------------------------
# Optional — call Claude via the Anthropic API for richer variants
# ---------------------------------------------------------------------------

def api_based_variants(p: Prospect) -> Optional[list]:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return None

    try:
        import anthropic
    except ImportError:
        print(
            "ANTHROPIC_API_KEY is set but the 'anthropic' package isn't "
            "installed. Run: pip install anthropic\n"
            "Falling back to rule-based variants.",
            file=sys.stderr,
        )
        return None

    client = anthropic.Anthropic(api_key=api_key)

    prompt = f"""
You are the Cold Outreach Personalizer. Write 3 distinct, specific first-line
outreach variants for this prospect. Tone: direct and consultative, no
flattery that isn't tied to a real fact, no filler openers. Each variant
must be tied to a DIFFERENT signal below. Tag each with its channel:
LinkedIn DM, Cold Email, or Warm Intro (only use Warm Intro if a mutual
connection is given).

Prospect: {p.name}, {p.title} at {p.company}
LinkedIn signal: {p.linkedin_signal or "none provided"}
Company site signal: {p.site_signal or "none provided"}
Trigger event: {p.trigger_event or "none provided"}
Mutual connection: {p.mutual_connection or "none"}
Offer angle (what happens next): {p.offer_angle or "not specified"}

Respond ONLY as a numbered list, one variant per line, in this exact format:
[Channel] | [signal used] | [the first line itself]
Do not include any preamble, headers, or explanation.
""".strip()

    try:
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=600,
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(
            block.text for block in response.content if getattr(block, "type", "") == "text"
        )
        variants = []
        for line in text.strip().splitlines():
            line = line.strip()
            if not line or "|" not in line:
                continue
            # strip a leading "1. " style numbering if present
            line = line.split(". ", 1)[-1] if line[0].isdigit() else line
            parts = [x.strip() for x in line.split("|")]
            if len(parts) == 3:
                variants.append({"channel": parts[0], "signal": parts[1], "line": parts[2]})
        return variants or None
    except Exception as exc:  # noqa: BLE001
        print(f"Anthropic API call failed ({exc}). Falling back to rule-based variants.", file=sys.stderr)
        return None


# ---------------------------------------------------------------------------
# Output formatting
# ---------------------------------------------------------------------------

def render_report(p: Prospect, gate: GateResult, variants: Optional[list]) -> str:
    lines = []
    lines.append("## Gate Check")
    lines.append(f"**Verdict:** {gate.verdict.replace('_', ' ')}")
    lines.append(f"**Reason:** {gate.reason}")
    lines.append("")

    if gate.verdict != "GO":
        lines.append(
            "No outreach copy generated — this Gem/script only personalizes "
            "leads that have cleared the Fit/Intent gate. Re-run once the "
            "lead is a GO."
        )
        return "\n".join(lines)

    lines.append("## Signal Inputs Used")
    lines.append(f"- LinkedIn: {p.linkedin_signal or '(none provided)'}")
    lines.append(f"- Company site: {p.site_signal or '(none provided)'}")
    lines.append(f"- Trigger event: {p.trigger_event or '(none provided)'}")
    lines.append(f"- Mutual connection: {p.mutual_connection or '(none)'}")
    lines.append("")

    lines.append("## First-Line Variants")
    for i, v in enumerate(variants, start=1):
        lines.append(f"**Variant {i} — [{v['channel']}]** (signal: {v['signal']})")
        lines.append(f"> {v['line']}")
        lines.append("")

    lines.append("## Action Items")
    lines.append("- [ ] Verify each signal above is still current before sending — signals age fast.")
    lines.append("- [ ] Use the LinkedIn variant for a quick, informal first touch.")
    lines.append("- [ ] Use the Cold Email variant if going through a gatekeeper or generic inbox.")
    if p.mutual_connection:
        lines.append("- [ ] Use the Warm Intro variant first if the connection is willing to make an introduction.")
    lines.append("")
    lines.append(
        "## Recommended Reading\n"
        "Check zsofisticated.com/content-hub for a piece on personalization "
        "at scale or channel selection relevant to this case."
    )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args():
    parser = argparse.ArgumentParser(description="Cold Outreach Personalizer")
    parser.add_argument("--name", required=False)
    parser.add_argument("--title", required=False)
    parser.add_argument("--company", required=False)
    parser.add_argument("--fit", type=float, required=False, help="Fit score, 0-10")
    parser.add_argument("--intent", type=float, required=False, help="Intent score, 0-10")
    parser.add_argument("--disqualifier", choices=["yes", "no"], default="no")
    parser.add_argument("--linkedin_signal", default="")
    parser.add_argument("--site_signal", default="")
    parser.add_argument("--trigger_event", default="")
    parser.add_argument("--offer_angle", default="")
    parser.add_argument("--mutual_connection", default="")
    return parser.parse_args()


def prompt_if_missing(value: str, label: str, required: bool = True) -> str:
    if value:
        return value
    resp = input(f"{label}: ").strip()
    if required and not resp:
        print(f"{label} is required.", file=sys.stderr)
        sys.exit(1)
    return resp


def main():
    args = parse_args()

    name = prompt_if_missing(args.name, "Prospect name")
    title = prompt_if_missing(args.title, "Prospect title")
    company = prompt_if_missing(args.company, "Company")

    fit = args.fit
    if fit is None:
        fit = float(input("Fit score from the ICP Gem (0-10): ").strip())
    intent = args.intent
    if intent is None:
        intent = float(input("Intent score from the ICP Gem (0-10): ").strip())

    disqualifier = args.disqualifier == "yes"

    linkedin_signal = args.linkedin_signal or input("LinkedIn signal (or leave blank): ").strip()
    site_signal = args.site_signal or input("Company site signal (or leave blank): ").strip()
    trigger_event = args.trigger_event or input("Trigger event (or leave blank): ").strip()
    offer_angle = args.offer_angle or input("Offer angle / what happens next (or leave blank): ").strip()
    mutual_connection = args.mutual_connection or input("Mutual connection name (or leave blank): ").strip()

    prospect = Prospect(
        name=name,
        title=title,
        company=company,
        fit_score=fit,
        intent_score=intent,
        disqualifier=disqualifier,
        linkedin_signal=linkedin_signal,
        site_signal=site_signal,
        trigger_event=trigger_event,
        offer_angle=offer_angle,
        mutual_connection=mutual_connection,
    )

    gate = check_gate(prospect)

    variants = None
    if gate.verdict == "GO":
        variants = api_based_variants(prospect) or rule_based_variants(prospect)

    report = render_report(prospect, gate, variants)
    print("\n" + report + "\n")


if __name__ == "__main__":
    main()

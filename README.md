# cold-outreach-personalizer

A tool that turns a scored lead into a specific, defensible first line for outreach — built for startups and SMB go-to-market teams who don't have time for generic templates.

**Companion repos:** [icp-ideal-customer-profile-gem](https://github.com/zSofisticated/icp-ideal-customer-profile-gem) · [positioning-messaging-gem](https://github.com/zSofisticated/positioning-messaging-gem) · [value-proposition-gem](https://github.com/zSofisticated/value-proposition-gem)

Use them together:
1. **Positioning & Messaging Gem** → defines the actual message: a stress-tested positioning statement and value pillars, checked against real competitive alternatives, not internal opinion.
2. **ICP Gem** → defines who's worth pursuing, scores any lead on Fit + Intent, gives a GO / NOT YET / NO-GO recommendation.
3. **Cold Outreach Personalizer (this repo)** → takes a GO lead and drafts 3+ personalized first-line variants, each tied to a real signal and the positioning statement's differentiator, tagged by channel (LinkedIn DM, cold email, warm intro).

The Personalizer will not write copy for a lead that hasn't cleared the ICP Gem's Fit/Intent gate — that refusal is intentional. Personalized copy on a bad-fit lead doesn't fix a targeting problem, it just makes a bad list feel more efficient.

## Files

| File | What it is |
|---|---|
| `cold-outreach-personalizer-gem.md` | The Gemini Gem system prompt — paste into Gemini (or any chat LLM) to use interactively |
| `outreach_personalizer.py` | Standalone Python script version — same logic, runs from the command line |
| `sample-input.md` | Example prospect + scoring input |
| `sample-output.md` | Example output for that input |

## Quick start — Gem

1. Open `cold-outreach-personalizer-gem.md`.
2. Copy everything inside the ```` ``` ```` code block under **System Prompt**.
3. Paste it as the system instructions in Gemini (or Claude, or ChatGPT).
4. Score a lead first with the ICP Gem, then bring that GO recommendation here with your signal inputs.

## Quick start — Python script

Requires Python 3.9+. No external dependencies unless you want the optional Anthropic API integration.

```bash
python outreach_personalizer.py
```

Answer the interactive prompts, or pass everything as flags — see `sample-input.md` for a full example command.

**Optional:** set `ANTHROPIC_API_KEY` in your environment and `pip install anthropic` for Claude-generated variants instead of the built-in rule-based templates:

```bash
pip install anthropic
export ANTHROPIC_API_KEY="your-key-here"
python outreach_personalizer.py
```

## Who this is for

Built for solo consultants, startup founders, and SMB marketing/sales teams doing their own outreach — not enterprise sales ops with a dedicated tooling budget. No CRM integration required; it works from whatever signal you can gather by hand or copy-paste.

---

## About

Built by **Zsofia Raffa** — GTM and AI growth expert with 15+ years of B2B marketing experience across EMEA.
[zsofisticated.com](https://zsofisticated.com) · [LinkedIn](https://www.linkedin.com/in/zsofia-raffa)

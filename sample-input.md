# Sample Input

**Prior scoring (from the ICP Builder & Lead Fit Scorer):**
- Company: Northlight Analytics (42-person B2B SaaS, Series A)
- Fit Score: 8/10 — matches ICP company profile and buyer persona
- Intent Score: 7/10 — raised Series A 3 weeks ago, posted 2 open growth-marketing roles
- Disqualifiers: none
- Recommendation: GO

**Prospect:**
- Name: Jane Doe
- Title: VP Marketing
- Company: Northlight Analytics

**Signal inputs:**
- LinkedIn signal: Posted last week about "the hardest part of scaling demand gen with a 2-person team"
- Company site signal: Careers page lists two open growth-marketing roles and a case-studies page emphasizing fast time-to-value for mid-market customers
- Trigger event: Raised a $6M Series A three weeks ago (announced via TechCrunch)
- Mutual connection: none
- Offer angle: Book a 20-minute call about partner-led demand generation for lean marketing teams

**Command:**

```
python outreach_personalizer.py \
  --name "Jane Doe" --title "VP Marketing" --company "Northlight Analytics" \
  --fit 8 --intent 7 --disqualifier no \
  --linkedin_signal "the hardest part of scaling demand gen with a 2-person team" \
  --site_signal "two open growth-marketing roles and a fast time-to-value case-studies page" \
  --trigger_event "Raised a 6M Series A three weeks ago" \
  --offer_angle "Book a 20-minute call about partner-led demand generation for lean teams" \
  --mutual_connection ""
```

# NavIC Border Surveillance — Milestone Plan
*Started: June 2026 | Owner: Mohit Agarwal*

---

## Why This Matters (Career Switch Signal)

This project is the proof of capability for the next role — space tech, defence tech,
or senior engineering in a domain where decisions have real stakes.

What it demonstrates to an external interviewer or hiring manager:

- **Domain entry without a domain background**: Built a credible defence-tech analysis
  from scratch using public data, published research, and engineering rigour
- **Systems thinking**: Not just "how many drones" — C2 architecture, NavIC sovereignty,
  procurement tradeoff curves, terrain-adjusted optimisation end-to-end
- **Quantitative policy thinking**: Took ORF's qualitative research and extended it
  with a computable model — this is what think tanks and defence startups actually need
- **Execution**: Went from idea to map to methodology to milestone plan in one week

Target audience for this signal: Digantara, Skyroot, Pixxel, ideaForge, iDEX,
AWS Aerospace, Google/Microsoft BLR defence verticals, ORF/Takshashila as a contributor.

---

## What We Built (Snapshot — June 2026)

| Component | Status | Description |
|-----------|--------|-------------|
| Full perimeter segmentation | ✅ Done | 3,741 segments, ~28,000 km |
| SRTM terrain classification | ✅ Done | 24 elevation tiles, 4 terrain classes |
| Greedy set cover optimisation | ✅ Done | Minimum base placement per drone type |
| Full perimeter density map | ✅ Done | Kashmir crown, all zones, density gradient |
| Drone fleet + cost analysis | ✅ Done | 4 drone types, 10-yr cost model |
| Algorithm explainer | ✅ Done | Visual 3-panel set cover diagram |
| C2 architecture design | ✅ Conceptual | 4-level hierarchy, NavIC RS, edge AI |
| README / methodology | ✅ Done | Full snapshot, limitations, sources |

**Key findings:**
- ~1,095 bases for full coverage (hybrid fleet)
- 10-yr cost: ₹7,000–10,000 Cr (less than 2 frigates)
- 3 permanent gaps above 4,000m in Arunachal
- Arunachal = hardest (35-40 bases/80km), Rajasthan = easiest (8-10 bases/80km)
- 6 Rustom-2 bases cover entire Andaman & Nicobar chain

---

## What's Free vs. Paid

### Free (reputation building)
- Density map and visualisations
- Problem framing + MVP corridors
- High-level methodology
- Research synthesis (ORF + procurement data)
- GitHub: basic pipeline code

### Paid / Privileged (proprietary IP — keep off GitHub)
- Full C2 architecture (cluster autonomy, NavIC RS integration, edge AI protocols)
- Parameterised tuning model (tradeoff curves by drone spec inputs)
- Procurement decision framework (which drone type, which terrain, why)
- Gap analysis with precise coordinates + remediation options per gap
- Cost optimisation model (minimise ₹ for target coverage %)
- Future: road-access constraint layer, weather model, swarm threat scenarios

---

## Milestone Roadmap

### Month 1 — Establish the Signal
**Goal:** 1,000+ reads, defence/space tech audience

- [ ] Push code to GitHub (basic pipeline only, not C2 design)
- [ ] Publish Medium article: problem + map + MVP corridors + research grounding
- [ ] LinkedIn post (150-200 words) linking to Medium
- [ ] Write private IP document (C2 architecture + tuning model) — date-stamped, off GitHub

### Month 2 — Deepen Credibility
**Goal:** Institutional citation, ORF author credit

- [ ] Submit to ORF or Takshashila as issue brief
- [ ] Strengthen model: add road-access constraint (OSM routing), add MQ-9B comparison
- [ ] Publish methodology as second Medium post ("How I built it")
- [ ] Share with Digantara, Skyroot, ideaForge LinkedIn contacts — "I've modelled your deployment problem"

### Month 3 — Monetise the Depth
**Goal:** One paid conversation OR grant application

- [ ] Package C2 architecture + full tuning model as paid report (₹5,000–15,000 on Gumroad / Substack paid tier)
- [ ] Apply to iDEX (Innovations for Defence Excellence) — up to ₹1.5 Cr PoC grant
  - iDEX problem statements: https://idex.gov.in
  - Target: "Border surveillance optimisation using indigenous UAV fleet"
- [ ] Direct outreach: ideaForge (Mumbai), Digantara (Bangalore), Sagar Defence (Pune)

### Month 4-6 — Convert to Opportunity
**Goal:** Landed interview or grant approval

- [ ] Use publication + grant application as signal in AWS Aerospace / Google BLR / defence startup interviews
- [ ] If iDEX grant → project becomes real, not a side project
- [ ] If startup conversation → consulting engagement or role

---

## The Story for External Interviews

When a hiring manager at Digantara, ideaForge, or AWS Aerospace asks
"tell me about a complex problem you solved independently":

**Problem:** India has ~28,000 km of perimeter to secure across heterogeneous terrain —
Himalayan mountains, flat desert, coastline, and remote island chains. No unified
deployment model existed in public literature. ORF documented the threat qualitatively;
nobody had quantified the solution or the cost.

**Action:** Built a full-perimeter optimisation model from scratch using public data
(SRTM elevation, OpenStreetMap, drone spec sheets). Designed a terrain-adjusted greedy
set cover algorithm with altitude endurance penalties. Modelled a 4-drone hybrid fleet,
computed minimum base count per zone, and identified permanent coverage gaps by GPS
coordinate and elevation. Designed a sovereign C2 architecture on NavIC Restricted
Service — no foreign GPS dependency.

**Impact:** Quantified what policy papers could only describe — 1,095 bases,
₹7-10K Cr over 10 years, 3 specific unreachable segments above 4,000m.
Methodology published. Pitched for iDEX grant consideration.

*The point isn't the drones. The point is: given an unfamiliar domain with real stakes,
I can go from zero to a defensible, quantified, publishable model independently.*

---

## Resources

- Project folder: `~/career-growth/projects/navic-border/`
- iDEX grants: https://idex.gov.in
- ORF submissions: https://www.orfonline.org/write-for-us
- Takshashila: https://takshashila.org.in
- ideaForge: https://ideaforge.co.in
- Digantara: https://digantara.com

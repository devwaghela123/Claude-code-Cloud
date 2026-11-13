# Prompt for the reviewer (paste this, attach the zip)

You are reviewing the production rules of a small team that makes 3–4 minute 3D product films with AI agents
(Claude Code builds Blender Cycles scenes from Python, renders on cloud GPUs, and adds type and sound in Remotion
and ffmpeg). Be the toughest, most experienced reviewer you can be: a creative director from a top product-film
studio (Apple / Dyson / Tesla level), a senior CG supervisor, and a process engineer. No flattery. We want to know
what's wrong.

## Context
- **Product:** AVITOR (Jivo Smart Climtech, India). One outdoor hydronic machine that cools a building (chilled water
  to ceiling cassettes) and heats its water at the same time. Locked facts are in `rules/FACTS_locked.md`.
- **Current film:** "A day at Enrich", for the CEO of Enrich, a salon chain in India (107 salons). Three versions so
  far, all rejected by the client for craft, not message.
  - v3's problems are shown in `evidence/sheet_0–3.jpg` (a frame every 2.5 s) and listed in
    `plan/05_enrich_v4_PLAN.md`: macro zooms, shimmer from low samples, two machines, pipe mess, blocked salon, matte
    solid colours, grey boxes for text.
- **What we did in response:** wrote rules.
  - `rules/QUALITY_STANDARD.md` is the main regulation: rules 1–8 plus 3b, 4b, 5b, 5c and 7b, and "don'ts" measured
    on past films.
  - `rules/CLAUDE.md` holds the agent's hard rules.
  - `rules/TASTE.md` is the client's taste.
  - `rules/INSPECTION.md`, `rules/TECHNICALS.md` and `rules/CALCULATIONS.md` are the checks and maths.
  - `assets/` is a 244-asset library standard.
  - `plan/05_enrich_v4_PLAN.md` is the next film's plan.
  - `research/` covers why CG reads fake, and 11 ways to show information without boxes (boards with mock-ups).
  - `evidence/` has the AVITOR source-of-truth model (`avitor_v4_proof*.jpg`), Jivo's own deck render of the machine
    (`jivo_deck_render_avitor.jpg`) and the current salon set proof.

## What to do (in this order)
1. **Load test.** Run 8 concrete scenarios through the rules as if you were the agent, and report where the rules
   break, conflict, or leave the agent guessing:
   - (a) the Enrich v4 film as planned;
   - (b) a 9:16, 30-second Instagram cut of it;
   - (c) a factory film (process cooling + wash-down hot water);
   - (d) a luxury villa film at night;
   - (e) a hotel film with several machines on a roof;
   - (f) a product-only studio hero film of the AVITOR;
   - (g) a re-cut where the client changes one line of voice-over;
   - (h) a render that must cost under $10.
2. **Critique.** For every rule file:
   - contradictions (quote both lines);
   - vague or unmeasurable rules;
   - rules that are wrong by industry practice;
   - missing rules a top studio would have;
   - rules that will make films worse (over-constraint, homogenised look);
   - duplication or rule sprawl that an agent will miss.
3. **Elite test.** Compare our standard to how Apple, Dyson, Tesla and top CG product studios actually make films:
   pre-production, look development, lighting, camera language, type and motion design, sound, review gates, asset
   management. Where are we below elite, and what single change would close each gap most?
4. **The machine and the set.** Look at `evidence/avitor_v4_proof*.jpg` vs `evidence/jivo_deck_render_avitor.jpg` and
   at `evidence/set_salon_proof.jpg`. Is the AVITOR model credible as the source of truth? Is the salon set at the
   level the rules demand? Be specific (what you see, where).
5. **The plan.** Will `plan/05_enrich_v4_PLAN.md` produce a film a CEO respects? What's missing, what's risky, what
   would you cut?
6. **Information design.** Of the 11 styles in `research/info_styles_*.jpg`, which system would you pick and why? What
   would you change?
7. **Priorities.** A ranked list of the top 15 fixes (rule changes or additions), each with:
   - the exact replacement wording;
   - which file and section it goes in;
   - impact (H / M / L);
   - effort (H / M / L).
8. **Scorecard.** Rate (0–10, with one-line reasons) each of:
   - clarity of rules;
   - completeness;
   - measurability;
   - consistency;
   - fitness for AI agents;
   - creative ambition;
   - risk of homogenised output;
   - likely quality of the next film.

## Rules for your answer
- Cite file and section for every point.
- Quote our text when you criticise it.
- Separate facts from opinion.
- Don't invent facts about the product. Where the rules depend on product facts, say what you'd need to know.
- Be concrete. "Improve lighting" is useless; "add a key:fill ratio check measured on a grey-ball render per set" is
  useful.
- Length: as long as needed. Lead with the 15 priorities and the scorecard, then the detail.

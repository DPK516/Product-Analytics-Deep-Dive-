# Insights memo: where new job-seekers drop off, and what to do about it

> DATA NOTE: built on a synthetic Lokal-style local-jobs dataset (12,000 users, ~0.4M events, MySQL). Figures demonstrate the analysis method; they are not real Lokal metrics.


## Recommendation

Ship the apply-flow redesign (staged rollout), then make the job-detail screen on low-end phones the next experiment. The redesign lifts 7-day applications by +3.4 pp (p = 0.019) with no D7-retention cost, and the largest remaining leak is detail view -> Apply tap.


## Evidence

- **Biggest leak:** only 27.6% of sessions that view a job's details tap *Apply* (72% drop). The form step (click -> submit) loses a further 45%.
- **Who is hit hardest:** detail -> Apply is 21.8% on low-end devices vs 33.3% on high-end, and 24.0% in tier4 vs 29.7% in tier2. Click -> submit is ~55% in every segment, so form friction is universal.
- **Retention:** D1 33%, D7 19%, D30 6.6%. By source, D30 ranges from 2.5% (paid_ads) to 10.3% (referral); trust-based channels (referral, WhatsApp share) retain best.
- **Early habit signal:** users active on 3+ of their first 7 days retain at D30 at 39% vs 19% for one-day users (correlation, not proof of causation).

## Experiment: apply_cta_redesign

New users randomised 50/50 (1,869 control / 1,932 treatment; no sample-ratio mismatch, p = 0.31). 7-day application rate 25.2% -> 28.6% (+3.4 pp, +13% relative; 95% CI +0.6 to +6.2 pp). Only click -> submit moved (55.1% -> 63.2%). Guardrail D7 retention: +0.2 pp (p = 0.87), no harm detected.


## Risks and caveats

- The confidence interval is wide and the test is underpowered for a 2 pp effect (needs ~7,588 users per arm). Roll out in stages and watch the apply rate, or extend the test.
- Retention differences by source reflect who is acquired, not a causal effect of the channel; test before reallocating spend.

## Next experiments

- Lighter job-detail screen with a sticky Apply button for low-end devices (target: detail -> Apply, 21.8% today).
- Day-2 / day-3 re-engagement nudge for new users, to test whether early habit causally lifts D30 retention.
- Improve job supply and relevance for languages with weak list -> detail conversion.

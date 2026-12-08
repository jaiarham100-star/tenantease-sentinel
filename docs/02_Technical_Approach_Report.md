# Technical approach — TenantEase Sentinel 2.0

Independent assessment prototype. Python HTTP server, SQLite, browser JavaScript, scikit-learn and NetworkX. No external API is needed for correlation.

## Pipeline
Validate complaint ID, building, numeric unit, UTC timestamp and text. Character n-gram TF-IDF and logistic regression classify four categories. Pairwise character TF-IDF cosine similarity supplies text evidence. Demo topology assumes water/drain risers by unit suffix and electrical circuits by floor; it is not verified infrastructure. Score = 0.50 shared asset + 0.25 same category + 0.15 temporal proximity + 0.10 text similarity. Require shared asset, same building, time window and threshold. Greedy complete-link grouping avoids transitive chaining. Emergency keywords flag immediate human review independently of grouping.

## Persistence and AI
SQLite stores reports and latest manager decision keyed by sorted report IDs. Regrouping changes keys; decisions are not automatically transferred. Gemini REST integration is optional, sends explicitly entered text and optional image, and returns a plain-text investigation brief. It is not a physical diagnosis. No API key means a labeled offline template. Live Gemini not tested. No authentication; localhost only.

## Evaluation
156 synthetic reports, 264 near-time candidate pairs, 108 positive pairs. Category accuracy 65.4%. Text-only F1 0.301; category/time F1 0.479; graph-enhanced F1 0.632 (precision 0.718, recall 0.565). Repeated synthetic templates and assumed topology limit validity. Same-asset independent incidents are deliberately included. Pair-level results do not measure cluster quality. Next: real verified asset maps, independently labeled complaints, multilingual validation, calibrated scores, access controls and prospective pilot.

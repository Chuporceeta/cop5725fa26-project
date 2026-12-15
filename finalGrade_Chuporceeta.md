# Final Project notes for Xabier Sienra

These notes list what worked, what cost points, and tips. Video scored 19.81/20 from peer summary (or staff-only).

Graded commit: `final` at `a988502` (2026-12-09 01:24).
Target: B

## Score

| Area | Points | Out of | How the points were assigned |
|---|---|---|---|
| Artifact completeness | 28 | 30 | Streamlit with five navigable views, filters/drilldowns, P2 window functions, spinners; one-command `launch.py` omits `.env` for `psql` |
| Video | 19.37 | 20 | Adjusted mean /50 × 20 (staff-only → 20) |
| Architecture document | 9 | 10 | Mermaid flow, performance tradeoffs, next-month section |
| README quality | 8 | 10 | Solid sections; Target B not labeled; launch depends on `DATABASE_URL` already being exported for `psql` |
| Code quality | 12 | 15 | Single large `app.py` but readable; `launch.py` subprocess env gap for schema-changes |
| Integration with semester work | 13 | 15 | P1 OpenAlex schema, multiple P2 queries credited in UI; P3 indexes applied but no in-app effect narrative |
| Subtotal (excl. video) | 70 | 80 |  |
| Total | 89.37 | 100 | Subtotal + video |

## What worked well

- Overview uses a01 running totals; recommendations use `cume_dist()`; pages include filters and drilldowns.
- `launch.py` sequences load, `schema-changes.sql`, and Streamlit.

## What cost points

### Artifact (-2)

- One-command path is brittle unless graders export `DATABASE_URL` before `psql` inside `launch.py`.

### README (-2)

- Missing explicit Target B header and smoke-test command separate from full launch.

### Code (-3)

- Monolithic dashboard file and launch environment handling.

### Integration (-2)

- Project 3 tuning not demonstrated in the dashboard beyond applying indexes.

## Tips that did not cost points

- `script.md` ties pages to semester queries for video prep.

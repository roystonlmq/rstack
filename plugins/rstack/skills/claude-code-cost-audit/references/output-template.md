# Report structure

Use this shape. Dense and numeric, not prose-heavy, the point is a decision-ready readout.

## 1. Measured spend

Table: bucket (cache read / cache write / output / uncached input) × tokens × estimated $ × % of total, combined across every project directory scanned. Follow with a per-directory breakdown if more than one directory had real activity, so the user can see which project is actually driving the bill.

## 2. Diagnosis

State the write:read ratio and what it implies in one or two sentences. Say plainly whether this is a "healthy cache, high read volume" story or a "cache thrashing" story, don't hedge on this, it determines which fixes matter.

## 3. Ranked fixes

Table: fix × mechanism it addresses × effort (trivial / low / medium) × confidence (high / medium / low) × status (proposed / done, if any were applied this run). Order by expected impact given the diagnosis in section 2, a write-thrashing diagnosis should rank TTL/invalidation fixes first, a read-heavy diagnosis should rank prefix-shrinking fixes first.

## 4. What's unverified

Explicit list of anything not confirmed against live docs this run (fetch failures, fields that couldn't be located, assumptions carried from a fallback reference), so the user knows what to double-check before acting on it.

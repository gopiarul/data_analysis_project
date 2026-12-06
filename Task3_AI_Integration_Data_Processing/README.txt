Task 3 - AI Integration and Data Processing

ai_extract.py : AI extracts structured facts (joined year, previous companies, education) from unstructured text. Each fact must include an exact quote found in the source text, and the value must appear inside that quote; otherwise it is rejected (anti-hallucination).
process_data.py : removes exact and fuzzy duplicates, categorises people by role, flags titles for review, merges verified facts, writes the missing-information report and summaries built only from verified facts.
unstructured/ = source text; ai_manual/ = AI replies; output/ = results.
Result: 17 people, 69 verified facts, 0 rejected.

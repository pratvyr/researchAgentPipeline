# Report - Research Agent Pipeline

Date: 2026-12-30
Track: AI agent / automator

## Objective

Build the skeleton of a research agent - query planning, search,
source scoring/dedupe, cited synthesis - in a form that runs fully
offline and deterministically, so each stage can be unit-tested.
The design rule I cared about: every claim in the output must trace
back to a source sentence.

## How it works

1. Planner splits comparison ("X vs Y") and two-topic ("X and Y")
   questions into sub-queries; single topics get an overview query
   plus a limitations/pitfalls angle. A small synonym map expands
   terms.
2. Mock search backend scores a supplied 9-document corpus (my own
   embedded notes, no scraping) with TF-IDF-style weighting, title
   boost and query-coverage factor. Hits must match at least one
   real question term, not just a planner angle word - a bug the
   tests caught during development.
3. Near-duplicates are removed by Jaccard similarity over tokens
   (threshold 0.85); remaining sources are scored on normalised
   relevance blended with a hand-set authority value and labelled
   S1, S2, ...
4. Synthesis is extractive: top sentences per source by term
   overlap, each emitted verbatim with its [Sn] citation. A mock
   LLM provides the intro and sentence picking behind an interface
   a real model could replace.
5. Every stage appends to a trace (`--trace` flag).

## Tests actually run

Command: `python3 -m unittest discover -s tests -v` (Python 3.12.3)

Result: **29 tests ran, all passed** (`Ran 29 tests in 0.012s - OK`
on the final run, after fixing 3 failures found in the first run:
angle words polluting search results, "work" not being a stopword,
and a test counting source lines as findings).

Coverage highlights: planner splitting/validation, search ranking
and empty results, dedupe removing the planted near-duplicate,
authority breaking relevance ties, end-to-end report citations,
findings verified verbatim against source text, unknown topic
producing an honest "no sources" report.

CLI also run for real, e.g.
`python3 main.py "MQTT vs I2C for sensor telemetry"` (output in
README) and `python3 main.py "how does I2C work on ESP32" --trace`.

## Honest limitations

- Mock search over 9 self-written documents; no web access, no
  scraping, no real LLM. Ranking/synthesis quality beyond this toy
  corpus is unproven.
- TF-IDF keyword matching only - synonyms are a hand-written map,
  there are no embeddings or semantic understanding.
- Authority scores are my own rough judgements baked into the corpus.
- Extractive findings can be slightly disjointed; no cross-source
  reasoning or contradiction detection.

## Next steps

1. Swap the mock LLM for a real model behind the same interface,
   constrained to the cited sentences.
2. Load a larger personal corpus (my notes/Substack drafts) from
   files instead of a hard-coded list.
3. Add a coverage check that asks a follow-up sub-query when
   findings are thin.

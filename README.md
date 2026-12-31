# Research Agent Pipeline

A small multi-step research agent I built to understand what tools
like deep-research actually do under the hood, without any API keys:
it plans sub-queries, searches a local corpus, scores and dedupes
sources, then writes a short report where every finding is a verbatim
sentence from a source with a citation like [S1].

Everything runs offline on the Python standard library. The search
backend is a mock over a supplied corpus of my own embedded-systems
notes (no scraping, no network), and the "LLM" is a deterministic
mock too - the point is the pipeline shape and the citation
discipline, not pretending a template is a language model.

## Pipeline

```
question -> plan sub-queries -> search each -> dedupe near-duplicates
         -> score (relevance + source authority) -> extractive
            synthesis with citations -> report + trace
```

- `src/planner.py` - splits "X vs Y" and "X and Y" questions, adds a
  limitations/pitfalls angle for single topics, expands a few
  synonyms (mic -> microphone, spectrum -> fft...).
- `src/search.py` - TF-IDF-ish scoring over the in-memory corpus.
  This interface is where a real search API would slot in.
- `src/scoring.py` - blends normalised relevance with a per-source
  authority score; Jaccard-similarity dedupe (the corpus deliberately
  contains a near-duplicate document to prove it gets removed).
- `src/synthesis.py` - picks the most on-topic sentences per source,
  tags each with its source label. No sentence, no claim: if the
  corpus doesn't cover a topic, the report says so.
- `src/llm.py` - mock LLM, extractive only, never invents facts.
- `src/agent.py` - orchestrates the steps and records a trace so I
  can see where a bad report went wrong.

## Run it

```bash
python3 main.py "how does I2C work on ESP32" --trace
python3 main.py "MQTT vs I2C for sensor telemetry"
python3 main.py "FFT spectrum frequency resolution"
python3 -m unittest discover -s tests -v
```

## Sample output

Real run of `python3 main.py "MQTT vs I2C for sensor telemetry"`:

```
# MQTT vs I2C for sensor telemetry

Here is what 4 source(s) from the local corpus say about: MQTT vs I2C for sensor telemetry.

## Findings
- For sensor telemetry QoS 0 or 1 with a sensible keep-alive is typical. [S1]
- MQTT is a publish-subscribe protocol designed for unreliable networks and small devices. [S1]
- I2C is a two-wire bus using SDA for data and SCL for clock, both open-drain with pull-up resistors. [S2]
- The SSD1306 is a 128 by 64 monochrome OLED controller that usually sits at I2C address 0x3C. [S3]
- The raw readings are noticeably non-linear near the rails, so for anything quantitative you should calibrate against known voltages or use an external ADC like the ADS1115 over I2C. [S4]

## Sources
- [S1] MQTT for IoT telemetry (blog-summary, 2026) - score 0.88, matched: mqtt, sensor, telemetry
- [S2] How I2C works (textbook-summary, 2026) - score 0.55, matched: i2c
- [S3] Driving an SSD1306 OLED over I2C (lab-notes, 2026) - score 0.51, matched: i2c
- [S4] ESP32 ADC basics and pitfalls (lab-notes, 2026) - score 0.37, matched: i2c
```

## Limitations / next steps

- Corpus is 9 short documents I wrote; ranking quality on a real
  corpus is unproven, and TF-IDF has no idea what words mean.
- Synthesis is extractive, so findings can read a bit stitched
  together - that's the trade for guaranteed citations.
- Next: plug a real LLM in behind `src/llm.py`'s interface with a
  strict "only use these sentences" prompt, and try a bigger corpus
  of my own notes. Also a follow-up-question loop when coverage is
  thin.

MIT licensed. Built 30 Dec 2026.

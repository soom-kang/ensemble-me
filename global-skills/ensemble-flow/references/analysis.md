# A · Map the performance

Read `R/brief.md` and optional `R/ingest.tsv`. Reuse H's file IDs or number files F001 onward in numeric order. Sample the edges and interior of high-confidence nonperformance spans. Inspect uncertain spans closely. Use available footage, photos, sound, proxies and local timing data. Distinguish direct observations from inference. If you cannot locate performances, ask C and pause.

Write only under `R/analysis/`.

## Song index and cues

In `index.md`, map each source ID to its path, resolution and frame rate. State what you could see and hear. Assign chronological IDs S001 onward to performances, including separate takes of the same song. Link each ID to its matching TSV. Summarize tempo changes, lineup, positions, occlusions, usable crops and key cue IDs in three to five lines per song.

Write `<songId>.tsv` with this tab-separated header.

```text
cueId	sourceId	inMs	outMs	section	form	chorus	lead	response	framing	note	evidencePath
```

- Assign stable IDs such as S001-C001. Use source-relative integer milliseconds in [inMs, outMs). Split events crossing files into distinct cues and link them in note.
- Use section values phrase, entry, response, rest, reaction, intro or exclude. Mark song boundaries, phrase endings, chorus changes, trades, glances and usable opening exchanges. Reactions can overlap playing.
- Use form values intro, head, solo, trade, head-out, ending, tag or unknown. Count choruses from 1. Use unknown for missing facts. Link evidence by source and time or a short local excerpt. Omit full transcripts and beat arrays.

## Reference cache

C owns `work/ensemble-flow/_refs/references.md` in the project. Use one Markdown heading per reference ID followed by its project-relative path, size in bytes, modification time in UTC and the exact purpose from the brief. Reuse an entry only when all five fields match and its evidence is available. Reanalyze only missing, changed or uncertain entries.

A writes `R/analysis/references.md` in that format. For each reference give one or two techniques, their timestamps, musical triggers, evidence paths, a fixed-camera adaptation and its limits in five or six lines. C merges those entries into the cache after A returns. Retain unrelated entries and omit session credits.

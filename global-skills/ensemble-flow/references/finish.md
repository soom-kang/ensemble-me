# C · Resolve reviews and deliver

Start with V = v01 and the expected reports `creative.md` and `editorial.md` in `R/review/V/`. Omit a failed reviewer only with explicit permission. For later versions, expect only the reports requested for that version.

1. Wait for each requested task to finish successfully. Read the current reports, carry forward unresolved issues and group observations by final time. Use this version's timeline.tsv to recover the source cue. Fix supported defects such as clipped phrases, incorrect attribution and avoidable occlusion even if only one reviewer found them. Resolve taste disagreements against the chosen concept.
2. If no change is warranted, select V. At v03 stop regardless of remaining requests. Otherwise create the next cut directory, change only affected passages and regenerate the versioned outputs in [edit.md](edit.md). Keep earlier versions intact. Advance V.
3. If neither the timeline nor the relation between cuts and music changed, select V without a new review and disclose that choice. Otherwise ask E about affected timing and sync. Include D when the same changes affect pacing, reactions or a musical reveal. Route by impact regardless of who reported the issue.
4. Create `R/review/V/` for requested reports. For each reviewer use the SKILL.md follow procedure with key `creative-V` or `editorial-V`, replacing V with the version. Include the corresponding reviewer instructions, new Cut path, changed final ranges and Report path `R/review/V/<role>.md`. Wait for those reports and return to step 1, including at v03. Never launch the first review pair again.

If a serious defect remains, return the candidate path and blocker without labeling it a master. Otherwise deliver the selected candidate as `output/ensemble-flow/<run-id>/master.mp4` with its matching `chapters.txt`. Preserve existing deliveries. Identify the selected version, changes, limitations and any unreviewed passages. Do not publish.

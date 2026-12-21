# Editing foundation

## Build the film around the performance

Review the full source inventory before editing. Note gaps in what could be heard or seen. Use photos only for their assigned purpose. Keep complete ensemble performances in recording order, including space left for a soloist. Remove tuning, false starts, unrelated conversation and stray practice sounds outside the music. A short exchange or rehearsal moment can open the film if it sets up what we hear next. Protect pickups, quiet passages and the room sound through the last decay.

Follow the head, lead changes, bass chorus, trades and return as heard. A horn, piano or guitar may lead first, another may answer, then bass and drum exchanges may follow. Skip absent sections. Give each actual solo a visible point of focus. Try a moving crop into the attack, a rhythmic cut to the answering player or type shaped by the instrument’s phrase. During trades let the length of each reply determine when attention moves.

Aim for the relaxed confidence of a live jazz room. Let each retained shot earn its place through story, emotion, rhythm or visual detail. Explore techniques beyond the examples below when the music suggests a better idea.

## What the first cut should show

- **Musical phrasing.** Listen before cutting. Keep the pickup, rests, accompanied solos and final decay. Preserve the original audio and playback speed through every change of framing.

## Choose the smallest frame that tells the story

**Individual first.** KNOWER’s Time Traveler is the primary cut reference. Follow the current player’s hands, instrument, face and the listener’s response. Even on a sustained lead, move from fingers to expression when the phrase changes. Some softness is fine. Keep the fingers, valves or sticks producing the sound visible when they matter. Give every player a moment across the film without equal-time quotas. Try LAX’s fluid push and pull within a single angle.

**Split for a connection.** Borrow the panel reveals of Evangeline & Vulfmon’s Feels Like Forever when parts enter in sequence or answers overlap. Keep the first player on the same side, open a synchronized crop beside them and add panels only as needed. Every panel shows the same instant. If hands become hard to read, reduce to two panels or cut between individuals. Expand the new lead’s panel into a single as attention settles. A split remains a split even if it shows everyone.

**Group for a direct exchange.** A continuous view of several players but only part of the band is a group shot. Hold it just through the interaction. In a duo, a single view of both players counts as a full shot.

**Full shot (wide) only when essential.** Use The Consouls’ K.K. Cruisin’ for spatial balance and sightlines and Vulfpeck’s Give Me Something for entry and exit around riffs and accents. Open to the whole band only when a shared gesture or exchange would be lost in tighter views. Enter as it starts and return to the next lead or reaction as soon as it reads. Simultaneous entrances alone do not require a wide. Avoid routine establishing shots and wide resets between phrases. If obstruction makes the wide the only legible view, leave it as soon as a tighter view works. Never force a wide or split, set a seconds cap or shorten the music to shorten a shot.

For example, pair the pianist’s riff with the bassist’s reply in two panels. If the drummer’s cue to the whole room would be missed, briefly reveal the room, then return to the settling sticks while the sound decays. Skip that reveal if the panels already tell the story.

## Record the decision

When merging independent proposals, C records every group and full shot against its cueId in the Run’s `direction/edit.tsv`. Use `crop` for shot class and framing and `timing` for entry and return cues. Append the need and any exception to the existing `origin` cell, preserving sources, techniques, limitations and alternatives. Example addition: “Full band nod visible only together → return on drum reply.” Keep the existing columns in order: `cueId action crop motion text timing origin` (tab-separated). Use A’s cue IDs. Separate additions within origin with “ | ” and avoid embedded tabs. For a shared grade or cadence choice, note its scope on the first affected cue and record exceptions where they occur. Follow [visual QA](VISUAL_QA.md) for review.

## Cadence and delivery

Default to a constant 24 fps master even when the global brief suggests the source rate. Consider 30 fps for a moving crop and 60 fps for a fast gesture (60000/1001 for 59.94 footage). Use mixed rates only where the source and the complete output path support the intended presentation timestamps. Keep the original audio clock. Never interpolate or retime.

Check the actual output timestamps and sync around each change. If higher rates cannot be confirmed, deliver at constant 24 fps after checking sync. Record the choice and limitations in the affected edit.tsv origin and disclose them at delivery. A faster overlay alone does not establish a faster master. Treat unresolved sync loss as a blocker.

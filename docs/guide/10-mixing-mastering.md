# Mixing and mastering a rehearsal recorded on one camera

**English** · [한국어](10-mixing-mastering.ko.md) · [Contents](../../README.md#getting-to-know-ensemble-me) · [Production workflow](../workflow.md)

At 42 seconds in our fictional sextet’s first song, A holds a note and a guitar answers. A cymbal near the camera masks the start of the reply. Turn up the volume and the cymbal gets louder too.

**Mixing** addresses those few seconds. Can you hear the guitar come in and still follow the bass underneath? **Mastering** sets the level and peak headroom of the assembled film while preserving the contrast between a quiet tune and the whole band playing out.

## What do I choose on the first song?

For a new Run using **matching 2.2.0 candidates** of Ensemble Me and Ensemble Flow, you can include a listening goal with the lineup.

> $ensemble-flow Please edit today’s rehearsal. A sang and played guitar, B played guitar, C played alto sax, D played bass, E played drums and F played keys. When the guitar takes over the melody from the singer, I still want to hear the bass and keys. Let me compare with the original.

![Cuts 1 and 2 share one soundtrack. Compare the original and the mix separately as X and Y. Approve the resulting picture and sound together at 720p to carry that AAC into the 1080p master.](figures/08-audio.svg)

[Full size](figures/08-audio.svg) · [Open HTML](figures/src/08-audio.html)

- **Cuts 1 and 2** share one soundtrack. Would you stay with A or widen the shot to catch the guitar? With a director already chosen, you review one cut.
- **X and Y** contain the original and the proposed mix in a hidden order. Each pair of excerpts covers the same passage with loudness matched to within 0.2 LU. Either letter goes with either cut.
- **Original only** skips separation and X/Y. Confirm that you want to keep the original when you review the picture. If you choose the original after comparing X/Y, the mix stays in the Run as history.

Follow the melody on the first listen. At the same playback volume, follow just the backing on the second. A useful reply might be this short.

> Picture 2, sound X. At 42 seconds I can still hear the first bass note after the guitar comes in.

If both sound odd, say what you hear and when. You can compare sound again while keeping your picture choice. The first song sets the **approach** for the rest of the film. You hear the assembled result at 720p.

## What can one camera tell us?

The ears listen to every original and mark changes of lead and backing on the [music map](04-music-map.md). For a mix, Demucs (`htdemucs_ft`) runs locally and estimates four groups called stems. They are **drums, bass, vocals and other**. A sound the camera never captured cannot be recovered.

Both guitars and the keys can land in `other`. Lifting that group may bring the keys too far forward. Try dipping the masking frequency in the drums just as the cymbal rings. If the guitar thins out too, or the room sound starts to ripple, try a small EQ move on the recording itself or leave the passage alone. The stems alone cannot tell us whether A or B played the reply or identify two overlapping singers.

**B and C describe mixing methods.** B adjusts a stem directly. C reads how loud it is. X and Y are just the blind listening labels for the original and a proposed mix.

![B adds just the change in the drum stem to the recording. C uses the drum level to control EQ on the recording itself.](figures/09-signal.svg)

[Full size](figures/09-signal.svg) · [Open HTML](figures/src/09-signal.html)

| Request | What changes | When to use it |
|---|---|---|
| B · `balanced` | Add just the difference between a processed stem and the same stem before processing, confined to the phrase. Gain stays within ±1 dB and absolute EQ moves total at most 2 dB. | The default proposal for a few bars where you can hear what masks the lead or backing. |
| C · `control` | The stem’s changing level guides a single EQ band on the original within ±1 dB. No separated waveform enters the mix. | Useful when instruments bleed into one another or ambience sounds unnatural. B can use this approach for a single phrase too. |
| `studio` | On request, allow up to ±2 dB of gain, 3 dB of total EQ and ±1 dB of stereo balance. Panning is disabled for near-mono sources. | Ask for this when dynamics or room sound need attention. |
| `original` | Join camera files and apply short edge fades while keeping the recorded level. | Keep the balance as the camera heard it. |

Pedalboard handles EQ and level changes. A confirmed persistent noise can get a narrow cut of up to 2 dB. Studio compression is limited to a 2:1 ratio and 2 dB of gain reduction. A single short reflection (5–30 ms) is available on request for a confirmed dry recording.

In `studio`, Matchering can produce a second candidate using a local stereo reference you specify and authorize. The song and reference must each be at most 15 minutes long. A held or exempt passage rules out reference matching. The in-house mix stays selected unless listening to both versions justifies the reference treatment.

## Which mix gets offered?

Where possible, the ears choose about 20 seconds each of quiet backing, a change of lead and loud ensemble playing. They compare the original and the mix across one to three excerpts. When useful, they also listen to the same excerpts with one broad, fixed EQ adjustment. Bitwize’s [mix-engineer](../../.agents/skills/mix-engineer/SKILL.md) and [mastering-engineer](../../.agents/skills/mastering-engineer/SKILL.md) supply listening guidance.

| Passage | What to listen for |
|---|---|
| Quiet backing | Can you hear the bass attack and the keys decay naturally into the room? |
| Handoff at 42 seconds | Does A’s note finish cleanly? Can you distinguish the guitar entrance from the next bass note? |
| Full band | Do the cymbals ripple or the hits sound doubled? Does the center hold up in mono? |

A candidate must improve the lead or backing against the comparison versions while preserving the other part and the room sound. If the benefit is unclear, the coordinator asks whether to try again or keep the original. Work stops if the ears cannot listen or the listening record belongs to a different mix.

## How loud will the film be?

With enhancement selected, each remaining song gets its own listening pass and adjustments to tone and dynamics. The assembled film then gets **one gain change across all songs**, including any passages you agreed to leave unmixed. Listen for changes in level between songs when you review the film.

| Whole film at 720p | Enhanced | Original |
|---|---|---|
| Level | Use the smaller gain allowed by integrated loudness of −16 LUFS-I and a true peak of −2 dBTP. | 0 dB gain |
| Soundtrack | 48 kHz stereo AAC-LC at 384 kbps | 48 kHz stereo AAC-LC at 320 kbps |
| After encoding | Decode and measure again. Above −1 dBTP, lower gain and re-encode once. Stop if the peak is still too high. | Keep the recorded level and flag known distortion. |

For example, a film at −21 LUFS-I with a peak of −5 dBTP has room for 5 dB by loudness but only 3 dB by peak. **Add 3 dB** and the film reaches about −18 LUFS-I before encoding. These are workshop settings for video delivery. Playback levels can vary by service.

Once you **approve picture and sound together at 720p**, the workshop copies the approved AAC into the 1080p master and checks its packets and playback timing. Any change to the sound needs a new whole-film approval. You make the final call on completion and publication.

## Setup and resuming a Run

Before a new Run, see [Mac setup](../../README.md#set-up-a-mac) and [audio setup and commands (Korean)](../../workshop/AUDIO.md). Mixing requires the `audio` extra and local model weights. Reference matching also needs `reference`. There are no installs or downloads during production. Older Runs keep their starting versions and audio policy.

---

[Previous · The full edit](09-journey.md) | [Contents](../../README.md#getting-to-know-ensemble-me)

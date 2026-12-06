# The Distance: final production QC report

**Deliverables**
- `The_Distance_F-35.pptx`: 32 slides, 7.96 MB, fully editable.
- `The_Distance_Presenter_Script.docx`: the complete spoken script, with ▶ CLICK and ❚❚ PAUSE cues.

**Testing limits**
- **Not tested here:** this cloud environment has no Microsoft PowerPoint, and no computer with PowerPoint could be connected to this session. So I could **not** run Slide Show mode, and no motion, Morph or sound has been watched. I have not claimed otherwise.
- **Tested here:** the PowerPoint file itself (XML structure and timing), a PDF export of every slide, close-up renders and outside sources.
- **Still to run:** the 5-minute PowerPoint test in section 6.

## 1. Tests performed

| Area | Test | Result |
|---|---|---|
| File integrity | OpenXML schema validation | Passed |
| Navigation | All hyperlinks checked: 7 map panels, top menu, carousel « Previous / Next », ◂ MISSION MAP on every chapter slide | 0 broken |
| Transitions | Transition type on every slide | Slides 2–31: Morph. Slides 1 and 32: Fade (deliberate). No auto-advance timings, so the presenter controls every slide |
| Zoom paths | Each chapter opener (slides 3, 5, 13, 16, 19, 26, 31) has exactly one Zoom background object, matched by name to its map panel, and that object has no animation. No snapshot pictures or fade-outs (the cause of the earlier flash) are left anywhere | Passed |
| Morph flicker risk | Searched for Morph-matched objects that also have entrance animations (these can vanish and reappear). Found on slides 1, 3 and 26; checked that the same object is not on the slide before | No flicker in forward playback. Only stepping *back* from 27 to 26 re-plays the wheel build. Harmless; left unchanged |
| Animations | Every animation target exists; no duplicate Morph names; no unintended exit effects (one deliberate radar "blip" on slide 1) | Passed |
| Timings | Length of each automatic build | All under 8 s. The longest are the slide 1 opening (7.4 s) and the slide 31 timeline (8 s), and the narration runs over both. Slides 17 and 26 have slow background rotations that loop until the slide ends; they don't block clicks |
| Click cues | Deck vs. script, slide by slide | 37 = 37 |
| Branding | Logo files compared byte-for-byte with the PDO template; size, position and aspect ratio on all 32 slides; full colour audit | Official files, unaltered, native proportions. 5.2 in centred above the title on slide 1, 4.4 in on slides 2–31, 6.6 in on slide 32. No colour outside the PDO template palette |
| Visual | Full contact sheet of all 32 slides. Close-up renders of slides 1, 16, 31 and 32 | One issue found (below). Otherwise clean |

## 2. Issues found and corrections made

| # | Issue | Correction |
|---|---|---|
| 1 | **Slide 1:** the letter-spaced line "After the Al Daheeh documentary (Arabic)" was wider than the title plate, and its end nearly touched the jet's wing tip | Letter spacing tightened. The line is now centred under the title plate, clear of the jet. Nothing else on the slide changed |

The rebuilt file was compared with the previous one part by part. Only slide 1 changed. Section IDs are regenerated on each build, which is harmless. Zoom transitions were **not** modified.

## 3. Factual accuracy

| Claim on the slides | Status | Note |
|---|---|---|
| 102 Israeli aircraft lost, October 1973 | **Verified**: the official IAF figure | Some accounts give up to about 105 |
| "Almost all shot down from the ground" | **Attributed** to the Times of Israel report shown in the video | Independent studies put about 90% down to missiles and anti-aircraft fire, so "almost all" is a slight simplification. Acceptable as attributed; no change made |
| F-35 used over **Syria** | **Verified** | First combat use announced by the IAF in May 2018 |
| F-35 used over **Iran** | **Verified** | IDF statements on the June 2025 strikes and the 2026 operations, including the first F-35 air-to-air kill of a manned aircraft (Yak-130, March 2026) |
| F-35 used over **Gaza** | **Verified** in general terms | The IDF has confirmed F-35I strikes in Gaza; individual missions are not itemised |
| F-35 used over **Yemen** | **Reported, not independently confirmed** | The Hodeidah strike of 20 July 2024 is confirmed. F-35 participation rests on Israeli and Yemeni reporting; one detailed account describes F-15s in the strike role. Acceptable as worded; for a stricter version, attribute this line to the documentary |
| Gaza "an area with no air defence" | **Documentary's characterisation** | Already attributed on the slide ("in the documentary's words") |
| Earlier corrections (Renbarger quote, B-29 43 m, Silverplate, Mach figures, preliminary $1 trillion estimate) | Verified in the previous pass | See `Source_and_Accuracy_Report.md` |

**No factual change was made in this pass.** One item is for your decision: the Yemen line.

## 4. Timing (estimate)

| Pace | Duration |
|---|---|
| 120 words/min | 14:04 |
| **130 words/min (realistic presentation pace)** | **13:00** |
| 140 words/min | 12:06 |

- The script has 1,643 spoken words, including about 22 s of marked pauses.
- Slide 31 is the longest at about 64 s, including the pause. The script keeps ❚❚ PAUSE before "Can we still call this a war?".
- Every pace stays under the 15-minute maximum.
- These figures are estimated from the word count; a stopwatch rehearsal is the true test.

## 5. Remaining limitations

1. Slide Show playback (Morph, Zoom, animations, sound) has not been watched in PowerPoint.
2. Timing is an estimate, not a timed run-through.
3. Morph needs PowerPoint 2019, Microsoft 365 or PowerPoint for Mac 2019+. Older versions show a plain fade.

## 6. Five-minute PowerPoint test (please run once, on the presenting laptop)

1. Run the Slide Show from slide 1. Confirm the title builds cleanly and the impact sound plays.
2. On the map (slide 2), click each of the 7 panels and return with ◂ MISSION MAP each time. In both directions, watch for any frame where the full slide appears and then disappears.
3. Click through the carousel (slides 6–10), then use « Previous.
4. Click through slide 31 and check that the final question arrives last, alone, after its pause.
5. Report any problem with its slide number and click.

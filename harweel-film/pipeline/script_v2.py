"""V2 screenplay data — director's revision.

Facts are unchanged from the original Arabic source video (see SCREENPLAY.md fact sheet).
Each line: (speaker, text, mood). Speakers: T = Teacher, E = Engineer.
Moods drive expression heads: neutral, happy, surprised, curious, worried, laugh, proud.
"""

SHOTS = [
    # ---------------- ACT 1 · THE HOOK (underground first) ----------------
    ("h1", "under_descent", [
        ("T", "Deep beneath the desert, something has been locked away for a very, very long time.", "neutral"),
    ], 0.6),
    ("h2", "under_reveal", [
        ("T", "Oil. Sealed between giant layers of salt.", "neutral"),
        ("T", "So how do you reach oil that the earth itself has hidden?", "curious"),
    ], 0.8),
    ("h3", "rise_title", [], 3.6),

    # ---------------- ACT 2 · HARWEEL & THE MEETING ----------------
    ("m1", "aerial_intro", [
        ("T", "This is Harweel, in southern Oman. In 1997, Petroleum Development Oman found oil here, hidden in a very unusual way.", "neutral"),
    ], 0.4),
    ("m2", "meet_arrive", [], 3.4),
    ("m3", "meet_walk", [
        ("E", "Good morning! You must be the one asking about the oil under the salt.", "happy"),
        ("T", "Guilty. I hear it's quite a story.", "happy"),
    ], 0.2),
    ("m4", "meet_talk", [
        ("E", "Finding it was one thing. Getting it out was the real challenge.", "neutral"),
        ("T", "Then show me.", "curious"),
    ], 0.6),

    # ---------------- ACT 3 · THE GEOLOGY ----------------
    ("g1", "block_stage", [
        ("T", "So the oil is sitting in a big underground lake?", "curious"),
        ("E", "That's what most people imagine. But no.", "laugh"),
    ], 0.2),
    ("g2", "block_dive", [
        ("E", "It's held inside the rock itself, in layers sandwiched between thick salt, three to five kilometres down.", "neutral"),
    ], 0.4),
    ("g3", "block_time", [
        ("E", "And the source rocks that made this oil formed about five hundred and forty million years ago.", "neutral"),
        ("T", "Five hundred and forty million years?", "surprised"),
        ("E", "Some of the oldest commercial oil in the world.", "proud"),
    ], 0.5),
    ("g4", "map_cluster", [
        ("E", "And Harweel wasn't alone. Zalzala, Sakhiya and Dafiq were found around it. Together, the Harweel cluster.", "neutral"),
        ("E", "The first oil came from Zalzala, in 2004.", "neutral"),
    ], 0.6),

    # ---------------- ACT 4 · THE CHALLENGE ----------------
    ("c1", "ask_why", [
        ("T", "So if the oil is right there, why not just drill and pump it out?", "curious"),
        ("E", "Three reasons.", "neutral"),
    ], 0.2),
    ("c2", "pores", [
        ("E", "First, the rock is incredibly tight. The oil can barely move through it.", "neutral"),
    ], 0.6),
    ("c3", "pressure", [
        ("E", "Second, the pressure. In most of the reservoirs, it reaches fourteen thousand psi.", "neutral"),
    ], 0.6),
    ("c4", "sour", [
        ("E", "And third, the gas that comes up with the oil is sour.", "neutral"),
        ("T", "Sour? Like lemons?", "curious"),
        ("E", "Not quite. Sour means it contains hydrogen sulphide. H. two. S.", "laugh"),
    ], 0.5),
    ("c5", "bar10", [
        ("T", "So what does all that mean?", "worried"),
        ("E", "Without a solution, we would recover only about one tenth of the oil.", "neutral"),
    ], 0.8),

    # ---------------- ACT 5 · THE SOLUTION ----------------
    ("s1", "idea", [
        ("E", "So the engineers had an idea. Take that sour gas...", "neutral"),
        ("T", "...and get rid of it?", "curious"),
        ("E", "...and inject it back into the reservoirs, together with gas from the nearby Rabab field.", "happy"),
        ("T", "Wait. You put gas back in? I thought we were trying to get things out!", "surprised"),
        ("E", "I know, it sounds backwards. Watch.", "laugh"),
    ], 0.3),
    ("s2", "gas_follow", [], 4.2),
    ("s3", "reservoir_flow", [
        ("E", "The gas dissolves in the oil, and helps it move towards the production wells.", "neutral"),
    ], 1.0),
    ("s4", "cutaway_wide", [
        ("T", "So the problem gas becomes the solution!", "happy"),
        ("E", "Exactly.", "proud"),
    ], 0.8),
    ("s5", "bar30", [
        ("E", "It was tested first in the Zalzala field. Recovery was expected to rise from a tenth, to more than thirty percent.", "neutral"),
    ], 1.0),

    # ---------------- ACT 6 · THE REAL HARWEEL ----------------
    ("r1", "drive", [
        ("E", "In 2014, full gas injection began at Zalzala, and reached full capacity a year later.", "neutral"),
    ], 0.4),
    ("r2", "rhip", [
        ("E", "Then, in 2019, the Rabab Harweel Integrated Project started production. At the time, the largest project in the company's history.", "proud"),
    ], 0.5),
    ("r3", "map_routes", [
        ("T", "And where does all that gas go?", "curious"),
        ("E", "Sweet gas flows into the Salalah gas line. Condensate goes to the main oil line, via Marmul.", "neutral"),
        ("E", "And in 2024, a new one hundred and seventy six kilometre gas line was added beside the old one, from Harweel to Raysut.", "neutral"),
    ], 0.8),

    # ---------------- ACT 7 · THE RESULT ----------------
    ("x1", "result", [
        ("T", "And the result?", "curious"),
        ("E", "By 2024, gas injection at Zalzala alone had produced about fifty four million extra barrels.", "proud"),
    ], 1.4),

    # ---------------- ACT 8 · FINALE ----------------
    ("f1", "finale_ridge", [
        ("T", "Oil once trapped in salt...", "neutral"),
        ("E", "...and today, the start of gas that reaches Salalah.", "proud"),
        ("T", "Not bad for a field that didn't want to be found.", "happy"),
        ("E", "It took a lot of people to get here.", "happy"),
    ], 0.6),
    ("f2", "finale_crane", [], 3.2),
    ("f3", "logo", [], 5.0),
]

VOICES = {"T": ("bm_george", "en-gb", 0.95), "E": ("am_michael", "en-us", 1.0)}
GAP = 0.28        # pause between lines of different speakers
GAP_SAME = 0.18   # pause between lines of the same speaker

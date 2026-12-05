"""Screenplay data: single source of truth for dialogue, shot order and visuals.

Every fact below is taken from the original source video (Arabic infographic,
~116 s). English is an adaptation, not a literal translation.
Speakers: T = Teacher, E = Engineer, None = silent beat.
"""

# Each shot: id, visual key, list of (speaker, line), extra seconds of hold
SHOTS = [
    # --- SCENE 01 — THE MYSTERY -------------------------------------------
    ("s01a", "aerial", [
        ("T", "Southern Oman. Endless sand, as far as the eye can see."),
    ], 0.6),
    ("s01b", "dive", [
        ("T", "But the real story lies three to five kilometres beneath it."),
    ], 0.4),
    ("s01c", "reveal", [
        ("T", "Oil. Locked between layers of salt."),
    ], 1.6),

    # --- SCENE 02 — MEET THE TEACHER AND ENGINEER ---------------------------
    ("s02a", "meet_teacher", [
        ("T", "Welcome to Harweel. In 1997, Petroleum Development Oman found oil here, hidden in a very unusual way."),
    ], 0.3),
    ("s02b", "meet_arrive", [
        (None, ""),
    ], 2.6),
    ("s02c", "meet_talk", [
        ("E", "Unusual is the right word. Finding it was one thing. Getting it out was another story."),
        ("T", "So how did the oil get trapped? And how did engineers reach it?"),
        ("E", "Let me show you."),
    ], 0.4),

    # --- SCENE 03 — TRAVELLING BACK IN TIME ---------------------------------
    ("s03a", "geo_block", [
        ("E", "The oil sits in rock layers sandwiched between thick beds of salt, three to five kilometres down."),
    ], 0.3),
    ("s03b", "geo_time", [
        ("T", "And the rocks that made this oil formed about five hundred and forty million years ago."),
        ("T", "That makes it some of the oldest commercial oil in the world."),
    ], 0.5),
    ("s03c", "cluster", [
        ("E", "Similar fields were found around it: Zalzala, Sakhiya and Dafiq. Together, the Harweel cluster."),
        ("E", "And in 2004, the first oil came from Zalzala."),
    ], 0.5),

    # --- SCENE 04 — THE CHALLENGE ------------------------------------------
    ("s04a", "pores", [
        ("T", "But if the oil is there, why can't we just pump it out?"),
        ("E", "Three reasons. First, the rock is very tight. The oil simply can't move through it easily."),
    ], 0.6),
    ("s04b", "pressure", [
        ("E", "Second, the pressure. In most of the reservoirs it reaches fourteen thousand psi."),
    ], 0.4),
    ("s04c", "h2s", [
        ("E", "And third, the gas that comes up with the oil is sour. It contains hydrogen sulphide."),
    ], 0.4),
    ("s04d", "bar10", [
        ("T", "So without a solution?"),
        ("E", "We would recover only about one tenth of the oil."),
    ], 0.6),

    # --- SCENE 05 — THE SOLUTION: GAS INJECTION -----------------------------
    ("s05a", "inject_a", [
        ("E", "Then came the idea. Inject that sour gas back into the reservoirs, together with gas from the nearby Rabab field."),
    ], 0.3),
    ("s05b", "inject_b", [
        ("E", "The gas dissolves in the oil, and helps it move towards the production wells."),
        ("T", "So the problem gas becomes the solution."),
    ], 0.6),
    ("s05c", "bar30", [
        ("E", "Exactly. It was tested first in the Zalzala field. Recovery was expected to rise from a tenth, to more than thirty percent."),
    ], 0.8),

    # --- SCENE 06 — THE REAL INDUSTRIAL STORY ------------------------------
    ("s06a", "drive", [
        ("E", "In 2014, full gas injection started at Zalzala, and it reached full capacity a year later."),
    ], 0.3),
    ("s06b", "rhip", [
        ("E", "In 2019, the Rabab Harweel Integrated Project started production. At the time, the largest project in the company's history."),
    ], 0.4),
    ("s06c", "map_gas", [
        ("T", "And where does all that gas go?"),
        ("E", "Sweet gas flows into the Salalah gas line, and condensate goes to the main oil line, via Marmul."),
    ], 0.4),
    ("s06d", "map_176", [
        ("E", "In 2024, a new one hundred and seventy six kilometre gas line was added beside the old one, from Harweel to Raysut."),
    ], 0.5),

    # --- SCENE 07 — RESULTS --------------------------------------------------
    ("s07a", "counter54", [
        ("T", "And the result? By 2024, injection at Zalzala alone had produced about fifty four million extra barrels."),
    ], 0.8),

    # --- SCENE 08 — CONCLUSION ----------------------------------------------
    ("s08a", "finale", [
        ("T", "This is Harweel. Oil once trapped in salt..."),
        ("E", "...and today, the start of gas that reaches Salalah. Thanks to the engineers, and the people, behind it."),
    ], 1.4),
    ("s08b", "logo", [
        (None, ""),
    ], 4.5),
]

VOICES = {
    "T": "en_GB-alan-medium",   # warm British storyteller
    "E": "en_US-ryan-high",     # calm, confident American engineer
}

# Lip-sync / speaking pace (Piper length_scale: >1 slower)
PACE = {"T": 0.97, "E": 0.92}
GAP = 0.18  # seconds between consecutive lines inside a shot

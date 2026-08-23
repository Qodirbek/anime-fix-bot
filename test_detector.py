from formatter import detect_episode

examples = [
    "24-qism",
    "[24]",
    "(24)",
    "Episode 24",
    "ep. 24",
    "24/24",
    "#24",
    "720p 24",
    "Jodugarlar jangi [24-qism]",
    "24",
    "Фильм серия 24",
    "24-qism 1080p",
    "video_24.mp4",
    "24 va boshqa vd"
]

for ex in examples:
    print(f"{ex!r} -> {detect_episode(ex)}")

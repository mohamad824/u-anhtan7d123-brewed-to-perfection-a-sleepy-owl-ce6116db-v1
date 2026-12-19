[![make.fun · u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![rank](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/mohamad824/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db-v1/rank.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![reward](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/mohamad824/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db-v1/reward.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)

# Brewed to Perfection: A Sleepy Owl Barista's First Latte Art

A tiny, sleepy owl barista in a teal cafe apron — one eye half-shut, feathers
ruffled, tongue out in concentration — pours steamed milk from a steel pitcher
into an oversized ceramic mug, revealing a hilariously crooked heart: one lobe
far too big, the tip leaning, and a drip escaping across the coffee.

`main.py` is a self-contained Python 3 standard-library program (no PIL). It
paints the scene procedurally with its own anti-aliased shape rasterizer
(gradients, soft shadows, highlights, steam curls) and encodes the result as
a 1024×1024 PNG using only `zlib` and `struct`, writing it to
`/output/entry.png`. Output is deterministic: repeated runs are byte-identical.

Run: `python3 -P -s main.py`

"""The live parts of the profile: rock, paper, scissors and the star sky.
Run by .github/workflows/game.yml when someone opens an issue from the README."""
import json, os, random, re

MOVES = ["rock", "paper", "scissors"]
BEATS = {"rock": "scissors", "paper": "rock", "scissors": "paper"}
OWNER = os.environ["GITHUB_REPOSITORY"].split("/")[0]
TITLE = os.environ.get("ISSUE_TITLE", "").strip().lower()
PLAYER = os.environ.get("PLAYER", "")
NAMED = 24  # newest stars that show a name; older ones stay in the sky without one
GLYPHS = json.load(open("glyphs.json", encoding="utf-8"))


def load(path, default):
    try:
        return json.load(open(path, encoding="utf-8"))
    except FileNotFoundError:
        return default


def text(s, x, y, size, fill, font="s", anchor="m", limit=None):
    """Draw text as shapes, because README images can't load fonts."""
    glyphs = [GLYPHS[font].get(c, GLYPHS[font]["-"]) for c in s]
    width = sum(g[0] for g in glyphs) * size / 1000
    if limit and width > limit:
        size, width = size * limit / width, limit
    x -= {"l": 0, "m": width / 2, "r": width}[anchor]
    k, out = size / 1000, ""
    for advance, path in glyphs:
        if path:
            out += f'<path transform="translate({x:.1f} {y}) scale({k:.4f})" d="{path}"/>'
        x += advance * k
    return f'<g fill="{fill}">{out}</g>'


def draw_sky(stars):
    place = random.Random(7)
    spots = [(125 + c * 250 + (-42 if r % 2 else 42) + place.randint(-24, 24), 208 + r * 58 + place.randint(-7, 7))
             for r in range(6) for c in range(4)]
    place.shuffle(spots)
    art, dots = "", random.Random(11)
    for _ in stars[:-NAMED]:
        art += f'<use href="#S" transform="translate({dots.randint(30, 970)} {dots.randint(150, 520)}) scale(.5)"/>'
    first = max(0, len(stars) - NAMED)
    for n, name in enumerate(stars[first:], first):
        x, y = spots[n % NAMED]
        art += f'<use href="#S" x="{x}" y="{y}"/>' + text(name, x, y + 36, 24, "#ffe9b8", limit=210)
    count = f"{len(stars)} star{'' if len(stars) == 1 else 's'} lit so far"
    sky = open("stars-base.svg", encoding="utf-8").read()
    sky = sky.replace("<!--COUNT-->", text(count, 500, 150, 28, "#aeb8ea")).replace("<!--STARS-->", art)
    open("stars.svg", "w", encoding="utf-8").write(sky)


def draw_score(score):
    art = '<rect width="1000" height="250" fill="#0b2f73"/>'
    for i, (key, label) in enumerate((("visitors", "Visitors"), ("robot", "Robot hand"), ("draws", "Draws"))):
        x = 26 + i * 322
        art += f'<rect x="{x}" y="24" width="304" height="144" rx="24" fill="#082457"/>'
        art += text(str(score[key]), x + 152, 108, 80, "#ffd23f", "b", limit=270)
        art += text(label, x + 152, 148, 28, "#cfe0ff")
    last = score.get("last")
    line = f"{last[0]} played {last[1]}. My hand played {last[2]}." if last else "No games yet. Be the first to play."
    art += text(line, 500, 218, 32, "#ffffff", limit=940)
    open("score.svg", "w", encoding="utf-8").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 250" width="1000" height="250">{art}</svg>')


score = load("score.json", {"visitors": 0, "robot": 0, "draws": 0})
stars = load("stars.json", [OWNER])
readme = open("README.md", encoding="utf-8").read()
home = f"https://github.com/{OWNER}"
move = re.fullmatch(r"rps\|(rock|paper|scissors)", TITLE)
reply = ""

if re.fullmatch(r"[A-Za-z0-9-]{1,39}", PLAYER):
    if move:
        you, me = move[1], random.choice(MOVES)
        if you == me:
            key, result = "draws", "It's a draw"
        elif BEATS[you] == me:
            key, result = "visitors", "You win"
        else:
            key, result = "robot", "The robot wins"
        score[key] += 1
        score["last"] = [PLAYER, you, me]
        readme = re.sub(r'src="hand[a-z-]*\.svg"', f'src="hand-{me}.svg"', readme)
        reply = f"You played **{you}**, my robot hand played **{me}**. {result}!\n\n[See the scoreboard]({home})"
    elif TITLE == "star|light":
        if PLAYER in stars:
            reply = f"Your star is already shining. [See the sky]({home})"
        else:
            stars.append(PLAYER)
            reply = f"Your star is lit. [See it in the sky]({home})\n\nIt can take a few minutes to appear."

if reply:
    open("reply.txt", "w", encoding="utf-8").write(reply)
    json.dump(score, open("score.json", "w"))
    json.dump(stars, open("stars.json", "w"))
draw_sky(stars)
draw_score(score)
# A new number after ?v= makes browsers fetch the new picture
readme = re.sub(r"stars\.svg\?v=\d+", f"stars.svg?v={len(stars)}", readme)
games = score["visitors"] + score["robot"] + score["draws"]
readme = re.sub(r"score\.svg\?v=\d+", f"score.svg?v={games}", readme)
open("README.md", "w", encoding="utf-8").write(readme)

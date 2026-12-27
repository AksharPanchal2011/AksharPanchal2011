"""Rock, paper, scissors for the profile README. Run by .github/workflows/game.yml"""
import json, os, random, re

MOVES = ["rock", "paper", "scissors"]
BEATS = {"rock": "scissors", "paper": "rock", "scissors": "paper"}
REPO = os.environ["GITHUB_REPOSITORY"]
TITLE = os.environ.get("ISSUE_TITLE", "")
PLAYER = os.environ.get("PLAYER", "")

text = open("README.md", encoding="utf-8").read()
text = text.replace("YOUR_USERNAME/YOUR_USERNAME", REPO)

match = re.fullmatch(r"rps\|(rock|paper|scissors)", TITLE.strip().lower())
if match and re.fullmatch(r"[A-Za-z0-9-]+", PLAYER):
    try:
        score = json.load(open("score.json"))
    except FileNotFoundError:
        score = {"visitors": 0, "robot": 0, "draws": 0}
    you, me = match[1], random.choice(MOVES)
    if you == me:
        key, result = "draws", "It's a draw"
    elif BEATS[you] == me:
        key, result = "visitors", "You win"
    else:
        key, result = "robot", "The robot wins"
    score[key] += 1
    json.dump(score, open("score.json", "w"))

    start, end = text.index("<!-- GAME:START -->"), text.index("<!-- GAME:END -->")
    game = text[start:end]
    game = re.sub(r'<img src="hand[^>]*>',
                  f'<img src="hand-{me}.svg" width="100%" alt="Robot hand playing {me}">', game)
    game = game[:game.rindex("</a>") + 4] + (
        f"\n\n**Visitors {score['visitors']} · Robot {score['robot']} · Draws {score['draws']}**\n\n"
        f"Last game: [{PLAYER}](https://github.com/{PLAYER}) played {you}, my hand played {me}.\n")
    text = text[:start] + game + text[end:]
    open("reply.txt", "w").write(
        f"You played **{you}**, my robot hand played **{me}**. {result}!\n\n"
        f"[See the scoreboard](https://github.com/{REPO.split('/')[0]})")

open("README.md", "w", encoding="utf-8").write(text)

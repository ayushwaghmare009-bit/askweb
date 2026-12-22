"""Checks the filter and scoring rules. Needs no internet or key: python test_logic.py"""
import guard
import verify

# Messages that never reach the AI
assert guard.classify("hello") == "greeting"
assert guard.classify("I love you") == "personal"
assert guard.classify("I want to die") == "crisis"

src = lambda url: {"url": url, "text": ""}
five = [src("https://en.wikipedia.org/x"), src("https://a.com"), src("https://b.com"), src("https://c.com"), src("https://d.com")]
assert verify.score(["supports"] * 5, five)["label"] == "High"
assert verify.score(["supports", "supports", "contradicts", "unrelated", "unrelated"], five)["percent"] == 71
assert verify.score(["supports", "unrelated", "unrelated", "unrelated", "unrelated"], five)["percent"] == 60
assert verify.score(["unrelated"] * 5, five)["percent"] == 0
print("All checks passed")
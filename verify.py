import json
from pathlib import Path
from subtitle import review
root=Path(__file__).parent
rows=json.loads((root/"segments.json").read_text(encoding="utf8"))["segments"]
srt=review(rows,{"0":"学习 Python"})
assert "00:00:00,000 --> 00:00:01,500\n学习 Python" in srt
assert "00:00:01,600 --> 00:00:03,010" in srt
for bad,patch in [(rows,{"999":"x"}),([rows[0],dict(rows[1],start=1)],{}),([rows[0],dict(rows[1],id=0)],{}),(rows,{"0":" "}),([dict(rows[0],end=0)],{})]:
    try:review(bad,patch)
    except ValueError:continue
    raise AssertionError("invalid input accepted")
print("PASS: corrected 2-segment SRT; 5 invalid correction/timestamp cases rejected")

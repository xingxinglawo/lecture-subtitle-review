"""Quality review of timestamped Whisper-format segment JSON, no model required."""
import json
import sys
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP


def millis(seconds):
    v=Decimal(str(seconds))
    if not v.is_finite() or v < 0:
        raise ValueError("invalid timestamp")
    return int((v*1000).quantize(Decimal("1"),rounding=ROUND_HALF_UP))


def clock(ms):
    minutes,rem=divmod(ms,60000)
    hours,minutes=divmod(minutes,60)
    return f"{hours:02}:{minutes:02}:{rem//1000:02},{rem%1000:03}"


def review(segments, corrections):
    prior_end=0
    ids=set()
    cues=[]
    for item in segments:
        key=str(item["id"])
        start,end=millis(item["start"]),millis(item["end"])
        if key in ids or start<prior_end or end<=start:
            raise ValueError(f"片段 {key} 的编号或时间轴异常")
        ids.add(key)
        text=corrections.get(key,item["text"]).strip()
        if not text:
            raise ValueError(f"片段 {key} 内容为空")
        cues.append(f"{len(cues)+1}\n{clock(start)} --> {clock(end)}\n{text}")
        prior_end=end
    if corrections.keys()-ids:
        raise ValueError("校对表包含未知片段")
    return "\n\n".join(cues)+"\n"


if __name__=="__main__":
    source,patch=map(Path,sys.argv[1:3])
    print(review(json.loads(source.read_text(encoding="utf-8"))["segments"],
                 json.loads(patch.read_text(encoding="utf-8"))),end="")

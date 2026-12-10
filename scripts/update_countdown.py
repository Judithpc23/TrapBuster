"""Rewrite the countdown line in README.md (between COUNTDOWN markers)."""
import re
from datetime import datetime, timezone
from pathlib import Path

# 16 Dec 2026, 16:00 Europe/Rome (CET, UTC+1) = 15:00 UTC
DEADLINE = datetime(2026, 12, 16, 15, 0, tzinfo=timezone.utc)

now = datetime.now(timezone.utc)
secs = int((DEADLINE - now).total_seconds())
if secs <= 0:
    text = "**Submission deadline passed** (16 Dec 2026, 16:00 Milan time)."
else:
    d, rem = divmod(secs, 86400)
    h = rem // 3600
    text = (f"**Time left until submission: {d}d {h}h** "
            f"(deadline 16 Dec 2026, 16:00 Milan time; last update {now:%Y-%m-%d %H:%M} UTC)")

readme = Path("README.md")
src = readme.read_text(encoding="utf-8")
new = re.sub(r"(<!-- COUNTDOWN:START -->).*?(<!-- COUNTDOWN:END -->)",
             lambda m: f"{m.group(1)}\n{text}\n{m.group(2)}", src, flags=re.S)
if new != src:
    readme.write_text(new, encoding="utf-8")

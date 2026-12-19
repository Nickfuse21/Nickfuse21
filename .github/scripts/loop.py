"""Human-in-the-loop game for the profile README.

A visitor opens an issue titled "loop: approve" or "loop: reject".
This script records the decision, evaluates it, advances to the next
proposal and rewrites the README block and the decision card artwork.
"""
import json
import os
import re
import sys
from datetime import datetime, timezone
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STATE = ROOT / "data" / "loop.json"
README = ROOT / "README.md"
ASSETS = ROOT / "assets"
REPO = "Nickfuse21/Nickfuse21"

SCENARIOS = [
    dict(area="Inventory", signal="SKU-114 will run out in 3 days at the current sell-through rate.",
         proposal="Reorder 400 units from Supplier B", confidence=0.86, risk="low",
         basis="forecast + reorder rules",
         approved="Order placed. Stock-out avoided; holding cost up 2.1%.",
         rejected="No order. SKU-114 sold out on day 3; 61 orders backlogged."),
    dict(area="Payments", signal="A vendor's bank details changed 40 minutes before a large invoice.",
         proposal="Hold the payment of ₹4.2 lakh for manual review", confidence=0.91, risk="low",
         basis="fraud rules + anomaly score",
         approved="Payment held. Change turned out to be a phishing attempt.",
         rejected="Payment released. Finance flagged it as fraud the next morning."),
    dict(area="Support", signal="Refund tickets for one courier jumped 3.4x this week.",
         proposal="Route new orders in Pune to the backup courier", confidence=0.72, risk="medium",
         basis="trend detection + cost model",
         approved="Rerouted. Late deliveries in Pune fell 38% within a week.",
         rejected="Kept the courier. Refunds stayed high until the courier fixed its hub."),
    dict(area="Pricing", signal="A competitor cut the price of our best seller by 12%.",
         proposal="Match the price for 72 hours only", confidence=0.64, risk="medium",
         basis="price elasticity + margin floor",
         approved="Matched. Volume held; margin dipped for three days, then recovered.",
         rejected="Held price. Lost 9% of weekly volume, kept full margin."),
    dict(area="Infrastructure", signal="API p95 latency has crept up 30% since the last deploy.",
         proposal="Roll back to the previous release", confidence=0.78, risk="low",
         basis="deploy diff + latency SLO",
         approved="Rolled back. Latency back to normal in 6 minutes.",
         rejected="Kept the release. A hotfix two hours later found an N+1 query."),
    dict(area="Hiring", signal="Three senior engineers declined offers citing slow process.",
         proposal="Cut the interview loop from 5 rounds to 3", confidence=0.58, risk="high",
         basis="funnel analytics",
         approved="Loop shortened. Offer acceptance rose from 40% to 65%.",
         rejected="Loop unchanged. Next quarter's hiring target was missed."),
    dict(area="Marketing", signal="An ad set's cost per lead doubled overnight.",
         proposal="Pause the ad set and move its budget to search", confidence=0.83, risk="low",
         basis="spend rules + conversion forecast",
         approved="Paused. Saved ₹38,000 in wasted spend this week.",
         rejected="Kept running. The platform fixed a tracking bug; costs normalised."),
    dict(area="Operations", signal="A warehouse sensor reports cold-storage temperature rising.",
         proposal="Move dairy stock to the second cold room now", confidence=0.94, risk="low",
         basis="sensor threshold + spoilage model",
         approved="Stock moved. The first unit's compressor failed an hour later.",
         rejected="No move. ₹1.1 lakh of stock spoiled overnight."),
]

APPROVE_BODY = "Just press Submit. The agent will act on your call and update the profile in about a minute."


def load():
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8"))
    return {"round": 1, "index": 0, "approved": 0, "rejected": 0, "log": []}


def wrap(text, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return lines


SERIF = "Georgia, 'Iowan Old Style', 'Noto Serif', 'Times New Roman', serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
AC = "#E5532D"
THEMES = {
    "dark": dict(fg="#E6EDF3", mu="#8B949E", ln="#30363D", sf="#161B22"),
    "light": dict(fg="#1F2328", mu="#59636E", ln="#D1D9E0", sf="#F6F8FA"),
}


def card(state, t):
    s = SCENARIOS[state["index"]]
    prop = wrap(s["proposal"], 38)
    sig = wrap(s["signal"], 80)
    y = 150
    prop_svg = "".join(
        f'<text x="40" y="{y + i * 62}" font-family="{SERIF}" font-size="52" fill="{t["fg"]}" letter-spacing="-0.5">{escape(l)}</text>'
        for i, l in enumerate(prop))
    y2 = y + len(prop) * 62 + 6
    sig_svg = "".join(
        f'<text x="40" y="{y2 + i * 34}" font-family="{SANS}" font-size="24" fill="{t["mu"]}">{escape(l)}</text>'
        for i, l in enumerate(sig))
    h = y2 + len(sig) * 34 + 90
    conf = int(s["confidence"] * 100)
    bar = int(s["confidence"] * 300)
    risk_col = {"low": t["fg"], "medium": "#D29922", "high": AC}[s["risk"]]
    my = h - 46
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{h}" viewBox="0 0 1200 {h}" role="img" aria-label="Pending decision: {escape(s['proposal'])}. {escape(s['signal'])}">
  <style>.p{{animation:p 1.6s ease-in-out infinite}}@keyframes p{{0%,100%{{opacity:1}}50%{{opacity:.2}}}}</style>
  <rect x="1" y="1" width="1198" height="{h - 2}" rx="6" fill="{t['sf']}" stroke="{t['ln']}" stroke-width="1.5"/>
  <rect x="1" y="1" width="6" height="{h - 2}" rx="3" fill="{AC}"/>
  <g font-family="{MONO}" font-size="20" letter-spacing="2" fill="{t['mu']}">
    <text x="40" y="56">ROUND {state['round']:03d} · {escape(s['area'].upper())}</text>
    <circle class="p" cx="{1160 - 330}" cy="49" r="7" fill="{AC}"/>
    <text x="1160" y="56" text-anchor="end" fill="{AC}">AWAITING YOUR SIGN-OFF</text>
  </g>
  <rect x="40" y="80" width="1120" height="1" fill="{t['ln']}"/>
  {prop_svg}
  {sig_svg}
  <g font-family="{MONO}" font-size="19" fill="{t['mu']}">
    <text x="40" y="{my}">confidence</text>
    <rect x="180" y="{my - 12}" width="300" height="8" rx="4" fill="{t['ln']}"/>
    <rect x="180" y="{my - 12}" width="{bar}" height="8" rx="4" fill="{t['fg']}"/>
    <text x="496" y="{my}" fill="{t['fg']}">{conf}%</text>
    <text x="600" y="{my}">risk <tspan fill="{risk_col}">{s['risk']}</tspan></text>
    <text x="1160" y="{my}" text-anchor="end">{escape(s['basis'])}</text>
  </g>
</svg>'''


def issue_link(action, rnd):
    from urllib.parse import quote
    return (f"https://github.com/{REPO}/issues/new?title={quote(f'loop: {action} #{rnd}')}"
            f"&body={quote(APPROVE_BODY)}")


def plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


def block(state):
    rnd = state["round"]
    total = state["approved"] + state["rejected"]
    rows = []
    for e in reversed(state["log"][-5:]):
        rows.append(f"| {e['round']:03d} | [@{e['user']}](https://github.com/{e['user']}) | "
                    f"{'Approved' if e['decision'] == 'approve' else 'Rejected'} · {e['proposal']} | {e['result']} |")
    log = ("| Round | Reviewer | Decision | What happened |\n|:--|:--|:--|:--|\n" + "\n".join(rows)) if rows else \
        "<sub>No decisions yet. Be the first reviewer.</sub>"
    return f"""<!-- LOOP:START -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/loop-dark.svg?r={rnd}" />
  <img src="./assets/loop-light.svg?r={rnd}" width="100%" alt="Pending decision for round {rnd}" />
</picture>

<p>
  <a href="{issue_link('approve', rnd)}"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/btn-approve-dark.svg" /><img src="./assets/btn-approve-light.svg" height="52" alt="Approve" /></picture></a>
  &nbsp;
  <a href="{issue_link('reject', rnd)}"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/btn-reject-dark.svg" /><img src="./assets/btn-reject-light.svg" height="52" alt="Reject" /></picture></a>
</p>

<sub>{plural(total, 'decision')} so far from {plural(len({e['user'] for e in state['log']}), 'reviewer')} · {state['approved']} approved · {state['rejected']} rejected · Each button opens a pre-filled issue; just press Submit.</sub>

<details>
<summary><b>Audit log</b></summary>
<br />

{log}

</details>
<!-- LOOP:END -->"""


def render(state):
    for name, t in THEMES.items():
        (ASSETS / f"loop-{name}.svg").write_text(card(state, t), encoding="utf-8")
    text = README.read_text(encoding="utf-8")
    new = re.sub(r"<!-- LOOP:START -->.*?<!-- LOOP:END -->", lambda _: block(state), text, flags=re.S)
    README.write_text(new, encoding="utf-8")


def decide(state, title, user):
    m = re.match(r"^\s*loop:\s*(approve|reject)\b", title, re.I)
    if not m:
        return None
    decision = m.group(1).lower()
    s = SCENARIOS[state["index"]]
    result = s["approved"] if decision == "approve" else s["rejected"]
    state["log"].append(dict(round=state["round"], user=user, decision=decision,
                             proposal=s["proposal"], result=result,
                             at=datetime.now(timezone.utc).isoformat(timespec="seconds")))
    state["log"] = state["log"][-50:]
    state["approved" if decision == "approve" else "rejected"] += 1
    done_round = state["round"]
    state["round"] += 1
    state["index"] = (state["index"] + 1) % len(SCENARIOS)
    nxt = SCENARIOS[state["index"]]
    verb = "approved" if decision == "approve" else "rejected"
    return (f"Thanks @{user}, you {verb} round {done_round}: **{s['proposal']}**.\n\n"
            f"**What happened:** {result}\n\n"
            f"Your call is in the [audit log](https://github.com/{REPO}#human-in-the-loop). "
            f"The agent has already moved on to round {state['round']}: _{nxt['proposal']}_. "
            f"Come back and review it any time.")


def main():
    state = load()
    title = os.environ.get("ISSUE_TITLE", "")
    user = re.sub(r"[^A-Za-z0-9-]", "", os.environ.get("ISSUE_USER", ""))[:39] or "someone"
    if "--render" in sys.argv:
        render(state)
    else:
        msg = decide(state, title, user)
        if msg is None:
            msg = "This doesn't look like a decision. Use the Approve or Reject buttons on the profile."
        else:
            render(state)
        Path(os.environ.get("COMMENT_FILE", "/tmp/comment.md")).write_text(msg, encoding="utf-8")
    STATE.parent.mkdir(exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

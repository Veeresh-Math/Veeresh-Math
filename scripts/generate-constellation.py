#!/usr/bin/env python3
"""Generate Veeresh Math's signature contribution galaxy SVG.

Fetches the last year of public contributions via the GitHub GraphQL API
and plots one star per day on a rotating golden-angle spiral galaxy.
Brightness = contribution count. No external assets; pure SVG + SMIL/CSS.
"""
import argparse, json, math, os, subprocess, sys, urllib.request
from pathlib import Path

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}"""

def fetch_days(user):
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        r = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True)
        token = r.stdout.strip() if r.returncode == 0 else ""
    payload = json.dumps({"query": QUERY, "variables": {"login": user}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=payload,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "constellation-generator"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.load(resp)
    days = []
    for w in data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]:
        days.extend(w["contributionDays"])
    days.sort(key=lambda d: d["date"])
    return days[-365:]

def color(count, theme):
    if count == 0: return ("#41546e" if theme == "dark" else "#b3c0d4", 1.6, .5)
    if count <= 2: return ("#2f7df6", 3.2, .95)
    if count <= 5: return ("#38bdf8", 4.0, 1.0)
    return ("#34d399", 5.0, 1.0)

def build(days, theme):
    cx, cy = 600, 338
    total = sum(d["contributionCount"] for d in days)
    active = sum(1 for d in days if d["contributionCount"] > 0)
    best = max(days, key=lambda d: d["contributionCount"]) if days else {"date": "-", "contributionCount": 0}
    pts, path = [], []
    for i, d in enumerate(days):
        ang = i * 2.399963229728653
        r = 15.5 * math.sqrt(i + 1)
        x = cx + r * 1.5 * math.cos(ang); y = cy + r * 0.60 * math.sin(ang)
        c, rad, op = color(d["contributionCount"], theme)
        path.append(f"{x:.1f},{y:.1f}")
        cls = ' class="tw"' if d["contributionCount"] >= 3 or i % 23 == 0 else ""
        delay = f' style="animation-delay:{(i * 37 % 10) / 10 * 3:.1f}s"' if cls else ""
        pts.append(f'<circle{cls} cx="{x:.1f}" cy="{y:.1f}" r="{rad}" fill="{c}" opacity="{op}"{delay}/>')
    ink = "#f5f7ff" if theme == "dark" else "#141a24"
    sub = "#8b98ad" if theme == "dark" else "#5b6a80"
    bg = "#070b14" if theme == "dark" else "#f8fbff"
    stroke = "#ffffff" if theme == "dark" else "#1d2735"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 640" width="1200" height="640" role="img" aria-label="Contribution galaxy: {total} contributions across {active} active days in the last year">
<style>
.sans{{font-family:Inter,'SF Pro Display','Segoe UI',system-ui,sans-serif}}
.mono{{font-family:'JetBrains Mono',Consolas,monospace}}
@keyframes tw{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}
@keyframes dashmove{{to{{stroke-dashoffset:-240}}}}
.tw{{animation:tw 3s ease-in-out infinite}}
.orbit{{stroke-dasharray:240;animation:dashmove 26s linear infinite}}
@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}
</style>
<defs>
<linearGradient id="arm" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#2f7df6"/><stop offset=".55" stop-color="#38bdf8"/><stop offset="1" stop-color="#34d399"/></linearGradient>
<radialGradient id="core"><stop offset="0" stop-color="#2f7df6" stop-opacity=".38"/><stop offset="1" stop-color="#2f7df6" stop-opacity="0"/></radialGradient>
<clipPath id="frame"><rect width="1200" height="640" rx="24"/></clipPath>
</defs>
<rect width="1200" height="640" rx="24" fill="{bg}" stroke="{stroke}" stroke-opacity=".14"/>
<ellipse cx="600" cy="338" rx="380" ry="230" fill="url(#core)"/>
<text x="600" y="64" text-anchor="middle" class="mono" font-size="11" font-weight="700" letter-spacing="5" fill="{sub}">YOUR LAST 365 DAYS</text>
<text x="600" y="108" text-anchor="middle" class="sans" font-size="38" font-weight="800" fill="{ink}">The Contribution Galaxy</text>
<text x="600" y="136" text-anchor="middle" class="sans" font-size="13" fill="{sub}">one star per day · brightness = how hard you shipped</text>
<g clip-path="url(#frame)">
<g>
<animateTransform attributeName="transform" type="rotate" values="-7 600 338;7 600 338;-7 600 338" dur="70s" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1" repeatCount="indefinite"/>

{''.join(chr(10).join(pts))}
</g>
<circle cx="600" cy="338" r="5" fill="#34d399"><animate attributeName="r" values="4;6;4" dur="2.6s" repeatCount="indefinite"/></circle>
</g>
<g class="mono" font-size="12">
<text x="600" y="592" text-anchor="middle"><tspan fill="{ink}" font-weight="800" font-size="17">{total}</tspan><tspan fill="{sub}"> contributions</tspan><tspan fill="{sub}">   ·   </tspan><tspan fill="{ink}" font-weight="800" font-size="17">{active}</tspan><tspan fill="{sub}"> active days</tspan><tspan fill="{sub}">   ·   </tspan><tspan fill="{sub}">best day</tspan><tspan fill="#34d399" font-weight="700"> {best['contributionCount']} · {best['date']}</tspan></text>
</g>
</svg>'''

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default="Veeresh-Math")
    ap.add_argument("--output-dir", default="dist")
    a = ap.parse_args()
    days = fetch_days(a.user)
    if not days:
        sys.exit("No contribution data returned")
    out = Path(a.output_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "constellation.svg").write_text(build(days, "dark"), encoding="utf-8")
    (out / "constellation-light.svg").write_text(build(days, "light"), encoding="utf-8")
    total = sum(d["contributionCount"] for d in days)
    print(f"Wrote constellation SVGs ({len(days)} days, {total} contributions) to {out}")

if __name__ == "__main__":
    main()

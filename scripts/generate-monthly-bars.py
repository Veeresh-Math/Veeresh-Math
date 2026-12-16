#!/usr/bin/env python3
"""Generate Veeresh Math's monthly contribution bars SVG (dark/light).

Aggregates the last 365 days of contributions by month, highlights the
best month, and animates bars growing from the baseline. Pure SVG.
"""
import argparse, importlib.util, sys
from collections import OrderedDict
from datetime import datetime
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "constellation", Path(__file__).with_name("generate-constellation.py"))
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

def build(days, theme):
    monthly = OrderedDict()
    for d in days:
        monthly[d["date"][:7]] = monthly.get(d["date"][:7], 0) + d["contributionCount"]
    items = list(monthly.items())[-12:]
    mx = max((v for _, v in items), default=1) or 1
    ink = "#f5f7ff" if theme == "dark" else "#141a24"
    sub = "#8b98ad" if theme == "dark" else "#5b6a80"
    bg = "#0b1220" if theme == "dark" else "#ffffff"
    stroke = "#ffffff" if theme == "dark" else "#1d2735"
    base_y, max_h, slot_w, bar_w = 330, 200, 92, 56
    bars = []
    for i, (ym, v) in enumerate(items):
        h = max(6, round(max_h * v / mx))
        x = 48 + i * slot_w + (slot_w - bar_w) // 2
        best = v == mx and v > 0
        fill = "#30d158" if best else ("#0a84ff" if theme == "dark" else "#0066cc")
        label = datetime.strptime(ym, "%Y-%m").strftime("%b")
        pop_delay = 0.9 + i * 0.07
        bars.append(
            f'<rect x="{x}" y="{base_y - h}" width="{bar_w}" height="{h}" rx="8" fill="{fill}" opacity="{"1" if best else ".82"}" '
            f'style="transform-box:fill-box;transform-origin:bottom;animation:grow .7s {i * 0.08:.2f}s cubic-bezier(.22,1,.36,1) both"/>'
            f'<text x="{x + bar_w // 2}" y="{base_y - h - 12}" text-anchor="middle" class="mono" font-size="13" font-weight="800" fill="{fill}">{v}'
            f'<animate attributeName="opacity" calcMode="discrete" values="0;1" keyTimes="0;1" dur="{pop_delay + 0.01:.2f}s" fill="freeze"/></text>'
            f'<text x="{x + bar_w // 2}" y="{base_y + 26}" text-anchor="middle" class="sans" font-size="12" fill="{sub}">{label}</text>')
    total = sum(v for _, v in items)
    best_ym = max(items, key=lambda kv: kv[1])[0] if items else "-"
    best_label = datetime.strptime(best_ym, "%Y-%m").strftime("%B %Y") if items else "-"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 430" width="1200" height="430" role="img" aria-label="Monthly contributions for the last 12 months, best month {best_label}">
<style>
.sans{{font-family:Inter,'SF Pro Display','Segoe UI',system-ui,sans-serif}}
.mono{{font-family:'JetBrains Mono',Consolas,monospace}}
@keyframes grow{{from{{transform:scaleY(0)}}to{{transform:scaleY(1)}}}}
@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}
</style>
<defs><linearGradient id="best" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#34d399"/><stop offset="1" stop-color="#248a3d"/></linearGradient></defs>
<rect width="1200" height="430" rx="24" fill="{bg}" stroke="{stroke}" stroke-opacity=".14"/>
<text x="48" y="58" class="mono" font-size="11" font-weight="700" letter-spacing="3" fill="{sub}">LAST 12 MONTHS</text>
<text x="48" y="92" class="sans" font-size="24" font-weight="800" fill="{ink}">Monthly rhythm</text>
<text x="1152" y="92" text-anchor="end" class="mono" font-size="12" fill="{sub}">{total} contributions · best: <tspan fill="#30d158" font-weight="800">{best_label}</tspan></text>
<line x1="48" y1="{base_y}" x2="1152" y2="{base_y}" stroke="{stroke}" stroke-opacity=".18"/>
{''.join(bars)}
</svg>'''

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default="Veeresh-Math")
    ap.add_argument("--output-dir", default="dist")
    a = ap.parse_args()
    days = mod.fetch_days(a.user)
    if not days:
        sys.exit("No contribution data returned")
    out = Path(a.output_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "monthly-bars.svg").write_text(build(days, "dark"), encoding="utf-8")
    (out / "monthly-bars-light.svg").write_text(build(days, "light"), encoding="utf-8")
    print(f"Wrote monthly bars for {a.user} to {out}")

if __name__ == "__main__":
    main()

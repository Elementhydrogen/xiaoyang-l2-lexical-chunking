"""Build the daily crossover plot with only the standard library."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def svg(report):
    data = report["summary"]["base_1/base_1"]
    gap = data["short"]["daily"]
    day = data["short"]["first_switch"]
    if len(gap) != 61 or not day:
        raise ValueError("Revisit chart annotations for this comparison")
    def x(d):
        return 86+13*(d-30)

    def y(value):
        return 193-175*value

    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 460" role="img">',
             '<title>全表限时产出差，长期收益选词减短期收益选词</title>',
             '<rect width="920" height="460" rx="12" fill="#f8fafc"/>',
             '<g font-family="sans-serif" fill="#183047" font-size="16">',
             '<text x="38" y="43" font-size="23" font-weight="bold">同一个练习名额，哪种选择更划算？</text>',
             f'<text x="38" y="74">长期减短期的全表产出差（百分点） · 默认模型 · {len(report["seeds"])} 组追加模拟的均值</text>']
    for level in (.4, .2, 0, -.2, -.4, -.6, -.8, -1):
        color = "#64748b" if not level else "#dce4ec"
        parts.append(f'<path d="M86 {y(level)} H866" stroke="{color}"/>')
        parts.append(f'<text x="70" y="{y(level)+5}" text-anchor="end">{level:g}</text>')
    for d in range(30, 91, 10):
        parts.append(f'<text x="{x(d)}" y="397" text-anchor="middle">D{d}</text>')
    points = " ".join(f"{x(i+30)},{y(v):.3f}" for i, v in enumerate(gap))
    parts.append(f'<polyline fill="none" stroke="#036b73" stroke-width="4" points="{points}"/>')
    for d in (30, day, 60, 90):
        parts.append(f'<circle r="5" cx="{x(d)}" cy="{y(gap[d-30])}" fill="#036b73"/>')
    parts += [f'<text x="{x(day)-7}" y="158" text-anchor="end">D{day} 首次领先</text>',
              f'<text x="476" y="131" text-anchor="middle">D60 {gap[30]:+.3f}</text>',
              f'<text x="859" y="226" text-anchor="end">D90 {gap[-1]:+.3f}</text>',
              f'<text x="96" y="282">D30 {gap[0]:+.3f}</text>',
              '<text x="38" y="437" fill="#475569">D30 结课，之后不再练习。零线以上为长期选词领先。仅对比两种分组选词规则。</text>',
              '</g></svg>']
    return "\n".join(parts)+"\n"


if __name__ == "__main__":
    data = json.loads((ROOT/"data/l2_net_crossover.json").read_text())
    (ROOT/"docs/net_return.svg").write_text(svg(data))

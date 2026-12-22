"""Draw the two opportunity-cost comparisons from the archived estimates."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def svg(report):
    if report["metrics"][:2] != ["D30", "D60"]:
        raise ValueError("Unexpected outcome order")
    rows = report["models"]["B"]["cells"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="600" role="img" viewBox="0 0 960 600">',
             '<title>默认模型中，练目标词相对改练另一个词的两词总增益差</title>',
             '<rect width="960" height="600" fill="#f8fafc"/>',
             '<g font-family="Noto Sans CJK SC, sans-serif" fill="#142c42">']

    def label(x, y, value, size=17, color="#142c42", start=False, bold=False):
        align = "start" if start else "middle"
        weight = 700 if bold else 400
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{align}" '
                     f'font-weight="{weight}" fill="{color}">{value}</text>')

    label(38, 46, "只剩一次练习机会，选哪个词？", 27, start=True, bold=True)
    label(38, 80, "练目标词减去改练另一个词  ·  两词产出概率之和的差值（百分点）", 18, start=True)
    label(97, 154, "错后连对")
    label(223, 154, "目标词间隔")
    for c, title in enumerate(("另一个词固定隔 3 天", "另一个词与目标词间隔相同")):
        label(440+326*c, 121, title, 19, bold=True)
        for j, title in enumerate(("结课时", "停练 30 天")):
            label(365+326*c+150*j, 154, title)
    for block, run in enumerate(("k1", "k3")):
        top = 171+188*block
        label(97, top+91, run[1]+" 次", 22, bold=True)
        for i, gap in enumerate((1, 3, 7, 10)):
            y = top+43*i
            label(223, y+26, f"{gap} 天")
            for c, key in enumerate(("fixed", "same")):
                for j, value in enumerate(rows[f"{key}_{gap}"][run]["net"]["mean"][:2]):
                    x = 365+326*c+150*j
                    bg, fg = ("#d2f2e9", "#065848") if value > 0 else ("#fde4d3", "#943709")
                    parts.append(f'<rect x="{x-72}" y="{y}" width="144" height="39" rx="5" fill="{bg}"/>')
                    label(x, y+27, f"{value:+.2f}", 20, fg, bold=True)
    label(38, 570, "＋ 目标词更划算", 17, "#065848", True, True)
    label(238, 570, "− 另一个词更划算", 17, "#943709", True, True)
    label(790, 570, "默认模型  ·  24 张模拟词表", 16, "#526477", False)
    parts.append('</g></svg>')
    return "\n".join(parts)+"\n"


if __name__ == "__main__":
    source = ROOT/"data/l2_retry_summary.json"
    (ROOT/"docs/retry_slot.svg").write_text(svg(json.loads(source.read_text())))

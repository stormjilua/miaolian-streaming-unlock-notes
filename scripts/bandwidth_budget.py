#!/usr/bin/env python3
"""秒连云流媒体场景月均预算与流量档位折算小工具。

输入每日追剧/刷片时长或直接指定月耗流量，即可按 1080p / 4K 常见码率
估算每月所需配额，并输出秒连云全部 9 档（周期付 / 年付活动 / 不限时）的
月均支出与单位流量成本对比。纯 Python 3 标准库，无外部依赖。
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from typing import Dict, List, Optional


# 流媒体单小时估算流量（GB/小时）
BITRATE_GB_PER_HOUR: Dict[str, float] = {
    "720p": 1.2,
    "1080p": 2.8,
    "4k": 7.0,
}


@dataclass(frozen=True)
class PlanSpec:
    code: str
    title: str
    kind: str  # periodic | annual_promo | onetime
    quota_gb: int
    speed_limit_mbps: int
    monthly_cny: Optional[float] = None
    quarterly_cny: Optional[float] = None
    semiannual_cny: Optional[float] = None
    annual_cny: Optional[float] = None
    onetime_cny: Optional[float] = None


PLANS: List[PlanSpec] = [
    PlanSpec("air-120", "Air 120G", "periodic", 120, 160, monthly_cny=8.0, quarterly_cny=24.0, semiannual_cny=48.0, annual_cny=96.0),
    PlanSpec("base-220", "Base 220G", "periodic", 220, 160, monthly_cny=15.0, quarterly_cny=45.0, semiannual_cny=90.0, annual_cny=180.0),
    PlanSpec("pro-320", "Pro 320G", "periodic", 320, 160, monthly_cny=22.0, quarterly_cny=66.0, semiannual_cny=132.0, annual_cny=262.0),
    PlanSpec("max-520", "Max 520G", "periodic", 520, 160, monthly_cny=28.0, quarterly_cny=82.0, semiannual_cny=162.0, annual_cny=320.0),
    PlanSpec("promo-150y", "150G/月 年付活动", "annual_promo", 150, 160, annual_cny=118.0),
    PlanSpec("promo-220y", "220G/月 年付活动", "annual_promo", 220, 160, annual_cny=168.0),
    PlanSpec("pack-120", "120G不限时", "onetime", 120, 160, onetime_cny=38.0),
    PlanSpec("pack-320", "320G不限时", "onetime", 320, 160, onetime_cny=78.0),
    PlanSpec("pack-980", "980G不限时", "onetime", 980, 160, onetime_cny=198.0),
]


def estimate_monthly_gb(hours_per_day: float, quality: str, days: int = 30) -> float:
    rate = BITRATE_GB_PER_HOUR[quality]
    return round(hours_per_day * rate * days, 1)


def evaluate_plans(need_gb: float) -> List[Dict[str, object]]:
    rows: List[Dict[str, object]] = []
    for p in PLANS:
        if p.kind == "periodic":
            eff_monthly = round((p.annual_cny or 0.0) / 12.0, 2)
            unit_cny_per_gb = round(eff_monthly / p.quota_gb, 4)
            covers = p.quota_gb >= need_gb
            note = f"月付 ¥{p.monthly_cny:.0f} / 年折 ¥{eff_monthly:.2f}/月"
        elif p.kind == "annual_promo":
            eff_monthly = round((p.annual_cny or 0.0) / 12.0, 2)
            unit_cny_per_gb = round(eff_monthly / p.quota_gb, 4)
            covers = p.quota_gb >= need_gb
            note = f"年付 ¥{p.annual_cny:.0f}（折 ¥{eff_monthly:.2f}/月）"
        else:
            months_last = round(p.quota_gb / need_gb, 2) if need_gb > 0 else 0.0
            eff_monthly = round((p.onetime_cny or 0.0) / months_last, 2) if months_last > 0 else 0.0
            unit_cny_per_gb = round((p.onetime_cny or 0.0) / p.quota_gb, 4)
            covers = True
            note = f"一次付 ¥{p.onetime_cny:.0f}，按当前月耗可用约 {months_last:.1f} 个月"

        rows.append({
            "code": p.code,
            "title": p.title,
            "kind": p.kind,
            "quota_gb": p.quota_gb,
            "speed_limit_mbps": p.speed_limit_mbps,
            "effective_monthly_cny": eff_monthly,
            "cny_per_gb": unit_cny_per_gb,
            "covers_monthly_need": covers,
            "note": note,
        })
    return rows


def render_report(need_gb: float, quality: str, hours: float, rows: List[Dict[str, object]]) -> str:
    lines: List[str] = []
    lines.append(f"=== 秒连云流媒体月均流量折算（参考画质 {quality} · 日均 {hours:.1f}h · 预估 {need_gb:.1f} GB/月）===")
    lines.append("注：全部档位标称限速均为 160 Mbps。")
    lines.append("")
    for r in rows:
        flag = "达标" if r["covers_monthly_need"] else "偏紧"
        title = str(r["title"])
        quota = int(r["quota_gb"])
        eff = float(r["effective_monthly_cny"])
        unit = float(r["cny_per_gb"])
        note = str(r["note"])
        lines.append(
            f"[{flag}] {title:<16} | 配额 {quota:>4}GB | "
            f"月均折算 ¥{eff:>6.2f} | 单价 ¥{unit:.4f}/GB | {note}"
        )
    covered_periodic = [r for r in rows if r["kind"] != "onetime" and r["covers_monthly_need"]]
    if covered_periodic:
        best = min(covered_periodic, key=lambda x: float(x["effective_monthly_cny"]))
        best_title = str(best["title"])
        best_eff = float(best["effective_monthly_cny"])
        lines.append("")
        lines.append(f"按月连续观影最低月均成本档：{best_title}（折合 ¥{best_eff:.2f}/月）。")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="按观影画质与日均时长折算秒连云各档位月均预算与单 GB 成本。"
    )
    parser.add_argument("--hours", type=float, default=1.5, help="日均流媒体观看小时数（默认 1.5）")
    parser.add_argument("--quality", choices=list(BITRATE_GB_PER_HOUR.keys()), default="1080p", help="主要画质（默认 1080p）")
    parser.add_argument("--monthly-gb", type=float, default=None, help="直接指定每月所需 GB（覆盖 --hours 与 --quality）")
    parser.add_argument("--json", action="store_true", help="输出结构化 JSON")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    need_gb = args.monthly_gb if args.monthly_gb is not None else estimate_monthly_gb(args.hours, args.quality)
    if need_gb <= 0:
        print("月需流量必须大于 0。", file=sys.stderr)
        return 2
    rows = evaluate_plans(need_gb)
    if args.json:
        payload = {
            "need_gb": need_gb,
            "quality": args.quality,
            "hours_per_day": args.hours,
            "plans": rows,
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(render_report(need_gb, args.quality, args.hours, rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())

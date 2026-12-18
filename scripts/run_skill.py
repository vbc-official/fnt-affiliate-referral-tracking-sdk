#!/usr/bin/env python3
"""Python runner and input validator for fnt-affiliate-referral-tracking-sdk."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "418",
  "slug": "fnt-affiliate-referral-tracking-sdk",
  "title": "Thiết kế hệ thống ghi nhận hoa hồng Tiếp thị liên kết và chống gian lận",
  "description": "Thiết kế kiến trúc hệ thống Affiliate / Referral Tracking từ lúc người dùng bấm link giới thiệu (First-Party Cookie, Attribution Window), ghi nhận đơn hàng, chờ hết thời gian hoàn trả đến giải ngân hoa hồng và chống tự mua (self-referral).",
  "category": "Tích hợp Web/App & Fintech Việt Nam",
  "language": "vi",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Mô hình ghi nhận (Attribution Model)",
      "detail": "Last-Click (ưu tiên link bấm cuối cùng) hoặc First-Click, kèm thời hạn hiệu lực (Attribution Window, ví dụ 30 ngày)."
    },
    {
      "field": "Cơ chế tính hoa hồng",
      "detail": "Tỷ lệ % theo danh mục sản phẩm hoặc số tiền cố định trên đơn đầu tiên / trọn đời (Lifetime)."
    },
    {
      "field": "Thời gian giữ chờ đối soát (Holding Period)",
      "detail": "Số ngày sau khi đơn giao thành công (ví dụ 7-14 ngày) mới chuyển hoa hồng sang khả dụng để rút."
    },
    {
      "field": "Quy tắc chống gian lận (Anti-Fraud Rules)",
      "detail": "Chặn tự giới thiệu (self-referral), trùng SĐT/IP/thiết bị, hoặc tỷ lệ hủy đơn bất thường."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Xây dựng cơ chế Tracking First-Party bền vững",
      "actions": [
        "Khi người dùng truy cập URL có `?ref=AFF_CODE` (hoặc `/r/AFF_CODE`), ghi nhận click vào bảng `affiliate_clicks` (ẩn danh hóa IP) và lưu mã vào First-Party Cookie (HttpOnly/SameSite=Lax) + localStorage kèm timestamp.",
        "Khi người dùng đăng nhập hoặc đặt hàng, đính kèm mã giới thiệu còn trong Attribution Window vào phiên làm việc và lưu cứng `affiliate_id` vào bản ghi đơn hàng."
      ]
    },
    {
      "stepTitle": "Tính toán và ghi nhận Hoa hồng tạm tính (PENDING)",
      "actions": [
        "Tính hoa hồng trên doanh thu thuần thực thu (Net Revenue = Giá bán - Giảm giá/Voucher - Phí ship - VAT nếu có quy định).",
        "Ngay khi đơn hàng thanh toán thành công (hoặc giao thành công), tạo bản ghi `affiliate_commissions` ở trạng thái PENDING và gán `eligible_at = delivered_at + holding_days`."
      ]
    },
    {
      "stepTitle": "Triển khai bộ lọc chống gian lận (Fraud Detection)",
      "actions": [
        "Chặn ngay từ đầu nếu `buyer_id === affiliate_user_id` hoặc `buyer_phone === affiliate_phone` hoặc trùng thông tin ngân hàng nhận tiền.",
        "Gắn cờ cảnh báo (FLAGGED) để duyệt tay nếu phát hiện nhiều tài khoản mới cùng đặt đơn từ một dải IP/Device Fingerprint trong thời gian ngắn."
      ]
    },
    {
      "stepTitle": "Chuyển đổi trạng thái Hoa hồng sang Khả dụng (Double-Entry Ledger)",
      "actions": [
        "Chạy job hàng ngày quét các hoa hồng PENDING đã qua `eligible_at` mà đơn hàng không có khiếu nại/hoàn trả, chuyển trạng thái sang APPROVED.",
        "Ghi bút toán sổ cái kép (chuyển tiền từ tài khoản SYSTEM_AFFILIATE_BUDGET sang ví khả dụng của CTV)."
      ]
    },
    {
      "stepTitle": "Xử lý yêu cầu rút tiền và khấu trừ thuế TNCN",
      "actions": [
        "Khi CTV tạo lệnh rút tiền đạt ngưỡng tối thiểu, kiểm tra số dư khả dụng và tạo yêu cầu chi trả (Payout Request).",
        "Tự động tính khấu trừ 10% thuế TNCN nếu khoản chi trả cho cá nhân >= 2.000.000 VND/lần và lưu thông tin MST/CCCD để cuối năm cấp chứng từ khấu trừ thuế."
      ]
    }
  ],
  "rules": [
    "Doanh thu tính hoa hồng = `order.subtotal - order.discount_amount` (không tính trên phí vận chuyển).",
    "Khấu trừ thuế TNCN tại nguồn cho cá nhân không ký HĐLĐ: nếu `payout_amount >= 2000000` VND thì `tax_withheld = Math.round(payout_amount * 0.10)`, `net_payout = payout_amount - tax_withheld`.",
    "Đơn hàng bị hoàn trả/hủy trong thời gian Holding Period phải chuyển ngay hoa hồng tương ứng sang REJECTED."
  ],
  "pitfalls": [
    "Cộng tiền hoa hồng vào ví cho phép rút ngay lúc khách vừa đặt đơn (chưa giao, chưa hết hạn đổi trả) dẫn đến CTV tự đặt đơn ảo, rút tiền rồi bom hàng.",
    "Tính hoa hồng trên tổng giá trị đơn bao gồm cả phí ship và VAT làm âm biên lợi nhuận.",
    "Quên quy định khấu trừ 10% thuế TNCN cho khoản chi trả >= 2 triệu VND dẫn đến rủi ro bị truy thu và phạt thuế khi quyết toán."
  ],
  "checklist": [
    "SDK/Script Frontend bắt `?ref=` lưu First-Party Cookie + localStorage theo Attribution Window.",
    "Bảng `affiliate_clicks`, `affiliate_commissions` và `payout_requests` gắn với sổ cái ví.",
    "Bộ rule kiểm tra Self-Referral và đơn hàng bất thường.",
    "Logic tự động tính khấu trừ 10% thuế TNCN khi chi trả >= 2.000.000 VND."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())

import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}

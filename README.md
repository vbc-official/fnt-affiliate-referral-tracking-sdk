# Thiết kế hệ thống ghi nhận hoa hồng Tiếp thị liên kết và chống gian lận

> **Nhóm chuyên môn:** Tích hợp Web/App & Fintech Việt Nam | **Kho độc lập:** `vbc-official/fnt-affiliate-referral-tracking-sdk` | **Giấy phép:** MIT

Thiết kế kiến trúc hệ thống Affiliate / Referral Tracking từ lúc người dùng bấm link giới thiệu (First-Party Cookie, Attribution Window), ghi nhận đơn hàng, chờ hết thời gian hoàn trả đến giải ngân hoa hồng và chống tự mua (self-referral).

---

## 1. Chức năng cốt lõi của Skill

Skill này giúp AI Agent và người dùng thực hiện trọn vẹn nghiệp vụ **Thiết kế hệ thống ghi nhận hoa hồng Tiếp thị liên kết và chống gian lận** theo quy trình chuẩn hóa:
1. **Kiểm tra & thu thập đủ đầu vào bắt buộc:** Tự động rà soát 4 trường dữ liệu đầu vào trước khi xử lý.
2. **Thực thi theo quy trình 5 bước chuẩn:** Dẫn dắt từng bước từ phân tích điều kiện, áp dụng căn cứ pháp lý đến hoàn thiện hồ sơ/kết quả đầu ra.
3. **Kiểm soát rủi ro & nghiệm thu:** Áp dụng các quy tắc kiểm soát bắt buộc, cảnh báo lỗi thường gặp và xuất checklist nghiệm thu 4 điểm.

## 2. Khi nào kích hoạt & Câu lệnh gọi mẫu

- Xây dựng chương trình Cộng tác viên (CTV), KOC/KOL hoặc 'Giới thiệu bạn bè nhận hoa hồng' cho sàn TMĐT, SaaS hoặc ứng dụng tài chính.
- Cần xử lý chính xác mô hình ghi nhận (Last-Click vs First-Click), thời hạn cookie (Attribution Window 7-30 ngày) và mất dấu trên trình duyệt chặn cookie bên thứ ba.
- Cần cơ chế duyệt hoa hồng theo chu kỳ đối soát (tránh trả hoa hồng cho đơn bị bom hàng/hoàn trả) và phát hiện gian lận.

**Ví dụ câu lệnh gọi AI Agent (Prompt mẫu):**
- *"Áp dụng skill `fnt-affiliate-referral-tracking-sdk` để thực hiện: Thiết kế hệ thống ghi nhận hoa hồng Tiếp thị liên kết và chống gian lận."*
- *"Kiểm tra dữ liệu đầu vào và lập checklist nghiệm thu cho nghiệp vụ Thiết kế hệ thống ghi nhận hoa hồng Tiếp thị liên kết và chống gian lận."*
- *"Hướng dẫn chi tiết từng bước và cảnh báo lỗi thường gặp khi làm Thiết kế hệ thống ghi nhận hoa hồng Tiếp thị liên kết và chống gian lận."*

## 3. Căn cứ pháp lý & Chuẩn nghiệp vụ

- Nguyên tắc First-Party Tracking: sử dụng query parameter (`?ref=CODE`) lưu vào First-Party Cookie / LocalStorage và gửi kèm lên Backend khi đăng ký/đặt hàng.
- Nghĩa vụ khấu trừ thuế TNCN tại nguồn 10% đối với thu nhập hoa hồng của cá nhân cư trú từ 2.000.000 VND/lần trở lên (theo Thông tư 111/2013/TT-BTC).
- Mô hình trạng thái hoa hồng 2 bước: PENDING (chờ qua thời gian đổi trả) -> APPROVED (đã duyệt vào ví) hoặc REJECTED (đơn hủy/gian lận).

## 4. Dữ liệu đầu vào cần chuẩn bị

| Trường dữ liệu | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Mô hình ghi nhận (Attribution Model)** | Last-Click (ưu tiên link bấm cuối cùng) hoặc First-Click, kèm thời hạn hiệu lực (Attribution Window, ví dụ 30 ngày). |
| **Cơ chế tính hoa hồng** | Tỷ lệ % theo danh mục sản phẩm hoặc số tiền cố định trên đơn đầu tiên / trọn đời (Lifetime). |
| **Thời gian giữ chờ đối soát (Holding Period)** | Số ngày sau khi đơn giao thành công (ví dụ 7-14 ngày) mới chuyển hoa hồng sang khả dụng để rút. |
| **Quy tắc chống gian lận (Anti-Fraud Rules)** | Chặn tự giới thiệu (self-referral), trùng SĐT/IP/thiết bị, hoặc tỷ lệ hủy đơn bất thường. |

**Mẫu JSON đầu vào (`input.json`):**
```json
{
  "Mô hình ghi nhận (Attribution Model)": "<Last-Click (ưu tiên link bấm cuối cùng) hoặc Fir>",
  "Cơ chế tính hoa hồng": "<Tỷ lệ % theo danh mục sản phẩm hoặc số tiền cố đ>",
  "Thời gian giữ chờ đối soát (Holding Period)": "<Số ngày sau khi đơn giao thành công (ví dụ 7-14 >",
  "Quy tắc chống gian lận (Anti-Fraud Rules)": "<Chặn tự giới thiệu (self-referral), trùng SĐT/IP>"
}
```

## 5. Quy trình thực hiện chi tiết từng bước

### Bước 1: Xây dựng cơ chế Tracking First-Party bền vững
  - Khi người dùng truy cập URL có `?ref=AFF_CODE` (hoặc `/r/AFF_CODE`), ghi nhận click vào bảng `affiliate_clicks` (ẩn danh hóa IP) và lưu mã vào First-Party Cookie (HttpOnly/SameSite=Lax) + localStorage kèm timestamp.
  - Khi người dùng đăng nhập hoặc đặt hàng, đính kèm mã giới thiệu còn trong Attribution Window vào phiên làm việc và lưu cứng `affiliate_id` vào bản ghi đơn hàng.

### Bước 2: Tính toán và ghi nhận Hoa hồng tạm tính (PENDING)
  - Tính hoa hồng trên doanh thu thuần thực thu (Net Revenue = Giá bán - Giảm giá/Voucher - Phí ship - VAT nếu có quy định).
  - Ngay khi đơn hàng thanh toán thành công (hoặc giao thành công), tạo bản ghi `affiliate_commissions` ở trạng thái PENDING và gán `eligible_at = delivered_at + holding_days`.

### Bước 3: Triển khai bộ lọc chống gian lận (Fraud Detection)
  - Chặn ngay từ đầu nếu `buyer_id === affiliate_user_id` hoặc `buyer_phone === affiliate_phone` hoặc trùng thông tin ngân hàng nhận tiền.
  - Gắn cờ cảnh báo (FLAGGED) để duyệt tay nếu phát hiện nhiều tài khoản mới cùng đặt đơn từ một dải IP/Device Fingerprint trong thời gian ngắn.

### Bước 4: Chuyển đổi trạng thái Hoa hồng sang Khả dụng (Double-Entry Ledger)
  - Chạy job hàng ngày quét các hoa hồng PENDING đã qua `eligible_at` mà đơn hàng không có khiếu nại/hoàn trả, chuyển trạng thái sang APPROVED.
  - Ghi bút toán sổ cái kép (chuyển tiền từ tài khoản SYSTEM_AFFILIATE_BUDGET sang ví khả dụng của CTV).

### Bước 5: Xử lý yêu cầu rút tiền và khấu trừ thuế TNCN
  - Khi CTV tạo lệnh rút tiền đạt ngưỡng tối thiểu, kiểm tra số dư khả dụng và tạo yêu cầu chi trả (Payout Request).
  - Tự động tính khấu trừ 10% thuế TNCN nếu khoản chi trả cho cá nhân >= 2.000.000 VND/lần và lưu thông tin MST/CCCD để cuối năm cấp chứng từ khấu trừ thuế.

## 6. Công thức, Định mức & Quy tắc kiểm soát

- Doanh thu tính hoa hồng = `order.subtotal - order.discount_amount` (không tính trên phí vận chuyển).
- Khấu trừ thuế TNCN tại nguồn cho cá nhân không ký HĐLĐ: nếu `payout_amount >= 2000000` VND thì `tax_withheld = Math.round(payout_amount * 0.10)`, `net_payout = payout_amount - tax_withheld`.
- Đơn hàng bị hoàn trả/hủy trong thời gian Holding Period phải chuyển ngay hoa hồng tương ứng sang REJECTED.

## 7. Lỗi thường gặp & Checklist nghiệm thu

### Lỗi thực tế cần tránh
- [!] Cộng tiền hoa hồng vào ví cho phép rút ngay lúc khách vừa đặt đơn (chưa giao, chưa hết hạn đổi trả) dẫn đến CTV tự đặt đơn ảo, rút tiền rồi bom hàng.
- [!] Tính hoa hồng trên tổng giá trị đơn bao gồm cả phí ship và VAT làm âm biên lợi nhuận.
- [!] Quên quy định khấu trừ 10% thuế TNCN cho khoản chi trả >= 2 triệu VND dẫn đến rủi ro bị truy thu và phạt thuế khi quyết toán.

### Checklist đầu ra bắt buộc
- [ ] SDK/Script Frontend bắt `?ref=` lưu First-Party Cookie + localStorage theo Attribution Window.
- [ ] Bảng `affiliate_clicks`, `affiliate_commissions` và `payout_requests` gắn với sổ cái ví.
- [ ] Bộ rule kiểm tra Self-Referral và đơn hàng bất thường.
- [ ] Logic tự động tính khấu trừ 10% thuế TNCN khi chi trả >= 2.000.000 VND.

## 8. Hướng dẫn Cài đặt & Cấu trúc Kho

### Cài đặt trực tiếp vào dự án / công cụ AI
```bash
git clone https://github.com/vbc-official/fnt-affiliate-referral-tracking-sdk.git
```

- **Antigravity Plugin:** chép thư mục này vào `%USERPROFILE%\.gemini\config\plugins\fnt-affiliate-referral-tracking-sdk` (Windows) hoặc `~/.gemini/config/plugins/fnt-affiliate-referral-tracking-sdk` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** chép `skills/fnt-affiliate-referral-tracking-sdk/` vào `.agents/skills/fnt-affiliate-referral-tracking-sdk` hoặc `.claude/skills/fnt-affiliate-referral-tracking-sdk`.

### Cấu trúc tệp trong Repository
```text
fnt-affiliate-referral-tracking-sdk/
├── SKILL.md                              # Hướng dẫn chuẩn cho AI Agent (YAML + 6 mục)
├── skills/fnt-affiliate-referral-tracking-sdk/SKILL.md         # Bản tương thích Plugin/Agents
├── plugin.json                           # Metadata Antigravity Plugin
├── README.md                             # Tài liệu hướng dẫn đầy đủ
└── assets/icon.svg
```

## Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).

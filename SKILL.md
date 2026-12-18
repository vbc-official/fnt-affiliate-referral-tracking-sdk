---
name: fnt-affiliate-referral-tracking-sdk
description: >-
  Kích hoạt khi: Xây dựng chương trình Cộng tác viên (CTV), KOC/KOL hoặc 'Giới thiệu bạn bè nhận hoa hồng' cho sàn TMĐT, SaaS hoặc ứng dụng tài chính. Thiết kế kiến trúc hệ thống Affiliate / Referral Tracking từ lúc người dùng bấm link giới thiệu (First-Party Cookie, Attribution Window), ghi nhận đơn hàng, chờ hết thời gian hoàn trả đến giải ngân hoa hồng và chống tự mua (self-referral). Đầu ra: SDK/Script Frontend bắt `?ref=` lưu First-Party Cookie + localStorage theo Attribution Window.
---

# Thiết kế hệ thống ghi nhận hoa hồng Tiếp thị liên kết và chống gian lận

> **Nhóm chuyên môn:** Tích hợp Web/App & Fintech Việt Nam | **Repository:** `vbc-official/fnt-affiliate-referral-tracking-sdk`

## 1. Khi nào kích hoạt
- Xây dựng chương trình Cộng tác viên (CTV), KOC/KOL hoặc 'Giới thiệu bạn bè nhận hoa hồng' cho sàn TMĐT, SaaS hoặc ứng dụng tài chính.
- Cần xử lý chính xác mô hình ghi nhận (Last-Click vs First-Click), thời hạn cookie (Attribution Window 7-30 ngày) và mất dấu trên trình duyệt chặn cookie bên thứ ba.
- Cần cơ chế duyệt hoa hồng theo chu kỳ đối soát (tránh trả hoa hồng cho đơn bị bom hàng/hoàn trả) và phát hiện gian lận.

## 2. Căn cứ pháp lý & Chuẩn nghiệp vụ
- Nguyên tắc First-Party Tracking: sử dụng query parameter (`?ref=CODE`) lưu vào First-Party Cookie / LocalStorage và gửi kèm lên Backend khi đăng ký/đặt hàng.
- Nghĩa vụ khấu trừ thuế TNCN tại nguồn 10% đối với thu nhập hoa hồng của cá nhân cư trú từ 2.000.000 VND/lần trở lên (theo Thông tư 111/2013/TT-BTC).
- Mô hình trạng thái hoa hồng 2 bước: PENDING (chờ qua thời gian đổi trả) -> APPROVED (đã duyệt vào ví) hoặc REJECTED (đơn hủy/gian lận).

## 3. Dữ liệu đầu vào cần thu thập
| Thông tin cần có | Mô tả & Yêu cầu cụ thể |
| :--- | :--- |
| **Mô hình ghi nhận (Attribution Model)** | Last-Click (ưu tiên link bấm cuối cùng) hoặc First-Click, kèm thời hạn hiệu lực (Attribution Window, ví dụ 30 ngày). |
| **Cơ chế tính hoa hồng** | Tỷ lệ % theo danh mục sản phẩm hoặc số tiền cố định trên đơn đầu tiên / trọn đời (Lifetime). |
| **Thời gian giữ chờ đối soát (Holding Period)** | Số ngày sau khi đơn giao thành công (ví dụ 7-14 ngày) mới chuyển hoa hồng sang khả dụng để rút. |
| **Quy tắc chống gian lận (Anti-Fraud Rules)** | Chặn tự giới thiệu (self-referral), trùng SĐT/IP/thiết bị, hoặc tỷ lệ hủy đơn bất thường. |

## 4. Quy trình thực hiện từng bước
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

## 5. Công thức & Quy tắc kiểm soát
- Doanh thu tính hoa hồng = `order.subtotal - order.discount_amount` (không tính trên phí vận chuyển).
- Khấu trừ thuế TNCN tại nguồn cho cá nhân không ký HĐLĐ: nếu `payout_amount >= 2000000` VND thì `tax_withheld = Math.round(payout_amount * 0.10)`, `net_payout = payout_amount - tax_withheld`.
- Đơn hàng bị hoàn trả/hủy trong thời gian Holding Period phải chuyển ngay hoa hồng tương ứng sang REJECTED.

## 6. Lỗi thường gặp & Checklist nghiệm thu
### Lỗi thực tế cần tránh
- [!] Cộng tiền hoa hồng vào ví cho phép rút ngay lúc khách vừa đặt đơn (chưa giao, chưa hết hạn đổi trả) dẫn đến CTV tự đặt đơn ảo, rút tiền rồi bom hàng.
- [!] Tính hoa hồng trên tổng giá trị đơn bao gồm cả phí ship và VAT làm âm biên lợi nhuận.
- [!] Quên quy định khấu trừ 10% thuế TNCN cho khoản chi trả >= 2 triệu VND dẫn đến rủi ro bị truy thu và phạt thuế khi quyết toán.

### Checklist đầu ra bắt buộc
- [ ] SDK/Script Frontend bắt `?ref=` lưu First-Party Cookie + localStorage theo Attribution Window.
- [ ] Bảng `affiliate_clicks`, `affiliate_commissions` và `payout_requests` gắn với sổ cái ví.
- [ ] Bộ rule kiểm tra Self-Referral và đơn hàng bất thường.
- [ ] Logic tự động tính khấu trừ 10% thuế TNCN khi chi trả >= 2.000.000 VND.

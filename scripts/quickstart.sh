#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="418"
SKILL_SLUG="fnt-affiliate-referral-tracking-sdk"
REPO_URL="https://github.com/vbc-official/fnt-affiliate-referral-tracking-sdk.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Mô hình ghi nhận (Attribution Model)" "Last-Click (ưu tiên link bấm cuối cùng) hoặc First-Click, kèm thời hạn hiệu lực (Attribution Window, ví dụ 30 ngày)."
  printf '  - %s: %s\n' "Cơ chế tính hoa hồng" "Tỷ lệ % theo danh mục sản phẩm hoặc số tiền cố định trên đơn đầu tiên / trọn đời (Lifetime)."
  printf '  - %s: %s\n' "Thời gian giữ chờ đối soát (Holding Period)" "Số ngày sau khi đơn giao thành công (ví dụ 7-14 ngày) mới chuyển hoa hồng sang khả dụng để rút."
  printf '  - %s: %s\n' "Quy tắc chống gian lận (Anti-Fraud Rules)" "Chặn tự giới thiệu (self-referral), trùng SĐT/IP/thiết bị, hoặc tỷ lệ hủy đơn bất thường."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] SDK/Script Frontend bắt `?ref=` lưu First-Party Cookie + localStorage theo Attribution Window."
  printf '%s\n' "2. [ ] Bảng `affiliate_clicks`, `affiliate_commissions` và `payout_requests` gắn với sổ cái ví."
  printf '%s\n' "3. [ ] Bộ rule kiểm tra Self-Referral và đơn hàng bất thường."
  printf '%s\n' "4. [ ] Logic tự động tính khấu trừ 10% thuế TNCN khi chi trả >= 2.000.000 VND."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac

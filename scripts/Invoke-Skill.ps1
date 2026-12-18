<#
.SYNOPSIS
PowerShell runner for standalone skill repository fnt-affiliate-referral-tracking-sdk.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/fnt-affiliate-referral-tracking-sdk'
)

$ErrorActionPreference = 'Stop'
$SkillId = '418'
$SkillSlug = 'fnt-affiliate-referral-tracking-sdk'
$RepoUrl = 'https://github.com/vbc-official/fnt-affiliate-referral-tracking-sdk.git'

$RequiredInputs = @(
    @{ Field = 'Mô hình ghi nhận (Attribution Model)'; Detail = 'Last-Click (ưu tiên link bấm cuối cùng) hoặc First-Click, kèm thời hạn hiệu lực (Attribution Window, ví dụ 30 ngày).' },
    @{ Field = 'Cơ chế tính hoa hồng'; Detail = 'Tỷ lệ % theo danh mục sản phẩm hoặc số tiền cố định trên đơn đầu tiên / trọn đời (Lifetime).' },
    @{ Field = 'Thời gian giữ chờ đối soát (Holding Period)'; Detail = 'Số ngày sau khi đơn giao thành công (ví dụ 7-14 ngày) mới chuyển hoa hồng sang khả dụng để rút.' },
    @{ Field = 'Quy tắc chống gian lận (Anti-Fraud Rules)'; Detail = 'Chặn tự giới thiệu (self-referral), trùng SĐT/IP/thiết bị, hoặc tỷ lệ hủy đơn bất thường.' }
)
$Checklist = @(
    'SDK/Script Frontend bắt `?ref=` lưu First-Party Cookie + localStorage theo Attribution Window.',
    'Bảng `affiliate_clicks`, `affiliate_commissions` và `payout_requests` gắn với sổ cái ví.',
    'Bộ rule kiểm tra Self-Referral và đơn hàng bất thường.',
    'Logic tự động tính khấu trừ 10% thuế TNCN khi chi trả >= 2.000.000 VND.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Thiết kế hệ thống ghi nhận hoa hồng Tiếp thị liên kết và chống gian lận'
            Category = 'Tích hợp Web/App & Fintech Việt Nam'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}

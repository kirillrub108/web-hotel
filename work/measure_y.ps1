param([string]$DocxPath, [string]$JobsJson, [string]$OutJson)
$ErrorActionPreference = 'Stop'
$copyPath = Join-Path (Split-Path $OutJson -Parent) '_my_copy.docx'
Copy-Item -LiteralPath $DocxPath -Destination $copyPath -Force
$jobs = Get-Content -LiteralPath $JobsJson -Raw | ConvertFrom-Json
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try { $word.AutomationSecurity = 3; $word.Options.UpdateLinksAtOpen = $false } catch {}
try {
    $doc = $word.Documents.Open($copyPath, $false, $true, $false)
    $doc.Repaginate()
    $ps = $doc.PageSetup
    $out = [ordered]@{ pageHeight = [double]$ps.PageHeight; topMargin = [double]$ps.TopMargin; bottomMargin = [double]$ps.BottomMargin; rows = @() }
    $arr = @()
    foreach ($j in $jobs) {
        $pos = [int]$j.pos
        $r = $doc.Range($pos, $pos)
        $y = [double]$r.Information(6)
        $arr += [ordered]@{ ti = $j.ti; ri = $j.ri; y = $y }
    }
    $out.rows = $arr
    $doc.Close(0)
    $out | ConvertTo-Json -Depth 4 -Compress | Set-Content -LiteralPath $OutJson -Encoding UTF8
    Write-Output ("OK pageH=" + $out.pageHeight + " top=" + $out.topMargin + " bottom=" + $out.bottomMargin)
} finally {
    $word.Quit()
}

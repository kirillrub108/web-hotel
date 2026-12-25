param([string]$DocxPath, [string]$JobsJson, [string]$OutJson)
$ErrorActionPreference = 'Stop'
$copyPath = Join-Path (Split-Path $OutJson -Parent) '_sel_copy.docx'
Copy-Item -LiteralPath $DocxPath -Destination $copyPath -Force
$jobs = Get-Content -LiteralPath $JobsJson -Raw | ConvertFrom-Json
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try { $word.AutomationSecurity = 3; $word.Options.UpdateLinksAtOpen = $false } catch {}
try {
    $doc = $word.Documents.Open($copyPath, $false, $true, $false)
    $doc.Repaginate()
    $t6s = $doc.Content.Tables.Item(6).Range.Start
    $t7s = $doc.Content.Tables.Item(7).Range.Start
    $sel = $word.Selection
    $arr = @()
    foreach ($j in $jobs) {
        $base = if ($j.tag.StartsWith('T6')) { $t6s } else { $t7s }
        $pos = [int]($base + $j.off + 1)
        $sel.SetRange($pos, $pos)
        $arr += [ordered]@{ tag = $j.tag; page = $sel.Information(3); y = [double]$sel.Information(6) }
    }
    $doc.Close(0)
    $arr | ConvertTo-Json -Compress | Set-Content -LiteralPath $OutJson -Encoding UTF8
    Write-Output 'DONE sel'
} finally {
    $word.Quit()
}

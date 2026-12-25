param([string]$DocxPath, [string]$OutJson)
$ErrorActionPreference = 'Stop'
$copyPath = Join-Path (Split-Path $OutJson -Parent) '_ps_copy.docx'
Copy-Item -LiteralPath $DocxPath -Destination $copyPath -Force
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try { $word.AutomationSecurity = 3; $word.Options.UpdateLinksAtOpen = $false } catch {}
try {
    $doc = $word.Documents.Open($copyPath, $false, $true, $false)
    $doc.Repaginate()
    $pages = $doc.ComputeStatistics(2)
    $starts = @()
    for ($p = 1; $p -le $pages; $p++) {
        $starts += [int]$doc.GoTo(1, 1, $p).Start
    }
    $tblStarts = @()
    foreach ($t in $doc.Content.Tables) { $tblStarts += [int]$t.Range.Start }
    $obj = [ordered]@{ pages = $pages; pageStarts = $starts; tableStarts = $tblStarts }
    $obj | ConvertTo-Json -Compress | Set-Content -LiteralPath $OutJson -Encoding UTF8
    $doc.Close(0)
    Write-Output ("OK pages=" + $pages)
} finally {
    $word.Quit()
}

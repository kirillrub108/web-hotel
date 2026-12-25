param([string]$DocxPath)
$copyPath = Join-Path (Split-Path $DocxPath -Parent) 'p19_copy.docx'
Copy-Item -LiteralPath $DocxPath -Destination $copyPath -Force
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try { $word.AutomationSecurity = 3; $word.Options.UpdateLinksAtOpen = $false } catch {}
try {
    $doc = $word.Documents.Open($copyPath, $false, $true, $false)
    $doc.Repaginate()
    $s20 = [int]$doc.GoTo(1, 1, 20).Start
    $sel = $word.Selection
    foreach ($delta in @(3, 15, 40, 120, 200, 260)) {
        $pos = $s20 - $delta
        $sel.SetRange($pos, $pos)
        Write-Output ("delta=" + $delta + " page=" + $sel.Information(3) + " y=" + [double]$sel.Information(6))
    }
    $doc.Close(0)
} finally {
    $word.Quit()
}

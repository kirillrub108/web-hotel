param([string]$DocxPath, [string]$OutJson)
$ErrorActionPreference = 'Stop'
$copyPath = Join-Path (Split-Path $OutJson -Parent) '_c_copy.docx'
Copy-Item -LiteralPath $DocxPath -Destination $copyPath -Force
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try { $word.AutomationSecurity = 3; $word.Options.UpdateLinksAtOpen = $false } catch {}
try {
    $doc = $word.Documents.Open($copyPath, $false, $true, $false)
    $doc.Repaginate()
    $tables = @($doc.Content.Tables)
    $out = @()
    foreach ($ti in @(6, 7)) {
        $t = $tables[$ti - 1]
        for ($r = 1; $r -le 115; $r++) {
            $cells = @()
            for ($c = 1; $c -le 2; $c++) {
                try {
                    $cr = $t.Cell($r, $c).Range
                    # shrink to avoid end-of-cell marker: End-2 if length >=2
                    $s = $cr.Start
                    $e = [Math]::Max($s + 1, $cr.End - 2)
                    $rr = $doc.Range($s, $e)
                    $cells += [ordered]@{ p1 = $rr.Information(3); p2 = $rr.Information(3); ok = $true }
                } catch {
                    $cells += [ordered]@{ ok = $false; err = $_.Exception.Message }
                }
            }
            $out += [ordered]@{ ti = $ti; r = $r; cells = $cells }
        }
    }
    $doc.Close(0)
    $out | ConvertTo-Json -Depth 5 -Compress | Set-Content -LiteralPath $OutJson -Encoding UTF8
    Write-Output 'DONE cells'
} finally {
    $word.Quit()
}

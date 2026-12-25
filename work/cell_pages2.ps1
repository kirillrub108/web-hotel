param([string]$DocxPath, [string]$OutJson)
$ErrorActionPreference = 'Stop'
$copyPath = Join-Path (Split-Path $OutJson -Parent) '_c2_copy.docx'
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
        $cols = if ($ti -eq 6) { @(3, 4, 5) } else { @(2, 3, 4) }
        for ($r = 1; $r -le 115; $r++) {
            $info = $null
            foreach ($c in $cols) {
                try {
                    $cr = $t.Cell($r, $c).Range
                    $s = $cr.Start
                    $e = [Math]::Max($s + 1, $cr.End - 2)
                    $rr = $doc.Range($s, $e)
                    $txt = ($rr.Text -replace "[`r`a`n`f\x07]", '') -replace '\s+', ' '
                    if ($null -eq $info) {
                        $info = [ordered]@{ pStart = $rr.Information(3); text = $txt }
                    }
                } catch {}
            }
            if ($null -eq $info) { $info = [ordered]@{ pStart = -1; text = 'ERR' } }
            $out += [ordered]@{ ti = $ti; r = $r; p = $info.pStart; text = $info.text }
        }
    }
    $doc.Close(0)
    $out | ConvertTo-Json -Depth 4 -Compress | Set-Content -LiteralPath $OutJson -Encoding UTF8
    Write-Output 'DONE cells2'
} finally {
    $word.Quit()
}

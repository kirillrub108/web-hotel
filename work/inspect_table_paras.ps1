param([string]$DocxPath, [string]$OutDir)
$ErrorActionPreference = 'Continue'
$copyPath = Join-Path $OutDir '_inspect_copy.docx'
Copy-Item -LiteralPath $DocxPath -Destination $copyPath -Force
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try { $word.AutomationSecurity = 3; $word.Options.UpdateLinksAtOpen = $false } catch {}
try {
    $doc = $word.Documents.Open($copyPath, $false, $true, $false)
    $doc.Repaginate()
    $tables = @($doc.Content.Tables)
    $summary = @()
    for ($ti = 1; $ti -le $tables.Count; $ti++) {
        $t = $tables[$ti - 1]
        $rng = $t.Range
        $pStart = $rng.Start
        $pEnd = $rng.End
        $pg1 = $doc.Range($pStart, $pStart).Information(3)
        $pg2 = $doc.Range($pEnd - 1, $pEnd - 1).Information(3)
        $paras = @()
        foreach ($para in $rng.Paragraphs) {
            try {
                $pr = $para.Range
                $pg = $doc.Range($pr.Start, $pr.Start).Information(3)
                $tx = ($pr.Text -replace "[`r`a`n`f`v]", ' ' -replace '\s+', ' ').Trim()
                if ($tx.Length -gt 60) { $tx = $tx.Substring(0, 60) }
                $paras += [ordered]@{ off = ($pr.Start - $pStart); page = $pg; text = $tx }
            } catch {}
        }
        $prevPara = $rng.Paragraphs.Item(1).Previous()
        $capText = ''
        $listStr = ''
        if ($null -ne $prevPara) {
            $capText = ($prevPara.Range.Text -replace "[`r`a`n]", '').Trim()
            try { $listStr = [string]$prevPara.Range.ListFormat.ListString } catch {}
        }
        $obj = [ordered]@{ idx = $ti; pStart = $pg1; pEnd = $pg2; listStr = $listStr; caption = $capText; parasCount = $paras.Count; paras = $paras }
        $obj | ConvertTo-Json -Depth 4 -Compress | Set-Content -LiteralPath (Join-Path $OutDir ("tbl_paras\t_{0:D2}.json" -f $ti)) -Encoding UTF8
        $summary += [ordered]@{ idx = $ti; pStart = $pg1; pEnd = $pg2; listStr = $listStr; caption = $capText; parasCount = $paras.Count }
    }
    $summary | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $OutDir 'summary.json') -Encoding UTF8
    $doc.Close(0)
    Write-Output 'DONE'
} finally {
    $word.Quit()
}

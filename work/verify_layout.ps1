param([string]$DocxPath, [string]$OutDir)
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$copyPath = Join-Path $OutDir '_v_copy.docx'
Copy-Item -LiteralPath $DocxPath -Destination $copyPath -Force
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try { $word.AutomationSecurity = 3; $word.Options.UpdateLinksAtOpen = $false } catch {}
try {
    $doc = $word.Documents.Open($copyPath, $false, $true, $false)
    $doc.Repaginate()
    $pages = $doc.ComputeStatistics(2)
    $starts = New-Object 'System.Collections.Generic.List[int]'
    for ($p = 1; $p -le $pages; $p++) { $starts.Add([int]$doc.GoTo(1, 1, $p).Start) }
    $tablesInfo = @()
    $ti = 0
    foreach ($t in $doc.Content.Tables) {
        $ti++
        $s = [int]$t.Range.Start
        $e = [int]($t.Range.End - 1)
        $prevPara = $t.Range.Paragraphs.Item(1).Previous()
        $prevTxt = ''
        $prevPg = -1
        if ($null -ne $prevPara) {
            $prevTxt = ($prevPara.Range.Text -replace "[`r`a`n]", '').Trim()
            $prevS = [int]$prevPara.Range.Start
            # compute page via loop over starts (only 24*3 entries, fast in PS)
            $pp = 1
            for ($k = 0; $k -lt $starts.Count; $k++) { if ($starts[$k] -le $prevS) { $pp = $k + 1 } else { break } }
            $prevPg = $pp
        }
        $pg1 = 1; for ($k = 0; $k -lt $starts.Count; $k++) { if ($starts[$k] -le $s) { $pg1 = $k + 1 } else { break } }
        $pg2 = 1; for ($k = 0; $k -lt $starts.Count; $k++) { if ($starts[$k] -le $e) { $pg2 = $k + 1 } else { break } }
        $tablesInfo += [ordered]@{ idx = $ti; pStart = $pg1; pEnd = $pg2; prevPage = $prevPg; prevText = $prevTxt }
    }
    $pageArr = @()
    for ($p = 1; $p -le $pages; $p++) {
        $s = $starts[$p - 1]
        if ($p -lt $pages) { $e = $starts[$p] } else { $e = $doc.Content.End }
        $t = ''
        if ($e -gt $s) { $t = $doc.Range($s, $e).Text }
        $pageArr += [ordered]@{ page = $p; text = ($t -replace "`r", "`n") }
    }
    $doc.Close(0)
    [ordered]@{ pages = $pages; tables = $tablesInfo } | ConvertTo-Json -Depth 4 -Compress | Set-Content -LiteralPath (Join-Path $OutDir 'layout.json') -Encoding UTF8
    $pageArr | ConvertTo-Json -Depth 3 -Compress | Set-Content -LiteralPath (Join-Path $OutDir 'pages.json') -Encoding UTF8
    Write-Output ("OK pages=" + $pages + " tables=" + $tablesInfo.Count)
} finally {
    $word.Quit()
}

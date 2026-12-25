param([string]$DocxPath, [string]$OutDir)
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$logPath = Join-Path $OutDir 'progress.log'
function Log($msg) { Set-Content -LiteralPath $logPath -Value ((Get-Date -Format 'HH:mm:ss.fff') + ' ' + $msg) -Encoding UTF8 }
$copyPath = Join-Path $OutDir '_inspect_copy.docx'
Copy-Item -LiteralPath $DocxPath -Destination $copyPath -Force
$jsonPath = Join-Path $OutDir 'tables.json'
$pagesPath = Join-Path $OutDir 'pages.json'
Log 'creating Word'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try { $word.AutomationSecurity = 3; $word.Options.UpdateLinksAtOpen = $false } catch {}
try {
    $doc = $word.Documents.Open($copyPath, $false, $true, $false)
    $doc.Repaginate()
    $pages = $doc.ComputeStatistics(2)
    Log ("opened pages=" + $pages)

    # page texts via GoTo
    $pageArr = @()
    for ($p = 1; $p -le $pages; $p++) {
        $r1 = $doc.GoTo(1, 1, $p)
        $s = $r1.Start
        if ($p -lt $pages) { $e = $doc.GoTo(1, 1, $p + 1).Start } else { $e = $doc.Content.End }
        $t = ''
        if ($e -gt $s) { $t = $doc.Range($s, $e).Text }
        $t = $t -replace "`r", "`n"
        $pageArr += [ordered]@{ page = $p; text = $t }
    }
    $pageArr | ConvertTo-Json -Depth 3 -Compress | Set-Content -LiteralPath $pagesPath -Encoding UTF8
    Log 'page texts saved'

    $allTables = @($doc.Content.Tables)
    Log ("top tables=" + $allTables.Count)
    $tablesList = New-Object System.Collections.ArrayList
    foreach ($t in $allTables) {
        $rng = $t.Range
        $pStart = $rng.Start
        $pEnd = $rng.End
        $pgStart = $doc.Range($pStart, $pStart).Information(3)
        $pgEnd = $doc.Range($pEnd - 1, $pEnd - 1).Information(3)
        $rowsArr = @()
        $ri = 0
        foreach ($row in $t.Rows) {
            $ri++
            $rr = $row.Range
            $p1 = $doc.Range($rr.Start, $rr.Start).Information(3)
            $p2 = $doc.Range($rr.End - 1, $rr.End - 1).Information(3)
            $txt = $rr.Text -replace "[`r`a`n`f]", ' ' -replace '\s+', ' '
            if ($txt.Length -gt 100) { $txt = $txt.Substring(0, 100) }
            $rowsArr += [ordered]@{ i = $ri; p1 = $p1; p2 = $p2; text = $txt }
        }
        $prevPara = $rng.Paragraphs.Item(1).Previous()
        $capText = ''
        $listStr = ''
        if ($null -ne $prevPara) {
            $capText = ($prevPara.Range.Text -replace "[`r`a`n]", '').Trim()
            try { $listStr = $prevPara.Range.ListFormat.ListString } catch {}
        }
        [void]$tablesList.Add([ordered]@{
            idx = $tablesList.Count + 1
            pStart = $pgStart
            pEnd = $pgEnd
            rowsCount = $rowsArr.Count
            listStr = $listStr
            caption = $capText
            rows = $rowsArr
        })
        Log ("t" + $tablesList.Count + " p" + $pgStart + "-" + $pgEnd)
    }
    $res = [ordered]@{ pages = $pages; tablesCount = $allTables.Count; tables = $tablesList }
    $doc.Close(0)
    $res | ConvertTo-Json -Depth 6 -Compress | Set-Content -LiteralPath $jsonPath -Encoding UTF8
    Log 'ALL DONE'
    Write-Output ("OK PAGES=" + $pages + " T=" + $allTables.Count)
} finally {
    $word.Quit()
}

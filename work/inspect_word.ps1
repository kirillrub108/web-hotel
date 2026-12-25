param([string]$DocxPath, [string]$OutDir)
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$logPath = Join-Path $OutDir 'progress.log'
function Log($msg) { Add-Content -LiteralPath $logPath -Value ((Get-Date -Format 'HH:mm:ss.fff') + ' ' + $msg) -Encoding UTF8 }
$copyPath = Join-Path $OutDir '_inspect_copy.docx'
Copy-Item -LiteralPath $DocxPath -Destination $copyPath -Force
$pdfPath = Join-Path $OutDir 'render.pdf'
$jsonPath = Join-Path $OutDir 'tables.json'
Remove-Item -LiteralPath $logPath -Force -ErrorAction SilentlyContinue
Log 'creating Word.Application'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try { $word.AutomationSecurity = 3 } catch { Log ("AutomationSecurity err: " + $_.Exception.Message) }
try { $word.Options.UpdateLinksAtOpen = $false; $word.Options.UpdateFieldsAtPrint = $false; $word.Options.PrintBackground = $false } catch { Log ("Options err: " + $_.Exception.Message) }
Log 'opening doc'
try {
    $doc = $word.Documents.Open($copyPath, $false, $true, $false)
    Log 'doc opened'
    $doc.Repaginate()
    $pages = $doc.ComputeStatistics(2)
    Log ("repaginated, pages=" + $pages)
    $doc.ExportAsFixedFormat($pdfPath, 17)
    Log 'pdf exported'

    $allTables = @($doc.Content.Tables)
    Log ("content tables count=" + $allTables.Count)
    $tablesList = New-Object System.Collections.ArrayList
    foreach ($t in $allTables) {
        $rng = $t.Range
        $pStart = $rng.Start
        $pEnd = $rng.End
        $rStart = $doc.Range($pStart, $pStart)
        $rEnd = $doc.Range($pEnd - 1, $pEnd - 1)
        $pgStart = $rStart.Information(3)
        $pgEnd = $rEnd.Information(3)
        # Fast row pages via GoTo or Information on row range
        $rowsArr = @()
        $ri = 0
        foreach ($row in $t.Rows) {
            $ri++
            $rr = $row.Range
            $rs = $doc.Range($rr.Start, $rr.Start)
            $re = $doc.Range($rr.End - 1, $rr.End - 1)
            $txt = $rr.Text -replace "[`r`a`n`f]", ' ' -replace '\s+', ' '
            if ($txt.Length -gt 120) { $txt = $txt.Substring(0, 120) }
            $rowsArr += [ordered]@{ i = $ri; p1 = $rs.Information(3); p2 = $re.Information(3); text = $txt }
        }
        # caption paragraph immediately preceding table: use Previous paragraph
        $prevPara = $rng.Paragraphs.Item(1).Previous()
        $capText = ''
        $listStr = ''
        if ($null -ne $prevPara) {
            $capText = ($prevPara.Range.Text -replace "[`r`a`n]", '').Trim()
            try { $listStr = $prevPara.Range.ListFormat.ListString } catch {}
        }
        [void]$tablesList.Add([ordered]@{
            idx = $tablesList.Count + 1
            start = $pStart
            end = $pEnd
            pStart = $pgStart
            pEnd = $pgEnd
            rowsCount = $rowsArr.Count
            listStr = $listStr
            caption = $capText
            rows = $rowsArr
        })
        Log ("table " + $tablesList.Count + " done p" + $pgStart + "-" + $pgEnd)
    }
    $res = [ordered]@{ pages = $pages; tablesCount = $allTables.Count; tables = $tablesList }
    $doc.Close(0)
    Log 'doc closed'
    $res | ConvertTo-Json -Depth 6 -Compress | Set-Content -LiteralPath $jsonPath -Encoding UTF8
    Log 'json written'
    Write-Output ("OK PAGES=" + $pages + " T=" + $allTables.Count)
} finally {
    $word.Quit()
}

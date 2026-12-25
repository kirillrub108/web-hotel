param([string]$DocxPath, [string]$OutJson)
$ErrorActionPreference = 'Stop'
$copyPath = Join-Path (Split-Path $OutJson -Parent) '_m_copy.docx'
Copy-Item -LiteralPath $DocxPath -Destination $copyPath -Force
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try { $word.AutomationSecurity = 3; $word.Options.UpdateLinksAtOpen = $false } catch {}
try {
    $doc = $word.Documents.Open($copyPath, $false, $true, $false)
    $doc.Repaginate()
    $ps = $doc.PageSetup
    $pgInfo = [ordered]@{ pageHeight = [double]$ps.PageHeight; topMargin = [double]$ps.TopMargin; bottomMargin = [double]$ps.BottomMargin }
    $tables = @($doc.Content.Tables)
    $res = [ordered]@{ pageInfo = $pgInfo; tables = @() }
    $tList = @()
    foreach ($t in $tables) {
        $tList += [int]$t.Range.Start
    }
    $res.tables = $tList
    $res | ConvertTo-Json -Compress | Set-Content -LiteralPath $OutJson -Encoding UTF8
    # measure Y for paragraphs passed via a separate json file of positions
    $doc.Close(0)
} finally {
    $word.Quit()
}

param([string]$DocxPath, [string]$LogPath)
$ErrorActionPreference = 'Stop'
function Log($m) { Add-Content -LiteralPath $LogPath -Value ((Get-Date -Format 'HH:mm:ss.fff') + ' ' + $m) -Encoding UTF8 }
Remove-Item -LiteralPath $LogPath -Force -ErrorAction SilentlyContinue
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try { $word.AutomationSecurity = 3; $word.Options.UpdateLinksAtOpen = $false } catch {}
Log 'created word'
try {
    $doc = $word.Documents.Open($DocxPath, $false, $false, $false)
    Log 'opened'
    $doc.Repaginate()
    $tocs = $doc.TablesOfContents
    Log ("tocs count=" + $tocs.Count)
    for ($i = 1; $i -le $tocs.Count; $i++) {
        $tocs.Item($i).Update()
        Log ("toc " + $i + " updated")
    }
    $doc.Repaginate()
    $pages = $doc.ComputeStatistics(2)
    Log ("pages after toc update=" + $pages)
    $doc.Save()
    Log 'saved'
    $doc.Close(0)
    Write-Output ("OK pages=" + $pages)
} finally {
    $word.Quit()
}

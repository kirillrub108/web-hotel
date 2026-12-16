$ErrorActionPreference = 'Stop'
$docx = 'C:\Users\Kirill\Desktop\web-hotel\report\work_full_review\reviewed.docx'
$pdf = 'C:\Users\Kirill\Desktop\web-hotel\report\work_full_review\reviewed.pdf'
$log = 'C:\Users\Kirill\Desktop\web-hotel\report\work_full_review\word_toc.txt'
$word = $null
$doc = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $doc = $word.Documents.Open($docx, $false, $false)
    $doc.Repaginate()
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    [void]$doc.Fields.Update()
    $doc.Repaginate()
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    $doc.Repaginate()
    $doc.Save()
    $pages = $doc.ComputeStatistics(2)
    $tocCount = $doc.TablesOfContents.Count
    $tocText = if ($tocCount -gt 0) { $doc.TablesOfContents.Item(1).Range.Text } else { '' }
    $doc.ExportAsFixedFormat($pdf, 17)
    @("Pages: $pages", "TOC count: $tocCount", 'TOC text:', $tocText) | Set-Content -Path $log -Encoding UTF8
    Write-Output "Word: pages=$pages, TOC=$tocCount, TOC chars=$($tocText.Length)"
}
finally {
    if ($doc -ne $null) { $doc.Close(0) }
    if ($word -ne $null) { $word.Quit() }
}

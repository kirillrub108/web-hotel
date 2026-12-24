param(
    [Parameter(Mandatory=$true)][string]$InputDocx,
    [Parameter(Mandatory=$true)][string]$OutputPdf
)
$word = $null
$doc = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $doc = $word.Documents.Open($InputDocx, $false, $true)
    try {
        $doc.ExportAsFixedFormat($OutputPdf, 17)
    }
    catch {
        Write-Warning "ExportAsFixedFormat failed; using SaveAs2 PDF fallback: $($_.Exception.Message)"
        $doc.SaveAs2($OutputPdf, 17)
    }
    Write-Output $OutputPdf
}
finally {
    if ($doc -ne $null) { $doc.Close($false) }
    if ($word -ne $null) { $word.Quit() }
}

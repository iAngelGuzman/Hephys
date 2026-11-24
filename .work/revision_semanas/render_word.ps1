$ErrorActionPreference = 'Stop'
$taskRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$renderRoot = Join-Path $PSScriptRoot 'word_render'
New-Item -ItemType Directory -Force $renderRoot | Out-Null
$wordApp = New-Object -ComObject Word.Application
$wordApp.Visible = $false
$wordApp.DisplayAlerts = 0
try {
    foreach ($file in Get-ChildItem -LiteralPath (Join-Path $taskRoot 'outputs\Semanas corregidas') -Filter '*.docx') {
        $document = $null
        try {
            $document = $wordApp.Documents.Open($file.FullName, $false, $false, $false)
            $document.Repaginate()
            foreach ($toc in $document.TablesOfContents) { $toc.Update() }
            $document.Repaginate()
            $document.Save()
            $pdfPath = Join-Path $renderRoot ($file.BaseName + '.pdf')
            $document.ExportAsFixedFormat($pdfPath, 17)
            Write-Output ($file.Name + ' | paginas: ' + $document.ComputeStatistics(2))
        } finally {
            if ($null -ne $document) { $document.Close(0) }
        }
    }
} finally {
    $wordApp.Quit()
}

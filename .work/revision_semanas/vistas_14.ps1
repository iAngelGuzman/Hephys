$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$dest = Join-Path $PSScriptRoot 'vistas-14'
New-Item -ItemType Directory -Path $dest -Force | Out-Null
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    foreach ($file in Get-ChildItem -LiteralPath (Join-Path $root 'outputs\Semanas corregidas') -Filter 'Semana*.docx') {
        $doc = $word.Documents.Open($file.FullName, $false, $true, $false)
        try {
            $doc.Repaginate()
            $doc.ExportAsFixedFormat((Join-Path $dest ($file.BaseName + '.pdf')), 17)
            Write-Output $file.Name
        } finally {
            $doc.Close(0)
        }
    }
} finally {
    $word.Quit()
}

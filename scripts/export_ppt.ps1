$pptName = $args[0]
if (-not $pptName) { $pptName = "presentation.pptx" }

$pptPath = "C:\tmp\$pptName"
$outDir  = "C:\tmp\ppt_slides"

if (Test-Path $outDir) { Remove-Item "$outDir\*" -Force }
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

$ppt = New-Object -ComObject PowerPoint.Application
$pres = $ppt.Presentations.Open($pptPath, 1, 0, 0)

foreach ($slide in $pres.Slides) {
    $idx = $slide.SlideIndex
    $outFile = "$outDir\slide_$idx.png"
    $slide.Export($outFile, "PNG", 1920, 1080)
    Write-Host "Slide $idx -> $outFile"
}

$pres.Close()
$ppt.Quit()
[System.Runtime.InteropServices.Marshal]::ReleaseComObject($ppt) | Out-Null
Write-Host "DONE"

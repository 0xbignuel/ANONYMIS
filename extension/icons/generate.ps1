# Rasterisation du logo Foundry (le F en cinq carrés blancs sur un carré d'encre) avec les API Windows, sans paquet externe.
# Le F occupe les colonnes 3 à 9 et les lignes 2 à 10 d'une grille de 12 : chaque carré fait 2 unités.
Add-Type -AssemblyName System.Drawing
$squares = @(@(5, 2), @(7, 2), @(3, 4), @(5, 6), @(3, 8))
foreach ($size in @(16, 32, 48, 128)) {
    $bitmap = New-Object System.Drawing.Bitmap ($size * 4), ($size * 4)
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    $graphics.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::None
    $graphics.ScaleTransform(($size * 4 / 12), ($size * 4 / 12))
    $ink = New-Object System.Drawing.SolidBrush ([System.Drawing.ColorTranslator]::FromHtml('#16181d'))
    $graphics.FillRectangle($ink, 0, 0, 12, 12)
    foreach ($square in $squares) { $graphics.FillRectangle([System.Drawing.Brushes]::White, $square[0], $square[1], 2, 2) }
    $output = New-Object System.Drawing.Bitmap $size, $size
    $scaled = [System.Drawing.Graphics]::FromImage($output)
    $scaled.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $scaled.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::Half
    $scaled.DrawImage($bitmap, 0, 0, $size, $size)
    $output.Save((Join-Path $PSScriptRoot "icon$size.png"), [System.Drawing.Imaging.ImageFormat]::Png)
    $scaled.Dispose(); $output.Dispose(); $ink.Dispose(); $graphics.Dispose(); $bitmap.Dispose()
}

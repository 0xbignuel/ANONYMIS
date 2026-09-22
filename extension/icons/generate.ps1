# Rasterisation du logo avec les API Windows, sans paquet externe.
Add-Type -AssemblyName System.Drawing
foreach ($size in @(16, 32, 48, 128)) {
    $bitmap = New-Object System.Drawing.Bitmap ($size * 4), ($size * 4)
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    $graphics.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $graphics.ScaleTransform(($size * 4 / 64), ($size * 4 / 64))
    $background = New-Object System.Drawing.Drawing2D.GraphicsPath
    $background.AddArc(0, 0, 34, 34, 180, 90)
    $background.AddArc(30, 0, 34, 34, 270, 90)
    $background.AddArc(30, 30, 34, 34, 0, 90)
    $background.AddArc(0, 30, 34, 34, 90, 90)
    $background.CloseFigure()
    $brush = New-Object System.Drawing.SolidBrush ([System.Drawing.ColorTranslator]::FromHtml('#225e49'))
    $graphics.FillPath($brush, $background)
    $shield = New-Object System.Drawing.Drawing2D.GraphicsPath
    $shield.AddLine(32, 12, 48, 18)
    $shield.AddLine(48, 18, 48, 31)
    $shield.AddBezier(48, 31, 48, 42, 40, 49, 32, 53)
    $shield.AddBezier(32, 53, 24, 49, 16, 42, 16, 31)
    $shield.AddLine(16, 31, 16, 18)
    $shield.CloseFigure()
    $pen = New-Object System.Drawing.Pen ([System.Drawing.ColorTranslator]::FromHtml('#b8ddc3')), 2.5
    $pen.LineJoin = [System.Drawing.Drawing2D.LineJoin]::Round
    $graphics.DrawPath($pen, $shield)
    foreach ($x in @(24, 32, 40)) { $graphics.FillEllipse([System.Drawing.Brushes]::White, ($x - 2.5), 28.5, 5, 5) }
    $output = New-Object System.Drawing.Bitmap $size, $size
    $scaled = [System.Drawing.Graphics]::FromImage($output)
    $scaled.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $scaled.DrawImage($bitmap, 0, 0, $size, $size)
    $output.Save((Join-Path $PSScriptRoot "icon$size.png"), [System.Drawing.Imaging.ImageFormat]::Png)
    $scaled.Dispose(); $output.Dispose(); $pen.Dispose(); $brush.Dispose()
    $shield.Dispose(); $background.Dispose(); $graphics.Dispose(); $bitmap.Dispose()
}

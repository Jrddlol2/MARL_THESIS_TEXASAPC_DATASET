# Exports the poster to PDF with PowerPoint, and lists any text taller than its box.
param($in, $out)
$a = New-Object -ComObject PowerPoint.Application
try {
  $p = $a.Presentations.Open($in, $true, $false, $false)
  foreach ($s in $p.Slides(1).Shapes) {
    if ($s.HasTextFrame -and $s.TextFrame.HasText) {
      $o = $s.TextFrame.TextRange.BoundHeight - $s.Height
      if ($o -gt 1) { "OVERFLOW {0}: {1:N1} mm" -f $s.Name, ($o * 25.4 / 72) }
      $r = $s.TextFrame.TextRange.BoundWidth - $s.Width
      if ($r -gt 1) { "TOO WIDE {0}: {1:N1} mm" -f $s.Name, ($r * 25.4 / 72) }
    }
  }
  $p.SaveAs($out, 32)
  $p.Close()
} finally { if ($a.Presentations.Count -eq 0) { $a.Quit() } }

Set-Location $PSScriptRoot

Write-Host "Generating and publishing with serveo..."
& ".\.venv\Scripts\python.exe" ".\start_serveo_public.py"

if ($LASTEXITCODE -ne 0) {
  throw "Public service failed to start. See serveo-daemon.log for details."
}

Write-Host "Public URL:"
Get-Content ".\public_url.txt"

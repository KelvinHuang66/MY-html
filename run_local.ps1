Set-Location $PSScriptRoot
& ".\.venv\Scripts\python.exe" ".\src\generate_site.py"
& ".\.venv\Scripts\python.exe" ".\serve.py"

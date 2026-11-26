# Check everything before you push (PowerShell, Windows).
# Run:  powershell -ExecutionPolicy Bypass -File scripts/check.ps1
# PowerShell does not stop by itself when a program (bicep, ruff, pytest) fails.
# So after each program we look at $LASTEXITCODE: 0 = OK, anything else = failed.

function Step($title, [scriptblock]$command) {
    Write-Host $title
    & $command
    if ($LASTEXITCODE -ne 0) {
        Write-Host "FAILED: $title" -ForegroundColor Red
        exit 1
    }
}

Step "1. Build the infrastructure code" { bicep build infra/main.bicep --stdout | Out-Null }
Step "2. Lint the infrastructure code"  { bicep lint infra/main.bicep }
Step "3. Lint the Python code"          { ruff check . }
Step "4. Tests"                         { pytest }
Step "5. Security scan" { pip-audit --skip-editable }
Write-Host "All checks passed." -ForegroundColor Green

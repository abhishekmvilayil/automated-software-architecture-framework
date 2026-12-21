Set-Location "D:\automated-software-architecture-framework\automated-software-architecture-framework"
$env:STREAMLIT_BROWSER_GATHER_USAGE_STATS = "false"
# Start streamlit detached so it survives the parent shell exit
$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName = (Resolve-Path ".\venv\Scripts\streamlit.exe").Path
$psi.Arguments = "run app\main.py --server.headless true --server.port 8501 --server.address 0.0.0.0 --browser.gatherUsageStats false"
$psi.UseShellExecute = $false
$psi.RedirectStandardOutput = $true
$psi.RedirectStandardError = $true
$p = [System.Diagnostics.Process]::Start($psi)
"Started Streamlit PID: $($p.Id)"
Start-Sleep -Seconds 6
$running = -not $p.HasExited
"Running after 6s: $running"
if (-not $running) {
    "STDOUT: " + $p.StandardOutput.ReadToEnd()
    "STDERR: " + $p.StandardError.ReadToEnd()
}

$ErrorActionPreference = "Stop"

$modelPath = Join-Path $PSScriptRoot "models\mounting-bracket.glb"
$viewerPath = Join-Path $PSScriptRoot "viewer\index.html"
if (-not (Test-Path -LiteralPath $modelPath)) { throw "3D model not found: $modelPath" }
if (-not (Test-Path -LiteralPath $viewerPath)) { throw "Viewer not found: $viewerPath" }

$port = 8766
$viewerUrl = "http://127.0.0.1:$port/viewer/"
$serverReady = $false
try {
    $response = Invoke-WebRequest -Uri $viewerUrl -UseBasicParsing -TimeoutSec 1
    $serverReady = $response.StatusCode -eq 200
} catch { $serverReady = $false }

if (-not $serverReady) {
    $python = Get-Command py -ErrorAction SilentlyContinue
    if (-not $python) { throw "Python launcher 'py' is required to start the local viewer." }
    Start-Process -FilePath $python.Source -ArgumentList @(
        "-m", "http.server", "$port", "--bind", "127.0.0.1", "--directory", $PSScriptRoot
    ) -WindowStyle Hidden
    for ($attempt = 0; $attempt -lt 20; $attempt++) {
        Start-Sleep -Milliseconds 250
        try {
            $response = Invoke-WebRequest -Uri $viewerUrl -UseBasicParsing -TimeoutSec 1
            if ($response.StatusCode -eq 200) { $serverReady = $true; break }
        } catch { $serverReady = $false }
    }
}

if (-not $serverReady) { throw "The viewer did not become ready at $viewerUrl" }
Write-Host "Case 02 viewer: $viewerUrl"
Start-Process $viewerUrl

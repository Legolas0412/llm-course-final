$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Write-Host 'Opening engineering-drawing case 03 at http://127.0.0.1:8767/viewer/'
Start-Process 'http://127.0.0.1:8767/viewer/'
& C:\Windows\py.exe -m http.server 8767 --bind 127.0.0.1 --directory $root

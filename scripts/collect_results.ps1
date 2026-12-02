# Sbor fakticheskih rezultatov, zhurnalov i sistemnyh pokazateley.
# Zapusk:  powershell -ExecutionPolicy Bypass -File .\scripts\collect_results.ps1

$ErrorActionPreference = "Continue"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

$results = Join-Path $ProjectRoot "results"
$raw = Join-Path $results "raw"
$graphs = Join-Path $results "graphs"
New-Item -ItemType Directory -Force -Path $raw, $graphs | Out-Null

function Save-Cmd {
    param([string]$File, [string]$Command)
    Write-Host "[collect] $Command" -ForegroundColor Cyan
    $output = Invoke-Expression $Command 2>&1 | Out-String
    Set-Content -Path (Join-Path $raw $File) -Value $output -Encoding UTF8
    return $output
}

Save-Cmd "docker_version.txt" "docker --version"
Save-Cmd "docker_version_full.txt" "docker version"
Save-Cmd "docker_info.txt" "docker info"
Save-Cmd "compose_ps.txt" "docker compose ps"
Save-Cmd "docker_ps_a.txt" "docker ps -a --filter name=lab7"
Save-Cmd "docker_images.txt" "docker images --filter reference=lab7-*"
Save-Cmd "docker_stats.txt" "docker stats --no-stream lab7-web lab7-images lab7-styles"
Save-Cmd "docker_network_ls.txt" "docker network ls"
Save-Cmd "docker_network_inspect.txt" "docker network inspect lab7-net"
Save-Cmd "docker_volume_ls.txt" "docker volume ls --filter name=lab7"
Save-Cmd "docker_volume_inspect.txt" "docker volume inspect lab7-images-data"
Save-Cmd "docker_top_web.txt" "docker top lab7-web"
Save-Cmd "docker_top_images.txt" "docker top lab7-images"
Save-Cmd "docker_top_styles.txt" "docker top lab7-styles"
Save-Cmd "logs_web.txt" "docker logs --tail 80 lab7-web"
Save-Cmd "logs_images.txt" "docker logs --tail 80 lab7-images"
Save-Cmd "logs_styles.txt" "docker logs --tail 80 lab7-styles"
Save-Cmd "inspect_web.txt" "docker inspect lab7-web"
Save-Cmd "inspect_images.txt" "docker inspect lab7-images"
Save-Cmd "inspect_styles.txt" "docker inspect lab7-styles"
Save-Cmd "history_web.txt" "docker history lab7-web:1.0"
Save-Cmd "history_images.txt" "docker history lab7-images:1.0"
Save-Cmd "history_styles.txt" "docker history lab7-styles:1.0"

docker tag lab7-web:1.0 lab7-web:1.1 2>$null
docker tag lab7-images:1.0 lab7-images:1.1 2>$null
docker tag lab7-styles:1.0 lab7-styles:1.1 2>$null
Save-Cmd "docker_images_tags.txt" "docker images --filter reference=lab7-*"

$imageRows = docker images --filter "reference=lab7-*" --format "{{.Repository}},{{.Tag}},{{.Size}},{{.ID}}"
$statsRows = docker stats --no-stream --format "{{.Name}},{{.CPUPerc}},{{.MemUsage}},{{.MemPerc}},{{.PIDs}}" lab7-web lab7-images lab7-styles

$httpTargets = @(
    @{ name = "html"; url = "http://127.0.0.1:8080/" },
    @{ name = "css"; url = "http://127.0.0.1:8080/styles/style.css" },
    @{ name = "image"; url = "http://127.0.0.1:8080/images/avatar.png" }
)

$httpCsv = @("attempt,target,url,status,ms")
$httpJson = @()
foreach ($target in $httpTargets) {
    for ($i = 1; $i -le 5; $i++) {
        $sw = [System.Diagnostics.Stopwatch]::StartNew()
        $status = "ERROR"
        try {
            $r = Invoke-WebRequest -Uri $target.url -UseBasicParsing -TimeoutSec 8
            $status = [int]$r.StatusCode
        } catch {
            if ($_.Exception.Response) { $status = [int]$_.Exception.Response.StatusCode }
        }
        $sw.Stop()
        $ms = [math]::Round($sw.Elapsed.TotalMilliseconds, 1)
        $httpCsv += "$i,$($target.name),$($target.url),$status,$ms"
        $httpJson += [pscustomobject]@{ attempt = $i; target = $target.name; url = $target.url; status = "$status"; ms = $ms }
    }
}

$imageCsv = @("repository,tag,size,id") + @($imageRows)
$statsCsv = @("name,cpu,mem_usage,mem_perc,pids") + @($statsRows)
Set-Content (Join-Path $results "images.csv") -Value $imageCsv -Encoding UTF8
Set-Content (Join-Path $results "stats.csv") -Value $statsCsv -Encoding UTF8
Set-Content (Join-Path $results "http_timings.csv") -Value $httpCsv -Encoding UTF8

$volumeSize = docker system df -v 2>$null
Set-Content (Join-Path $raw "docker_system_df.txt") -Value ($volumeSize | Out-String) -Encoding UTF8

$psOut = docker compose ps --format json
$containerInfo = @()
if ($psOut) {
    try {
        $parsed = $psOut | ConvertFrom-Json
        $containerInfo = @($parsed)
    } catch {
        $containerInfo = @($psOut)
    }
}

$metrics = [ordered]@{
    collected_at = (Get-Date).ToString("s")
    site = "http://127.0.0.1:8080"
    containers = $containerInfo
    images = @($imageRows)
    stats = @($statsRows)
    http = $httpJson
}
$metrics | ConvertTo-Json -Depth 6 | Set-Content (Join-Path $results "metrics.json") -Encoding UTF8

python (Join-Path $ProjectRoot "scripts\make_graphs.py")
if ($LASTEXITCODE -ne 0) {
    Write-Host "[collect] Grafiki ne postroeny. Proverte Python i CSV." -ForegroundColor Yellow
}

Write-Host "[collect] Fayly sohraneny v $results" -ForegroundColor Green

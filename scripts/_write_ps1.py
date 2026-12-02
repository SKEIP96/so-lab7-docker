#!/usr/bin/env python3
"""Пишет PowerShell-скрипты в UTF-8 с BOM, без CRLF-удвоения."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def save(name: str, text: str) -> None:
    data = "\n".join(line.rstrip() for line in text.strip("\n").split("\n")) + "\n"
    (ROOT / name).write_bytes(b"\xef\xbb\xbf" + data.encode("utf-8"))
    print("wrote", name)


save("start.ps1", r"""
# Сборка и запуск веб-контейнеров лабораторной 7.
# Запуск:  powershell -ExecutionPolicy Bypass -File .\scripts\start.ps1

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

function Write-Step([string]$Message) {
    Write-Host "[start] $Message" -ForegroundColor Cyan
}

try {
    Write-Step "Проверка Docker Engine..."
    docker info --format "{{.ServerVersion}}" | Out-Null
    if ($LASTEXITCODE -ne 0) {
        throw "Docker Desktop не запущен. Откройте Docker Desktop и повторите команду."
    }

    Write-Step "Рабочая папка: $ProjectRoot"
    Write-Step "Сборка и запуск контейнеров web, images, styles..."
    docker compose up -d --build
    if ($LASTEXITCODE -ne 0) {
        throw "docker compose up завершился с ошибкой."
    }

    Write-Step "Ожидание готовности сайта..."
    $ready = $false
    for ($i = 1; $i -le 20; $i++) {
        try {
            $response = Invoke-WebRequest -Uri "http://127.0.0.1:8080/" -UseBasicParsing -TimeoutSec 3
            if ($response.StatusCode -eq 200) {
                $ready = $true
                break
            }
        } catch {
            Start-Sleep -Seconds 2
        }
    }

    docker compose ps
    Write-Host ""
    if ($ready) {
        Write-Host "Сайт доступен: http://127.0.0.1:8080" -ForegroundColor Green
    } else {
        Write-Host "Контейнеры запущены, но HTTP-проверка ещё не прошла." -ForegroundColor Yellow
    }
    Write-Host "Лабораторная 1 запускается отдельно:"
    Write-Host "  docker compose --profile lab1 run --rm lab1"
} catch {
    Write-Host "[ошибка] $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
""")

save("stop.ps1", r"""
# Корректная остановка проекта без удаления именованных томов.
# Запуск:  powershell -ExecutionPolicy Bypass -File .\scripts\stop.ps1
# Важно: не используется docker compose down -v.

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

Write-Host "[stop] Остановка контейнеров. Том lab7-images-data сохраняется." -ForegroundColor Cyan
docker compose down
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ошибка] Не удалось остановить проект." -ForegroundColor Red
    exit 1
}

Write-Host "[stop] Проверка, что том не удалён:" -ForegroundColor Cyan
docker volume ls --filter "name=lab7-images-data"
Write-Host "[stop] Готово." -ForegroundColor Green
""")

save("test.ps1", r"""
# Автоматическая проверка сайта и внутренних сервисов.
# Запуск:  powershell -ExecutionPolicy Bypass -File .\scripts\test.ps1

$ErrorActionPreference = "Continue"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

$script:Passed = 0
$script:Failed = 0
$script:Results = New-Object System.Collections.Generic.List[object]

function Invoke-Check {
    param(
        [string]$Name,
        [scriptblock]$Action
    )
    try {
        & $Action
        $script:Passed++
        $script:Results.Add([pscustomobject]@{ name = $Name; status = "PASS"; details = "ok" })
        Write-Host "  PASS  $Name" -ForegroundColor Green
    } catch {
        $script:Failed++
        $script:Results.Add([pscustomobject]@{ name = $Name; status = "FAIL"; details = $_.Exception.Message })
        Write-Host "  FAIL  $Name :: $($_.Exception.Message)" -ForegroundColor Red
    }
}

function Get-Http {
    param([string]$Url)
    return Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 8
}

Write-Host "[test] Проверка лабораторной 7" -ForegroundColor Cyan

Invoke-Check "HTML главной страницы (HTTP 200)" {
    $r = Get-Http "http://127.0.0.1:8080/"
    if ($r.StatusCode -ne 200) { throw "Kod $($r.StatusCode)" }
    if ($r.Content -notmatch "SD-242") { throw "V HTML net ozhidaemogo teksta" }
}

Invoke-Check "CSS через reverse proxy /styles/style.css" {
    $r = Get-Http "http://127.0.0.1:8080/styles/style.css"
    if ($r.StatusCode -ne 200) { throw "Kod $($r.StatusCode)" }
    if ($r.Content -notmatch "--accent") { throw "CSS ne soderzhit peremennyh temy" }
}

Invoke-Check "Izobrazhenie cherez reverse proxy /images/avatar.png" {
    $r = Get-Http "http://127.0.0.1:8080/images/avatar.png"
    if ($r.StatusCode -ne 200) { throw "Kod $($r.StatusCode)" }
    if ($r.RawContentLength -lt 100) { throw "Slishkom malenkiy otvet" }
}

Invoke-Check "Fayl Docker Volume dostupen po HTTP" {
    $r = Get-Http "http://127.0.0.1:8080/images/persistent/volume-demo.txt"
    if ($r.StatusCode -ne 200) { throw "Kod $($r.StatusCode)" }
    if ($r.Content -notmatch "lab7-images-data") { throw "Net metki toma" }
}

Invoke-Check "Konteyner web resolvit DNS-imya images" {
    docker exec lab7-web wget -q -O /dev/null http://images:80/avatar.png
    if ($LASTEXITCODE -ne 0) { throw "web ne dostuchalsya do images po DNS" }
}

Invoke-Check "Konteyner web resolvit DNS-imya styles" {
    docker exec lab7-web wget -q -O /dev/null http://styles:80/style.css
    if ($LASTEXITCODE -ne 0) { throw "web ne dostuchalsya do styles po DNS" }
}

Invoke-Check "Vnutrennie porty images ne opublikovany na host" {
    $inspect = docker inspect lab7-images --format "{{json .NetworkSettings.Ports}}"
    if ($inspect -match "HostPort") { throw "U images est opublikovannyy port: $inspect" }
}

Invoke-Check "Vnutrennie porty styles ne opublikovany na host" {
    $inspect = docker inspect lab7-styles --format "{{json .NetworkSettings.Ports}}"
    if ($inspect -match "HostPort") { throw "U styles est opublikovannyy port: $inspect" }
}

Invoke-Check "Vse tri konteynera v seti lab7-net" {
    $webNet = docker inspect lab7-web --format "{{range `$k, `$v := .NetworkSettings.Networks}}{{`$k}}{{end}}"
    $imgNet = docker inspect lab7-images --format "{{range `$k, `$v := .NetworkSettings.Networks}}{{`$k}}{{end}}"
    $cssNet = docker inspect lab7-styles --format "{{range `$k, `$v := .NetworkSettings.Networks}}{{`$k}}{{end}}"
    if ($webNet -ne "lab7-net" -or $imgNet -ne "lab7-net" -or $cssNet -ne "lab7-net") {
        throw "Seti: web=$webNet images=$imgNet styles=$cssNet"
    }
}

$reportDir = Join-Path $ProjectRoot "results"
New-Item -ItemType Directory -Force -Path $reportDir | Out-Null
$reportPath = Join-Path $reportDir "test_report.json"
$script:Results | ConvertTo-Json | Set-Content -Path $reportPath -Encoding UTF8

Write-Host ""
Write-Host "[test] Uspeshno: $Passed  Oshibok: $Failed" -ForegroundColor $(if ($Failed -eq 0) { "Green" } else { "Yellow" })
Write-Host "[test] Otchet: $reportPath"
if ($Failed -gt 0) { exit 1 }
exit 0
""")

save("collect_results.ps1", r"""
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
""")

print("done")

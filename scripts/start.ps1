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

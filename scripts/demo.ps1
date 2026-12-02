# Последовательная демонстрация остановки и восстановления контейнеров.
# Перед запуском браузера отключите кэш (DevTools -> Network -> Disable cache).
# Запуск:  powershell -ExecutionPolicy Bypass -File .\scripts\demo.ps1

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

$ProjectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $ProjectRoot

function Get-Status([string]$Url) {
    try {
        $r = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 4
        return "$($r.StatusCode)"
    } catch {
        $resp = $_.Exception.Response
        if ($resp -and $resp.StatusCode) {
            return ([int]$resp.StatusCode).ToString()
        }
        return "ERROR"
    }
}

function Show-State([string]$Title) {
    Write-Host ""
    Write-Host "=== $Title ===" -ForegroundColor Cyan
    Write-Host ("HTML   /                 : {0}" -f (Get-Status "http://127.0.0.1:8080/"))
    Write-Host ("CSS    /styles/style.css : {0}" -f (Get-Status "http://127.0.0.1:8080/styles/style.css"))
    Write-Host ("IMG    /images/avatar.png: {0}" -f (Get-Status "http://127.0.0.1:8080/images/avatar.png"))
}

try {
    Write-Host "[demo] Эксперимент 1. Все контейнеры работают." -ForegroundColor Green
    docker compose up -d
    Start-Sleep -Seconds 3
    Show-State "все сервисы запущены"

    Write-Host ""
    Write-Host "[demo] Эксперимент 2. Остановка styles. HTML доступен, CSS нет." -ForegroundColor Yellow
    docker compose stop styles
    Start-Sleep -Seconds 2
    Show-State "styles остановлен"
    Write-Host "Откройте http://127.0.0.1:8080 в браузере с отключенным кэшем."
    Write-Host "[demo] Восстановление styles..."
    docker compose start styles
    Start-Sleep -Seconds 4
    Show-State "styles восстановлен"

    Write-Host ""
    Write-Host "[demo] Эксперимент 3. Остановка images. HTML и CSS доступны, изображения нет." -ForegroundColor Yellow
    docker compose stop images
    Start-Sleep -Seconds 2
    Show-State "images остановлен"
    Write-Host "[demo] Восстановление images..."
    docker compose start images
    Start-Sleep -Seconds 4
    Show-State "images восстановлен"

    Write-Host ""
    Write-Host "[demo] Эксперимент 4. Изоляция файловой системы." -ForegroundColor Yellow
    docker exec lab7-web sh -c "echo isolated-web > /tmp/only-in-web.txt"
    Write-Host "Файл создан в web: /tmp/only-in-web.txt"
    docker exec lab7-web cat /tmp/only-in-web.txt
    Write-Host "Проверка того же пути в images:"
    docker exec lab7-images sh -c "if [ -f /tmp/only-in-web.txt ]; then echo FOUND; else echo NOT_FOUND; fi"

    Write-Host ""
    Write-Host "[demo] Эксперимент 5. Docker Volume. Контейнер удаляется, том сохраняется." -ForegroundColor Yellow
    docker exec lab7-images sh -c 'echo persist-$(date -u +%H:%M:%S) >> /usr/share/nginx/html/persistent/volume-demo.txt'
    Write-Host "Содержимое тома до recreate:"
    docker exec lab7-images cat /usr/share/nginx/html/persistent/volume-demo.txt
    docker compose up -d --force-recreate --no-deps images
    Start-Sleep -Seconds 3
    Write-Host "Содержимое тома после recreate контейнера images:"
    docker exec lab7-images cat /usr/share/nginx/html/persistent/volume-demo.txt

    Write-Host ""
    Write-Host "[demo] Эксперимент 6. pause / unpause / stop / start." -ForegroundColor Yellow
    docker pause lab7-styles
    Write-Host "styles на паузе, CSS-запрос:"
    Write-Host (Get-Status "http://127.0.0.1:8080/styles/style.css")
    docker unpause lab7-styles
    Start-Sleep -Seconds 1
    Write-Host "styles снят с паузы, CSS-запрос:"
    Write-Host (Get-Status "http://127.0.0.1:8080/styles/style.css")
    docker stop lab7-styles
    docker start lab7-styles
    Start-Sleep -Seconds 3
    Show-State "нормальное состояние восстановлено"

    Write-Host ""
    Write-Host "[demo] Готово. Сайт: http://127.0.0.1:8080" -ForegroundColor Green
} catch {
    Write-Host "[oshibka] $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Vosstanavlivayu servisy..."
    docker compose up -d
    exit 1
}

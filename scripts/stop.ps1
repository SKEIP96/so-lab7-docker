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

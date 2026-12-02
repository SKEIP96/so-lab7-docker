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

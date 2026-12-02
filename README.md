# Лабораторная работа №7 — Создание контейнеров. Виртуализация в Docker

Universitatea Tehnică a Moldovei (UTM), FCIM. Дисциплина: операционные системы.

**Вариант:** сложный. Одностраничный CV-сайт из трёх контейнеров Nginx плюс отдельный контейнер лабораторной 1.

## Быстрый запуск

Требуется Docker Desktop с Linux-контейнерами (WSL2) и PowerShell.

```powershell
cd Lab7_Docker
powershell -ExecutionPolicy Bypass -File .\scripts\start.ps1
```

Сайт: [http://127.0.0.1:8080](http://127.0.0.1:8080)

Остановка без удаления тома:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\stop.ps1
```

## Что запускается

| Контейнер | Образ | Роль | Порт |
|-----------|-------|------|------|
| `lab7-web` | `lab7-web:1.0` | HTML и reverse proxy | `127.0.0.1:8080` |
| `lab7-images` | `lab7-images:1.0` | изображения и том | нет |
| `lab7-styles` | `lab7-styles:1.0` | CSS | нет |

Лабораторная 1 не входит в обычный `up`:

```powershell
docker compose --profile lab1 run --rm lab1
```

Исходная лабораторная 1 — JavaFX GUI. В Linux-контейнере нет дисплея, поэтому запускается консольная демонстрация тех же таймеров. Подробности: `lab1/README.md`.

## Полезные команды

```powershell
docker compose ps
powershell -ExecutionPolicy Bypass -File .\scripts\test.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\demo.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\collect_results.ps1
```

Перед экспериментами 2 и 3 в браузере отключите кэш: F12 → Network → Disable cache.

## Структура

```text
Lab7_Docker/
├── docker-compose.yml
├── web/                 HTML + Nginx reverse proxy
├── images/              PNG и Docker Volume
├── styles/              style.css
├── lab1/                исходники лабораторной 1
├── scripts/             start, stop, test, demo, collect
├── docs/                схема, команды, защита
└── results/             фактические замеры после collect
```

## Репозиторий

GitHub: https://github.com/SKEIP96/so-lab7-docker

Docker Hub (образы `skeip96`):

- `skeip96/lab7-web:1.0`
- `skeip96/lab7-images:1.0`
- `skeip96/lab7-styles:1.0`
- `skeip96/lab7-lab1:1.0`

Теги `1.1` указывают на те же сборки.

## Использование ИИ

Работа собиралась с помощью ИИ-ассистента. Это нужно указать в отчёте. Студент обязан объяснить код на защите. См. `docs/ai_usage.md` и `docs/defense.md`.

## Материалы для отчёта

Итоговый университетский PDF сейчас не создаётся. Для отчёта понадобятся:

- схема `docs/architecture.svg`;
- исходный код сервисов;
- скриншоты из `docs/screenshots_guide.md`;
- таблицы `results/*.csv` и графики `results/graphs/`;
- вывод `scripts/test.ps1`;
- журналы `results/raw/`;
- чеклист `docs/requirements_checklist.md`.

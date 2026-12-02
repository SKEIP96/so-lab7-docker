# Фактические результаты

Эти файлы получены на Docker Desktop 4.75.0 / Engine 29.5.2. Поддельных замеров нет.

| Файл | Содержание |
|------|------------|
| `test_report.json` | 9 автоматических проверок |
| `demo_output.txt` | Эксперименты 1-6 |
| `stats.csv` | CPU, RAM, PID |
| `images.csv` | Размеры образов и теги 1.0/1.1 |
| `http_timings.csv` | Пять замеров HTML/CSS/картинки |
| `http_experiments.csv` | HTTP-коды при остановке сервисов |
| `startup_times.csv` | Время до healthy |
| `variant_comparison.csv` | Лёгкий/средний/сложный по измеренным частям |
| `summary.json` | Краткая сводка |
| `metrics.json` | Сырые данные collect |
| `graphs/*.svg` | Графики по CSV |
| `raw/` | Вывод docker version, inspect, logs, top, df |

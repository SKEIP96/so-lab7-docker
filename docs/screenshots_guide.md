# Какие скриншоты сделать вручную

Не создавайте поддельные снимки экрана. Делайте их на своей машине после запуска проекта.

Рекомендуется папка `results/screenshots/`.

## Обязательные кадры

1. **Версия Docker и информация о системе.**  
   PowerShell: `docker --version`, `docker version`, `docker info`.

2. **Структура проекта.**  
   Проводник или `tree /F Lab7_Docker`.

3. **Dockerfile каждого сервиса.**  
   Открытые файлы `web/Dockerfile`, `images/Dockerfile`, `styles/Dockerfile`, `lab1/Dockerfile`.

4. **Docker Compose.**  
   Открытый `docker-compose.yml`.

5. **Процесс сборки образов.**  
   Вывод `docker compose build` или `.\scripts\start.ps1`.

6. **Список запущенных контейнеров.**  
   `docker compose ps` и `docker ps -a --filter name=lab7`.

7. **Сайт в браузере.**  
   `http://127.0.0.1:8080` при работающих трёх контейнерах.

8. **Сайт при остановленном CSS.**  
   `docker compose stop styles`, затем обновить страницу с отключённым кэшем. HTML есть, оформления нет.

9. **Сайт при остановленном контейнере изображений.**  
   `docker compose start styles`, `docker compose stop images`. Текст и стили есть, картинки сломаны.

10. **Восстановление работы сайта.**  
    `docker compose start images` и нормальная страница.

11. **Список Docker-образов.**  
    `docker images --filter reference=lab7-*`.

12. **Информация о сети.**  
    `docker network ls` и `docker network inspect lab7-net`.

13. **Информация о томе.**  
    `docker volume ls` и `docker volume inspect lab7-images-data`.

14. **Проверка сохранения данных.**  
    Файл в томе до и после `docker compose up -d --force-recreate --no-deps images`. Не использовать `down -v`.

15. **Docker Stats.**  
    `docker stats --no-stream lab7-web lab7-images lab7-styles`.

16. **Выполнение первой лабораторной в контейнере.**  
    `docker compose --profile lab1 run --rm lab1`.

17. **Результаты автоматического тестирования.**  
    Вывод `.\scripts\test.ps1`.

## Как отключить кэш в браузере

Chrome / Edge: F12 → Network → Disable cache. Не закрывайте DevTools, пока обновляете страницу в экспериментах 2 и 3.

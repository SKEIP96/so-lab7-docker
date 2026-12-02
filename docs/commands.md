# Команды Docker в этом проекте

Все примеры рассчитаны на каталог `Lab7_Docker`. Чужие контейнеры, образы и тома не удаляются.

## docker --version

Назначение: короткая версия клиента.

Пример: `docker --version`

Как читать: строка вида `Docker version 29.x`. Нужна для скриншота «версия Docker».

## docker version

Назначение: версии клиента и сервера (Engine).

Пример: `docker version`

Как читать: блоки `Client` и `Server`. Если Server недоступен, Docker Desktop не запущен.

## docker info

Назначение: сводка по движку: ОС, драйвер хранения, число контейнеров.

Пример: `docker info`

Как читать: `OSType: linux` означает Linux-контейнеры через WSL2. `Docker Root Dir` — где лежат образы и тома.

## docker pull nginx:alpine

Назначение: скачать официальный образ.

Пример: `docker pull nginx:alpine`

Как читать: слои загружаются с Docker Hub. В проекте веб-сервисы используют более конкретный тег `nginx:1.27.4-alpine`.

## docker compose config

Назначение: проверить YAML и показать итоговую конфигурацию.

Пример: `docker compose config`

Как читать: если файл невалиден, команда завершится ошибкой. Иначе будет развёрнутый compose.

## docker compose build

Назначение: собрать образы `lab7-web:1.0`, `lab7-images:1.0`, `lab7-styles:1.0`.

Пример: `docker compose build`

Как читать: каждый шаг Dockerfile — слой. Повторная сборка без изменений берёт кэш.

## docker compose up -d

Назначение: создать сеть, том и запустить контейнеры в фоне.

Пример: `docker compose up -d`

Как читать: `Created` / `Started`. Сайт: `http://127.0.0.1:8080`.

## docker compose ps

Назначение: статус сервисов этого compose-проекта.

Пример: `docker compose ps`

Как читать: `running` и `healthy` — норма. `lab1` не виден без `--profile lab1`.

## docker ps -a

Назначение: все контейнеры, включая остановленные.

Пример: `docker ps -a --filter name=lab7`

Как читать: фильтр `lab7`, чтобы не смешивать с чужими контейнерами.

## docker images

Назначение: локальные образы.

Пример: `docker images --filter reference=lab7-*`

Как читать: колонки `REPOSITORY`, `TAG`, `SIZE`. Теги `1.0` и `1.1` — версии своих образов.

## docker inspect

Назначение: полный JSON о контейнере, образе, сети или томе.

Примеры:

```powershell
docker inspect lab7-web
docker inspect lab7-web --format "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}"
docker inspect lab7-images --format "{{json .Mounts}}"
```

Как читать: IP, сеть, тома, healthcheck, ограничения памяти.

## docker logs

Назначение: стандартный вывод процесса контейнера.

Пример: `docker logs --tail 50 lab7-web`

Как читать: строки access-лога Nginx. 502/504 при остановленном `styles` или `images` — ожидаемый результат эксперимента.

## docker top

Назначение: процессы внутри контейнера.

Пример: `docker top lab7-web`

Как читать: master-процесс `nginx` и worker. Это не процессы хоста Windows.

## docker stats --no-stream

Назначение: один снимок CPU, RAM и PID.

Пример: `docker stats --no-stream lab7-web lab7-images lab7-styles`

Как читать: Alpine Nginx обычно занимает мало памяти. `--no-stream` не крутит таблицу бесконечно.

## docker network ls / inspect

Назначение: список сетей и детали `lab7-net`.

```powershell
docker network ls
docker network inspect lab7-net
```

Как читать: `Driver: bridge`, контейнеры в `Containers`, DNS-имена совпадают с именами сервисов.

## docker volume ls / inspect

```powershell
docker volume ls --filter name=lab7
docker volume inspect lab7-images-data
```

Как читать: `Mountpoint` — где том лежит на стороне Docker. Данные переживают `docker compose down` без `-v`.

## docker exec

Назначение: команда в уже запущенном контейнере.

```powershell
docker exec lab7-web wget -qO- http://images/avatar.png | Select-Object -First 1
docker exec lab7-images cat /usr/share/nginx/html/persistent/volume-demo.txt
```

Как читать: успешный wget из `web` в `images` доказывает DNS внутри сети.

## docker stop / start / pause / unpause

- `stop` — корректная остановка процесса (SIGTERM).
- `start` — запуск уже созданного контейнера.
- `pause` — заморозка процессов через cgroups freezer.
- `unpause` — снятие паузы.

Примеры есть в `scripts/demo.ps1`. После опытов проект возвращается в рабочее состояние.

## docker rm

Назначение: удалить остановленный контейнер. Образ и том не трогает.

Пример безопасного теста:

```powershell
docker run --name lab7-rm-demo nginx:1.27.4-alpine
docker stop lab7-rm-demo
docker rm lab7-rm-demo
```

Не вызывайте `docker rm -f` для чужих контейнеров.

## docker compose down

Назначение: остановить и удалить контейнеры и сеть проекта. Тома по умолчанию остаются.

Пример: `docker compose down`

Не использовать `docker compose down -v` в эксперименте с томом.

## docker build, docker run, docker commit

Отдельный учебный контейнер, не сайт:

```powershell
docker pull alpine:3.20
docker build -t lab7-web:1.0 ./web
docker run --name lab7-commit-demo alpine:3.20 sh -c "echo lab7-demo > /tmp/demo.txt"
docker commit lab7-commit-demo lab7-commit-demo:1.0
docker run --rm lab7-commit-demo:1.0 cat /tmp/demo.txt
docker rm lab7-commit-demo
docker rmi lab7-commit-demo:1.0
```

`build` собирает образ из Dockerfile. `run` создаёт контейнер. `commit` снимает новый образ с уже изменённого контейнера. Для проекта правильнее Dockerfile, а не commit.

## Версии 1.0 и 1.1 и Docker Hub

```powershell
docker tag lab7-web:1.0 lab7-web:1.1
docker tag lab7-images:1.0 lab7-images:1.1
docker tag lab7-styles:1.0 lab7-styles:1.1
docker history lab7-web:1.0
```

Подготовка к публикации (логин и push выполняются только студентом):

```powershell
docker login
docker tag lab7-web:1.0 <dockerhub-user>/lab7-web:1.0
docker push <dockerhub-user>/lab7-web:1.0
```

Если `docker login` не выполнен, публикация не производилась. Учётные данные запрашивать нельзя.

Локальный реестр:

```powershell
docker compose --profile registry up -d registry
docker tag lab7-web:1.0 localhost:5000/lab7-web:1.0
docker push localhost:5000/lab7-web:1.0
```

## Лабораторная 1

```powershell
docker compose --profile lab1 run --rm lab1
```

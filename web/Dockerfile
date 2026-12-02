# Контейнер web: HTML + reverse proxy. CSS и картинки сюда не копируются.
FROM nginx:1.27.4-alpine

LABEL org.opencontainers.image.title="lab7-web" \
      org.opencontainers.image.version="1.0" \
      org.opencontainers.image.description="CV HTML and Nginx reverse proxy"

# RUN выполняется на этапе сборки образа и создаёт слой.
# Здесь удаляем стандартную заглушку Nginx, чтобы в контейнере был только наш HTML.
RUN rm -rf /usr/share/nginx/html/*

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY index.html /usr/share/nginx/html/index.html

# EXPOSE документирует порт внутри контейнера. Это не публикация на хост.
# Публикация наружу задаётся в docker-compose.yml через ports.
EXPOSE 80

# CMD задаёт процесс, который запускается при старте контейнера.
# Exec-форма не вызывает shell и корректно принимает сигналы stop.
CMD ["nginx", "-g", "daemon off;"]

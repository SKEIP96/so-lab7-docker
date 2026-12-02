# Собственный образ контейнера стилей. HTML сюда не копируется.
FROM nginx:1.27.4-alpine

LABEL org.opencontainers.image.title="lab7-styles" \
      org.opencontainers.image.version="1.0" \
      org.opencontainers.image.description="CSS service for the CV site"

WORKDIR /usr/share/nginx/html

RUN rm -rf /usr/share/nginx/html/*

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY style.css /usr/share/nginx/html/style.css

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]

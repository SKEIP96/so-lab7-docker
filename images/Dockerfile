# Собственный образ контейнера изображений.
FROM nginx:1.27.4-alpine

LABEL org.opencontainers.image.title="lab7-images" \
      org.opencontainers.image.version="1.0" \
      org.opencontainers.image.description="Static images and Docker volume demo"

WORKDIR /usr/share/nginx/html

RUN rm -rf /usr/share/nginx/html/*

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY assets/ /usr/share/nginx/html/
COPY persistent/volume-demo.txt /usr/share/nginx/html/persistent/volume-demo.txt
COPY seed-and-run.sh /usr/local/bin/seed-and-run.sh

RUN chmod +x /usr/local/bin/seed-and-run.sh

EXPOSE 80

CMD ["/usr/local/bin/seed-and-run.sh"]

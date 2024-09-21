FROM alpine

RUN apk update && apk add nginx openssl uwsgi uwsgi-python3 py3-flask supervisor logrotate

# nginx configs
COPY docker_files/nginx.conf /etc/nginx/nginx.conf
COPY docker_files/main-grocery.conf /etc/nginx/conf.d/main-grocery.conf

# uwsgi config
COPY docker_files/uwsgi.ini /etc/uwsgi/uwsgi.ini

# supervisord config
COPY docker_files/super-nginx.ini /etc/supervisor.d/super-nginx.ini

CMD ["supervisord", "-c", "/etc/supervisord.conf" ]


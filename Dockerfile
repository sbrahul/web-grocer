FROM alpine:3.19.1

RUN apk update && apk add nginx openssl uwsgi uwsgi-python3 py3-flask supervisor logrotate rsyslog fail2ban openrc

RUN rc-update add rsyslog
RUN rc-update add fail2ban

# nginx configs
COPY docker_files/nginx.conf /etc/nginx/nginx.conf
COPY docker_files/main-grocery.conf /etc/nginx/conf.d/main-grocery.conf

# uwsgi config
COPY docker_files/uwsgi.ini /etc/uwsgi/uwsgi.ini

# supervisord config
COPY docker_files/super-nginx.ini /etc/supervisor.d/super-nginx.ini

# fail2ban files
COPY docker_files/fail2ban_filter_nginx.conf /etc/fail2ban/filter.d/nginx-grocer.conf
COPY docker_files/fail2ban_jail_nginx.conf /etc/fail2ban/jail.d/nginx-grocer.conf


CMD ["supervisord", "-c", "/etc/supervisord.conf" ]


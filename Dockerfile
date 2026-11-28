
FROM nginx@sha256:b3c656d55d7ad751196f21b7fd2e8d4da9cb430e32f646adcf92441b72f82b14

COPY index.html /usr/share/nginx/html/index.html
COPY health.json /usr/share/nginx/html/health.json
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

FROM postgres:16
COPY postgresql-16-rum.deb /tmp/rum.deb
RUN dpkg -i /tmp/rum.deb && rm /tmp/rum.deb
COPY schema.sql /docker-entrypoint-initdb.d/schema.sql

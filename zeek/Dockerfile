FROM zeek/zeek:latest

RUN apt-get update -y && \
    apt-get install -y nginx wget

RUN wget https://artifacts.elastic.co/downloads/beats/filebeat/filebeat-8.12.0-amd64.deb \
    && dpkg -i filebeat-8.12.0-amd64.deb \
    && rm filebeat-8.12.0-amd64.deb
# -----------------------------
# Zeek Workspace
# -----------------------------
RUN mkdir -p /opt/zeek/logs && mkdir -p /opt/zeek/config

# Add site-specific Zeek configuration
COPY zeek.local /usr/local/zeek/share/zeek/site/local.zeek

COPY filebeat.yml /etc/filebeat/filebeat.yml

# Entry script
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh


# filebeat

CMD service nginx start && \
    zeek -i eth0 & \
    filebeat -e
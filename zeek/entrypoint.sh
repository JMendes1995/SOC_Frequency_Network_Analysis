#!/bin/bash
set -e

# Default interface (override with environment variable: ZEEK_IFACE)
IFACE=${ZEEK_IFACE:-eth0}

echo "Starting Zeek on interface: $IFACE"
echo "Local nets configured: 10.10.0.0/16"
echo "Logs will be written to /opt/zeek/logs/current"

# Create log directory

# Start Zeek in live-capture mode

exec zeek -i $IFACE local
exec zeekctl deploy
exec service nginx start
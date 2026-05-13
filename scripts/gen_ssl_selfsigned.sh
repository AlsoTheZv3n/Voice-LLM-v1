#!/bin/bash
# Phase 8.5 - Selbstsigniertes SSL-Zertifikat fuer lokales Testing.
# Fuer Production: Let's Encrypt via certbot verwenden (siehe README).
set -e

SSL_DIR="docker/nginx/ssl"
mkdir -p "$SSL_DIR"

if [ -f "$SSL_DIR/cert.pem" ] && [ -f "$SSL_DIR/key.pem" ]; then
    echo "==> Zertifikate existieren bereits in $SSL_DIR - nichts zu tun"
    exit 0
fi

CN="${1:-localhost}"
echo "==> Erzeuge self-signed Zertifikat fuer CN=$CN (gueltig 365 Tage)"
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
    -keyout "$SSL_DIR/key.pem" \
    -out    "$SSL_DIR/cert.pem" \
    -subj   "/CN=$CN"

chmod 600 "$SSL_DIR/key.pem"
echo "==> Fertig: $SSL_DIR/cert.pem + key.pem"

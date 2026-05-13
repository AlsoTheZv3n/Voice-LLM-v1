# Netzwerk Troubleshooting

## Kein Internetzugang

1. Ping auf das Gateway testen: `ping 192.168.1.1`
2. DNS pruefen: `nslookup google.com`
3. Netzwerkkarte deaktivieren und reaktivieren
4. Falls VPN aktiv ist, kurzfristig deaktivieren und neu testen

## DNS-Aufloesung schlaegt fehl

Wenn DNS keine Antworten liefert, hilft meistens:

- Alternativen DNS-Server pruefen: 8.8.8.8 (Google) oder 1.1.1.1 (Cloudflare)
- Windows: `ipconfig /flushdns` raeumt den DNS-Cache leer
- Linux: `systemctl restart systemd-resolved` startet den Resolver neu
- Hosts-Datei pruefen: ueberschreibt sie eventuell eine Domain?

## Slow Network / hohe Latenz

- Ping-Test mit `-t` (Windows) oder ohne Count (Linux) zur Beobachtung
- `tracert google.com` zeigt den Pfad und Latenz pro Hop
- Falls einzelne Hops > 200 ms zeigen, ist der Provider involviert
- Bei WLAN: Signalstaerke pruefen, ggf. Kanal wechseln

## Port ist blockiert

- Telnet/PowerShell Test: `Test-NetConnection -ComputerName host -Port 443`
- Firewall pruefen (Windows Defender, iptables, ufw)
- Falls Server-seitig: dort das Listen-Verhalten pruefen

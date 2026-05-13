# Haeufige Fehler und schnelle Loesungen

## Festplatte fast voll

Erstmal Ursache pruefen:

- Windows: `Get-ChildItem -Path C:\ -Recurse -ErrorAction SilentlyContinue | Sort-Object Length -Descending | Select -First 20`
- Linux: `du -h --max-depth=1 / | sort -h | tail -20`

Schnelle Aufraeumaktionen:

- Temp-Verzeichnisse: `%TEMP%`, `/tmp`, `/var/cache`
- Logs alter Services: `journalctl --vacuum-time=7d`
- Docker: `docker system prune -a -f` raeumt unbenutzte Images/Container weg
- Windows Update Cache: `C:\Windows\SoftwareDistribution`

## RAM-Auslastung ueber 90%

- Top 10 Prozesse mit `Get-Process | Sort-Object WorkingSet -Descending | Select -First 10` (Windows)
- Oder `ps aux --sort=-%mem | head -10` (Linux)
- Memory-Leaks identifizieren: wachsen Prozesse stetig? Restart hilft kurzfristig
- Bei reproduzierbaren Leaks: Bug-Report an den Hersteller, Dump erzeugen

## CPU 100% durch einzelnen Prozess

- `Get-Process | Sort-Object CPU -Descending | Select -First 5`
- `top -o %CPU` auf Linux
- Falls runaway: Prozess identifizieren, Owner kontaktieren, ggf. `Stop-Process -Id <PID>`
- Nach Stop: Logs des betroffenen Diensts pruefen, was der Loop ausgeloest hat

## SSH-Verbindung wird abgelehnt

- Port erreichbar? `Test-NetConnection -ComputerName host -Port 22`
- DNS richtig? Mit IP statt Hostname testen
- Firewall am Ziel: `iptables -L INPUT -n | grep 22`
- sshd-Service laeuft? `systemctl status sshd`
- Logins werden in `/var/log/auth.log` oder `journalctl -u sshd` protokolliert

## Backup-Dienst laeuft nicht

- Status: `Get-Service -Name <BackupServiceName>` bzw. `systemctl status <name>`
- Letzten Backup-Lauf im Log nachvollziehen
- Speicherort erreichbar (Netzlaufwerk, S3-Bucket, lokales Volume)?
- Bei wiederholtem Fail: Verbindung zum Backup-Ziel testen, Credentials pruefen

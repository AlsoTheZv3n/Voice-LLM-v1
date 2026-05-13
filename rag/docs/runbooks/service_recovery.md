# Service Recovery

## Windows-Dienst startet nicht

1. Status pruefen: `Get-Service -Name <ServiceName>`
2. Event Viewer oeffnen, nach Errors im Bereich Service Control Manager suchen
3. Dependencies pruefen: `Get-Service -Name <ServiceName> -RequiredServices`
4. Manuell starten: `Start-Service -Name <ServiceName>`
5. Falls Konfiguration kaputt: Dienst zuruecksetzen oder neu installieren

## Linux systemd-Service crasht beim Start

- Status mit Details: `systemctl status <service> -l`
- Logs der letzten Stunde: `journalctl -u <service> --since "1 hour ago"`
- Unit-Datei pruefen: `systemctl cat <service>`
- Bei Permission-Problemen: User/Group der Unit ueberpruefen
- Neustart: `systemctl restart <service>`

## Service haengt bei Stop

- Hard-Kill ueber PID: PID aus `systemctl show -p MainPID <service>` holen, dann `kill -9 PID`
- Windows: `Stop-Service -Force -Name <ServiceName>`
- Anschliessend Status pruefen und Service-Cleanup-Logs lesen

## Service kommt nach Reboot nicht hoch

- Auto-Start pruefen: `Get-Service <Name> | Select StartType` bzw. `systemctl is-enabled <name>`
- Bei Linux: `systemctl enable <name>` aktiviert den Auto-Start dauerhaft
- Bei Windows: `Set-Service -Name <name> -StartupType Automatic`

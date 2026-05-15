<# Configure NTP to use pfSense NTP server (192.168.10.1)
   Exécuter en tant qu'administrateur PowerShell #>

Write-Host "Configuration NTP: utilisation de 192.168.10.1"

w32tm /config /manualpeerlist:"192.168.10.1" /syncfromflags:manual /reliable:no /update
if ($LASTEXITCODE -ne 0) { Write-Warning "Échec de la configuration w32tm" }

Write-Host "Redémarrage du service w32time"
net stop w32time
net start w32time

Write-Host "Forcer la resynchronisation"
w32tm /resync

Write-Host "État NTP actuel :"
w32tm /query /status

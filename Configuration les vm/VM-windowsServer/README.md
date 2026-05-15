# Configuration Windows Server — NTP, logs vers Elasticsearch, et AD

Ce guide explique comment :
- Synchroniser l'heure de la VM Windows Server avec le NTP de pfSense (192.168.10.1).
- Installer un agent Elastic pour envoyer les logs Windows vers Elasticsearch (Ubuntu).
- Optionnel : promouvoir le serveur en contrôleur de domaine pour centraliser davantage les logs.

Remplacez les adresses IP et identifiants par celles de votre réseau.

Pré-requis
- Accès administrateur sur la VM Windows Server (PowerShell en mode Administrateur).
- pfSense NTP : 192.168.10.1 (exemple).
- Elasticsearch accessible depuis la VM (ex : http://192.168.10.X:9200).

1) Synchroniser l'heure (NTP)
Utilisez les commandes suivantes dans une session PowerShell élevée :

```
w32tm /config /manualpeerlist:"192.168.10.1" /syncfromflags:manual /reliable:no /update
net stop w32time
net start w32time
w32tm /resync
w32tm /query /status
```

Vous pouvez automatiser en exécutant le script : [configure_ntp.ps1](configure_ntp.ps1).


2) (Optionnel) Promouvoir en contrôleur de domaine (AD DS)
Installez le rôle AD et créez une forêt/domain :

```
Install-WindowsFeature AD-Domain-Services -IncludeManagementTools
Import-Module ADDSDeployment
$securePwd = Read-Host "Entrez le mot de passe DSRM" -AsSecureString
Install-ADDSForest -DomainName "lab.local" -SafeModeAdministratorPassword $securePwd -InstallDns:$true -Force
```


3) Vérifications et dépannage
- Vérifier l'état NTP : `w32tm /query /status`
- Tester la connectivité Elasticsearch :
  - PowerShell : `Invoke-RestMethod -Uri http://192.168.10.X:9200/` (remplacez l'IP)
  - Test de port : `Test-NetConnection -ComputerName 192.168.10.X -Port 9200`

Notes de sécurité
- N'envoyez pas de mots de passe en clair dans les fichiers. Utilisez la sécurité native d'Elasticsearch (TLS + auth) ou agents avec tokens.
- Si vous utilisez Fleet/Elastic Agent, vous devrez configurer un Fleet Server et un token d'enrôlement ; cette procédure est différente.


<# Installer AD DS et promouvoir le serveur en contrôleur de domaine
   Exécuter en Administrateur. Le script demandera le mot de passe DSRM. #>

Write-Host "Installation du rôle AD-Domain-Services"
Install-WindowsFeature AD-Domain-Services -IncludeManagementTools

Import-Module ADDSDeployment

$dsrm = Read-Host "Entrez le mot de passe DSRM (SafeMode)" -AsSecureString

Write-Host "Début de l'installation de la forêt 'lab.local' (modifiez le domaine si nécessaire)"
Install-ADDSForest -DomainName "lab.local" -SafeModeAdministratorPassword $dsrm -InstallDns:$true -Force

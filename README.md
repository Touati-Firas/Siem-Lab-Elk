# SIEM Lab - Documentation du projet

Ce dépôt documente un laboratoire SIEM complet construit autour de pfSense, d'un serveur Ubuntu pour Elastic Stack, d'un serveur Windows, et d'une VM Kali pour les tests d'attaque.

Le projet couvre la collecte, la corrélation et la visualisation des journaux réseau et hôte, ainsi que la détection et l'alerting via Elastic Security.

## Objectif du lab

- Centraliser les journaux dans Elasticsearch et Kibana.
- Déployer Fleet et Elastic Agent pour la supervision des hôtes.
- Recevoir et analyser les alertes Suricata depuis pfSense.
- Générer des événements de sécurité contrôlés avec Kali.
- Synchroniser l'heure des machines pour garder des horodatages cohérents.

## Architecture

- pfSense : passerelle du réseau de laboratoire, IDS/IPS Suricata, serveur NTP.
- Ubuntu Server : Elasticsearch, Kibana, Fleet Server, `syslog-ng`, `chrony`.
- Windows Server : synchronisation NTP, Elastic Agent, option AD DS.
- Kali Linux : machine de test pour simuler la reconnaissance, l'exploitation et le mouvement latéral.

Le réseau du lab s'appuie sur le sous-réseau `192.168.10.0/24`.

## Contenu du dépôt

### Architecture globale

- [architecture/architecture-siem-complet.md](architecture/architecture-siem-complet.md)

### Configuration des VM

- [VM Ubuntu Server](Configuration%20les%20vm/VM-UbuntoServer/README.md)
- [VM Windows Server](Configuration%20les%20vm/VM-windowsServer/README.md)
- [VM Kali](Configuration%20les%20vm/VM-kali/README-kali-attack-lab.md)
- [VM pfSense](Configuration%20les%20vm/VM-Pfsense/VM-PfSense-Configuration.md)

## Fichiers clés

- [Configuration Elasticsearch](Configuration%20les%20vm/VM-UbuntoServer/elasticsearch.yml)
- [Configuration Kibana](Configuration%20les%20vm/VM-UbuntoServer/kibana.yml)
- [Règles Elastic Security](Configuration%20les%20vm/VM-UbuntoServer/elastic%20security%20rules.txt)
- [Script d'alerte email](Configuration%20les%20vm/VM-UbuntoServer/alert_mail.py)
- [Script NTP Windows](Configuration%20les%20vm/VM-windowsServer/configure_ntp.ps1)
- [Script de préparation AD](Configuration%20les%20vm/VM-windowsServer/create_ad_setup.ps1)
- [Commandes de test d'attaque Kali](Configuration%20les%20vm/VM-kali/commande-test-hack.txt)

## Ports et services importants

- Elasticsearch : `9200`
- Kibana : `5601`
- Fleet Server : `8220`
- syslog-ng : `514` ou ports dédiés selon la configuration du lab
- NTP : `123`

## Vérifications rapides

- Vérifier les services sur Ubuntu :
  - `sudo systemctl status elasticsearch`
  - `sudo systemctl status kibana`
  - `sudo systemctl status syslog-ng`
- Vérifier la synchronisation horaire :
  - pfSense et Ubuntu doivent pointer vers la même source NTP.
- Vérifier la collecte dans Kibana :
  - `Discover`, dashboards Suricata, Elastic Security et Fleet.

## Ce que documentent les dossiers

- `architecture/` : vue d'ensemble du lab, topologie et rôle de chaque machine.
- `Configuration les vm/VM-Pfsense/` : Suricata, syslog-ng et NTP sur pfSense.
- `Configuration les vm/VM-UbuntoServer/` : Elastic Stack, Fleet, Suricata, règles de sécurité et alertes mail.
- `Configuration les vm/VM-windowsServer/` : NTP, Elastic Agent et préparation Active Directory.
- `Configuration les vm/VM-kali/` : scénarios de tests offensifs pour générer des événements de détection.

## Notes

- Ce projet est destiné à un environnement de laboratoire autorisé.
- Les scripts et règles fournis doivent être adaptés à vos adresses IP, identifiants et services réels avant réutilisation.
- Les captures d'écran associées sont conservées dans chaque dossier `captures-*`.
# Architecture SIEM — Documentation complète

Fichier généré : `architecture-siem-complet.md`

Ce document synthétise l'architecture du laboratoire SIEM, enrichie par l'analyse des captures présentes dans ce dossier.

## 1 — Résumé rapide
- Réseau interne : 192.168.10.0/24 (SOC-LAN)
- pfSense : passerelle / pare-feu, Suricata (IDS/IPS), envoi des logs via syslog vers Ubuntu Server, NTP server
- Ubuntu Server : Elasticsearch (port 9200), Kibana (port 5601), syslog-ng (port 514), Fleet Server (port 8220), chrony (NTP)
- Windows Server : Elastic Agent (enrôlé vers Fleet / Elasticsearch)
- Kali : poste d'attaque interne (tests de reconnaissance, exploitation, movement latéral....)

## 2 — Topologie (capture)
![Topologie EVE-NG](captures-architecture/architecture-eveng.png)

L'image montre :
- `pfSense` avec WAN 192.168.100.57 et LAN 192.168.10.1/24.
- Trois hôtes sur `SOC-LAN` :
  - Linux gauche : 192.168.10.50
  - Windows Server : 192.168.10.54
  - Linux droite (Kali) : 192.168.10.51
- Connexions additionnelles vers le réseau Net (192.168.100.x) pour accès Internet / gestion.

## 3 — pfSense, Suricata et journalisation
![pfSense — Suricata / syslog-ng / NTP](captures-architecture/pfsense.png)

Analyse & recommandations :
- Suricata est déployé sur pfSense pour surveiller le LAN; configurer Suricata pour envoyer les alertes vers syslog local et/ou directement vers `syslog-ng`.
- pfSense envoie :
  - logs Suricata vers `syslog-ng` (Ubuntu)
  - logs système/pfSense vers `syslog-ng` (Ubuntu)
  - agit comme `NTP server` pour le LAN — s'assurer que le service NTP est accessible (UDP 123).
- Vérifier le protocole/port syslog (UDP 514 ou TCP 514) et autoriser ces flux côté firewall.

## 4 — Ubuntu Server (ELK, syslog-ng, chrony)
![Ubuntu Server — Elasticsearch, Kibana, syslog-ng, Fleet, chrony](captures-architecture/ubuntoserver.png)

Détails relevés :
- Elasticsearch écoute sur le port `9200` (indexation/recherche).
- Kibana accessible sur `5601` pour visualisation et dashboards.
- `syslog-ng` reçoit les logs sur `514` (configurer rétention, pipelines de parsing, labels sources).
- Fleet Server géré sur `8220` pour l'enrôlement d'Elastic Agent.
- `chrony` (NTP) doit synchroniser l'heure avec pfSense pour cohérence des horodatages.

Recommandations :
- Configurer des index templates et des pipelines d'ingestion (Ingest Node ou Logstash) pour parser les logs Suricata et Windows.
- Ajouter des dashboards Kibana pour Suricata (alertes réseau), logs Windows (Security, Sysmon si présent) et santé des agents.

## 5 — Windows Server et Elastic Agent
![Windows Server — Elastic Agent](captures-architecture/windows server.png)

Points clés :
- Elastic Agent est installé et enrôlé (Fleet). Vérifier que les politiques collectent les bons inputs : `windows` (eventlog), `filebeat` si besoin, `osquery`/`sysmon` selon le niveau de télémétrie.
- S'assurer que l'agent peut atteindre la Fleet Server/Elasticsearch (port 8220/9200 ou l'URL configurée).

## 6 — Scénarios d'attaque (Kali)
- Reconnaissance : `nmap`, `enum4linux`, découverte de services sur 192.168.10.0/24.
- Exploitation : utiliser vulnérabilités sur services exposés (test contrôlé).
- Mouvement latéral : simuler utilisation d'identifiants, accès distant, exfiltration de données.
- Objectif : générer des événements détectables par Suricata (réseau) et par Elastic Agent (hôte).

## 7 — Remarques opérationnelles et checklist
- [ ] Ouvrir/autoriser le port syslog (514) du pfSense vers Ubuntu.
- [ ] Vérifier que Suricata écrit les alertes dans un format parsable (eve.json si possible).
- [ ] Configurer `syslog-ng` pour router les messages Suricata vers Elasticsearch (via File -> Filebeat -> Elasticsearch ou via Logstash).
- [ ] Configurer les politiques Fleet pour collecter `windows` events et les métriques nécessaires.
- [ ] Synchronisation temporelle : vérifier `chrony` et `pfSense NTP`.
- [ ] Construire dashboards Kibana pour les cas d'usage (alertes IDS, authentifications suspectes, trafic anormal).


# VM pfSense — Configuration et explications

Ce document explique les étapes et configurations faites sur la VM pfSense (paquets, Suricata, syslog-ng, et NTP), basées sur les captures présentes dans `captures-pfsense/`.

## Fichiers - captures utilisées
- `captures-pfsense/install les package.png` — vue de la page « Installed Packages »
- `captures-pfsense/install suricata et syslog-ng dans package manager.png` — Suricata et syslog-ng installés
- `captures-pfsense/conf suricata.png` — configuration des interfaces Suricata
- `captures-pfsense/rules suricata.png` — règles activées (rulesets)
- `captures-pfsense/custom rules suricata.png` — règles personnalisées (custom.rules)
- `captures-pfsense/conf syslog-ng.png` — options générales de syslog-ng (port, interface)
- `captures-pfsense/conf syslog-ng1.png` — destination `d_elk` (IP et port vers serveur ELK)
- `captures-pfsense/conf syslog-ng2.png` — objet `log` reliant source -> destination
- `captures-pfsense/conf syslog-ng3.png` — source `s_suricata_file` (chemin vers eve.json)
- `captures-pfsense/conf syslog.png` — configuration de remote syslog (Remote Logging Options)
- `captures-pfsense/conf ntp server.png` — configuration NTP (serveur)

---

## Résumé des actions réalisées
1. Installation des paquets
   - Dans `System > Package Manager > Installed Packages` : installation de `suricata` (IDS/IPS) et `syslog-ng`.
   - Versions visibles : Suricata (ex. 7.0.8_8) et syslog-ng (ex. 1.16.2).

2. Activation et configuration de Suricata
   - Suricata activé sur l'interface LAN (vtnet1) en mode detection (blocking désactivé). Voir `conf suricata.png`.
   - Pattern Match en AUTO.
   - Les rulesets communautaires sont activés (ex. "Snort GPLv2 Community Rules", "Feodo Tracker", "ABUSE.ch SSL Blacklist"). Voir `rules suricata.png`.
   - Des règles personnalisées ont été ajoutées dans `custom.rules` pour détecter des bruteforce sur SSH et SMB. Exemple extrait :

```
alert tcp any any -> any 22 (msg:"Brute Force SSH Authentication"; flow:to_server; flags:S,12; threshold: type both, track by_src, count 5, seconds 60;)
alert tcp any any -> any 445 (msg:"Brute Force SMB Authentication"; flow:to_server; threshold: type both, track by_src, count 5, seconds 60;)
```

   - But : ces règles utilisent un seuil (threshold) pour regrouper événements de « brute force » et réduire les faux positifs.

3. Configuration de syslog-ng (package)
   - `syslog-ng` activé et écoutant sur l'interface LAN (protocole par défaut UDP). Port par défaut dans la configuration du package : `5140` (voir `conf syslog-ng.png`).
   - Un objet destination `d_elk` est créé pour pointer vers le serveur ELK : IP `192.168.10.50` et port `5143` (transport `udp`) — voir `conf syslog-ng1.png`.
   - Un objet source `s_suricata_file` est configuré pour lire le fichier JSON d'alertes de Suricata :
     `/var/log/suricata/suricata_vtnet*/eve.json` (follow-freq, flags(no-parse)) — voir `conf syslog-ng3.png`.
   - Un objet `log` relie la source `s_suricata_file` à la destination `d_elk` : `source(s_suricata_file); destination(d_elk);` (voir `conf syslog-ng2.png`).

4. Configuration du remote syslog système (pfSense > Status/System Logs > Settings)
   - L'option "Send log messages to remote syslog server" est activée.
   - Remote log servers renseigné : `192.168.10.50:9001` (cf. `conf syslog.png`).
   - Contenu envoyé : `System Events`, `Firewall Events`, `DNS Events`, `VPN Events`, `Network Time Protocol Events`, etc.

   Remarque : il y a deux mécanismes de forwarding visibles :
   - le forwarding via le package `syslog-ng` (destination `d_elk` sur port 5143)
   - le forwarding via la configuration système de pfSense (Remote Logging) vers `192.168.10.50:9001`.

   Recommandation : harmoniser le canal de transport (IP et port) pour éviter la duplication ou la perte de logs. Choisir un seul mécanisme ou documenter clairement les deux usages (ex. syslog système pour logs pfSense, syslog-ng pour Suricata/eve.json).

5. Configuration NTP
   - pfSense configuré comme serveur NTP pour le LAN (capture `conf ntp server.png`).
   - Vérifier que tous les hôtes (Ubuntu, Windows, etc.) pointent vers pfSense pour l'heure afin d'assurer des horodatages cohérents pour la corrélation.

---

## Fichiers de configuration / extraits utiles
- Exemple d'entrée `d_elk` (syslog-ng destination) :

```
network(
  "192.168.10.50"
  port(5143)
  transport("udp")
);
```

- Exemple d'objet source (lecture des alerts Suricata) :

```
file("/var/log/suricata/suricata_vtnet156346/eve.json"
     follow-freq(1)
     flags(no-parse)
);
```

- Exemple de configuration de `log` :

```
source(s_suricata_file);
destination(d_elk);
```

---

## Vérifications et recommandations
- S'assurer que le port choisi (UDP/TCP) est autorisé sur le pare-feu pfSense et que le serveur ELK accepte ce protocole/port.
- Valider l'encoding et le parsing JSON d'`eve.json` côté `syslog-ng` ou côté ELK (Filebeat / Logstash) pour éviter des événements mal parsés.
- Considérer l'utilisation de TLS pour syslog si des logs sensibles sont présents entre pfSense et le serveur ELK.
- Documenter clairement l'usage de :
  - `pfSense Remote Logging` pour logs système
  - `syslog-ng` pour logs applicatifs/Suricata (eve.json)

---

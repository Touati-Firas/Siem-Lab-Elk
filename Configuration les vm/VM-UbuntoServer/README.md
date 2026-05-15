# Documentation du SIEM (VM Ubuntu Server)

Ce document décrit les actions réalisées pour mettre en place le SIEM sur la VM Ubuntu Server. Les captures d'écran sont dans le dossier `captures-ubuntoServer`.

**Contexte**:
- **But**: Déployer Elasticsearch / Kibana, Fleet, Elastic Agent et intégrer les logs Suricata via `syslog-ng`.
- **Captures**: voir le dossier [captures-ubuntoServer](captures-ubuntoServer).

**Installation Elasticsearch & Kibana**:
- **Action**: Installation d'Elasticsearch puis de Kibana.
- **Preuves**: [captures-ubuntoServer/install-elastic.png](captures-ubuntoServer/install-elastic.png), [captures-ubuntoServer/installer-kibana.png](captures-ubuntoServer/installer-kibana.png).
- **Fichiers modifiés**: [elasticsearch.yml](elasticsearch.yml), [kibana.yml](kibana.yml).

**Certificats TLS**:
- **Action**: Génération des certificats pour sécuriser les communications (Elasticsearch <-> Kibana <-> Fleet).
- **Preuve**: [captures-ubuntoServer/commande-reglage-certificat.png](captures-ubuntoServer/commande-reglage-certificat.png).

**Fleet Server**:
- **Action**: Accès à Kibana et ajout / installation de Fleet Server.
- **Preuves**: [captures-ubuntoServer/ajouter-fleet-server.png](captures-ubuntoServer/ajouter-fleet-server.png), [captures-ubuntoServer/commande-installation-fleet-server.png](captures-ubuntoServer/commande%20installation-fleet-server.png), [captures-ubuntoServer/installation-fleet-server.png](captures-ubuntoServer/installation-fleet-server.png).
- **Configuration**: Création et application des policies Fleet (voir captures ci-dessous).

**Policies et agents**:
- **Policies**: [captures-ubuntoServer/policy-fleet-server.png](captures-ubuntoServer/policy-fleet-server.png), [captures-ubuntoServer/policy-windows-server.png](captures-ubuntoServer/policy-windows-server.png).
- **Installation Elastic Agent (Windows)**: [captures-ubuntoServer/instalation-elastic-agent.png](captures-ubuntoServer/instalation-elastic-agent.png).

**Syslog-ng & Suricata**:
- **Action**: Installation et configuration de `syslog-ng` pour recevoir les logs Suricata (fichier JSON : `/var/log/eve.json`).
- **Preuves**: [captures-ubuntoServer/conf-syslog-ng.png](captures-ubuntoServer/conf%20syslog-ng.png), [captures-ubuntoServer/eveJson.png](captures-ubuntoServer/eveJson.png).

**Vérification des logs dans Fleet / Kibana**:
- **Action**: Vérification que les logs atteignent Fleet et sont indexés.
- **Preuves**: [captures-ubuntoServer/fleet-apres-la-conf.png](captures-ubuntoServer/fleet-apres-la-conf.png).

**Dashboards & Discover**:
- **Action**: Import / utilisation d'intégrations et dashboards (ex. Suricata).
- **Preuves**: [captures-ubuntoServer/dashboards.png](captures-ubuntoServer/dashboards.png), [captures-ubuntoServer/exemple-dashboard-suricata-kibana.png](captures-ubuntoServer/exemple-dashboard-suricata-kibana.png), [captures-ubuntoServer/discover-kibana.png](captures-ubuntoServer/discover-kibana.png).

**Règles Elastic Security & alertes**:
- **Action**: Ajout de règles de sécurité (fichier de règles fourni) et validation des alertes.
- **Fichier règles**: [elastic security rules.txt](elastic%20security%20rules.txt)
- **Preuves**: [captures-ubuntoServer/rules-elastic-sec.png](captures-ubuntoServer/rules-elastic-sec.png), [captures-ubuntoServer/Alert-dahsboard-elastic-sec.png](captures-ubuntoServer/Alert-dahsboard-elastic-sec.png).

**Notifications par email**:
- **Action**: Script Python pour envoyer les alertes `high` et `critical` par email.
- **Script**: [alert_mail.py](alert_mail.py)
- **Remarque**: Vérifier la configuration SMTP dans le script avant usage.

**DNS local (/etc/hosts)**:
- **Action**: Modification de `/etc/hosts` pour résoudre les noms internes utilisés par Kibana / Fleet.
- **Preuve**: [captures-ubuntoServer/reglage-dns.png](captures-ubuntoServer/reglage-dns.png).

**Synchronisation NTP (Chrony)**:
- **Action**: Ajout de `server 192.168.10.1 iburst prefer` dans `/etc/chrony/chrony.conf` pour synchroniser l'heure avec le serveur NTP.

**Conseils d'utilisation / vérifications rapides**:
- **Vérifier les services**:
  - `sudo systemctl status elasticsearch`
  - `sudo systemctl status kibana`
  - `sudo systemctl status syslog-ng`
- **Vérifier les indices dans Kibana**: Utiliser `Discover` et les dashboards importés.
- **Tester l'envoi d'alerte**: générer un événement correspondant à une règle puis vérifier l'apparition dans Elastic Security et l'envoi par `alert_mail.py`.

**Fichiers importants**:
- [elasticsearch.yml](elasticsearch.yml)
- [kibana.yml](kibana.yml)
- [elastic security rules.txt](elastic%20security%20rules.txt)
- [alert_mail.py](alert_mail.py)
- Captures: [captures-ubuntoServer](captures-ubuntoServer)



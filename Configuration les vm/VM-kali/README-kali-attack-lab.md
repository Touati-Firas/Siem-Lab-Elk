# VM Kali - Usage dans le SIEM

Cette VM Kali Linux est reservee aux tests d'attaque dans le laboratoire SIEM.

Objectif:
- Generer des evenements de securite realistes.
- Verifier la detection, la correlation et les alertes du SIEM.
- Tester les regles, tableaux de bord et procedures de reponse.

Types d'actions presentes dans le fichier `commande-test-hack.txt`:
- Reconnaissance: scans Nmap pour identifier les services exposes.
- Brute force / password spraying: tentatives Hydra sur SSH et SMB.
- Execution PowerShell encodee: commande encodee pour simuler une execution suspecte.
- Exploitation SMB via Metasploit: ouverture d'une session Meterpreter sur une cible de test.
- Post-exploitation: chargement de Kiwi, DCSync, migration vers LSASS, collecte d'informations systeme et de domaine.
- Nettoyage: suppression d'un outil depose pour simuler une trace d'activite.

Important:
- Ces commandes ne doivent etre executees que dans un environnement autorise.
- Elles servent uniquement a produire des logs et des alertes pour l'analyse SIEM.
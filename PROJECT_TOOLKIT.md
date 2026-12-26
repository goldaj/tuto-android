# Contrôler le profil SDK et le lanceur du tutoriel Android

Base de comparaison sur `main` au commit `6641de7e2baa806b3e607fb0abbe7b0a1cad63c7`. Le 26 décembre 2026, capacité `android-source-qa` vérifiée sur Agent Toolkit 0.11.1 au commit `523e0e49f1f8b31658f267d4bbf9733318e4a02c`. Contrôle local facultatif avec Git et un clone privé autorisé. Aucun accès privé requis dans la CI publique.

## Reproduire depuis la racine

```powershell
$env:AGENT_TOOLKIT_DIR = 'D:\chemin\agent-toolkit'
$classes = Join-Path $env:TEMP 'todo-classes'
New-Item -ItemType Directory -Force -Path $classes
javac -encoding UTF-8 -d $classes app/src/main/java/com/example/myapplication/domain/*.java tests/TaskRulesTest.java
java -cp $classes TaskRulesTest
python -B tools/check_toolkit.py
```

Python 3.11+ pour le profil. Le contrôle charge le module au commit épinglé en mémoire. Les quatre marqueurs Gradle et les quatre déclarations du manifeste passent. Leur suppression à tour de rôle est détectée dans les huit cas. Une lecture XML indépendante vérifie l’activité exportée, MAIN et LAUNCHER. Les contrôles de fragments sont sensibles au format et n’évaluent ni les règles SQLite ni le manifeste fusionné.

Windows, Python 3.11.1 et JDK 17. Les huit règles Java passent avant et après. Le contrôle statique est complémentaire, aucun témoin historique équivalent au profil complet. La compilation et son artefact Debug restent vérifiés par les workflows Android de la PR. Aucun changement de SDK, du schéma ou des signatures. Aucun essai tactile. Pour le retour immédiat, omettre la dernière commande et garder les workflows existants.

## Maintenance

Le profil reste dans ce dépôt. Aucun changement de l’outil générique. Conserver les deux commandes, vérifier le catalogue, les tests et les écarts avant un changement de SHA. Aucune synchronisation automatique. La réversion de la PR retire uniquement le contrôle optionnel et sa documentation.

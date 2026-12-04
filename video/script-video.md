# Capsule vidéo — AïnSfax

Une capsule explicative narrée est fournie dans `output/video/ainsfax-explicatif.mp4`, avec le fichier de sous-titres `ainsfax-explicatif.srt`. Elle présente le sujet, les contrats, l’architecture, le CRUD et le lien avec RMI/CORBA. Les diapositives et les fichiers voix off sont conservés dans `video/slides/` et `video/narration/`.

La capsule est construite à partir des diapositives ; elle ne prétend pas montrer une exécution réelle de l’application. Toutes les données affichées sont synthétiques. Pour ajouter une démonstration en direct avant la remise, suivre le parcours ci-dessous et ne pas afficher de données personnelles.

## Trame pour ajouter une démonstration en direct

Les timecodes et le texte ci-dessous sont une trame pour enregistrer une session réelle. Le MP4 déjà fourni suit le texte plus court de `video/voix-off.txt` et ne montre pas le navigateur ni les appels exécutés.

| Temps | Image à enregistrer | Texte possible |
|---|---|---|
| 0:00–0:15 | Écran titre AïnSfax, puis hero de l’application | « AïnSfax est un prototype SOA qui rend visibles les signalements de fuites d’eau et aide à les prioriser. Les lieux et chiffres affichés ici sont fictifs, pour la démonstration. » |
| 0:15–0:35 | Faire défiler le tableau de bord et les indicateurs | « Le tableau de bord présente les dossiers, leur état, une estimation journalière et un score de priorité. Le score reste une heuristique pédagogique, pas une mesure officielle. » |
| 0:35–0:55 | Ouvrir le catalogue XML puis le XSD ; montrer `prioritaires=true` dans Postman | « Le catalogue des zones est modélisé en XML, contraint par un schéma XSD et validé au démarrage. Une requête XPath extrait les zones dont le score de risque pédagogique dépasse le seuil. » |
| 0:55–1:20 | Terminal SOAP, ouvrir `?wsdl`, appeler le POST SOAP valide puis le cas Fault | « Le service SOAP Jakarta XML Web Services publie son WSDL. JAXB sérialise la demande et le résultat. Une faute SOAP typée signale les valeurs hors limites. » |
| 1:20–1:55 | Montrer l’API REST, créer un signalement dans l’interface, puis le modifier et le faire progresser de statut | « Jersey expose les opérations REST en JSON. Hibernate et JPA sauvegardent les dossiers dans H2. À la création ou modification, la ressource REST consomme le proxy construit depuis le WSDL et enregistre le calcul du service SOAP. » |
| 1:55–2:20 | Montrer une erreur de validation puis la fiche d’architecture / rapport | « Les validations signalent les zones inconnues et les transitions de statut impossibles. L’interface affiche ces erreurs sans masquer le problème. La base peut être basculée vers MySQL avec le script SQL fourni. » |
| 2:20–2:40 | Écran final avec les trois blocs XML / SOAP / REST | « AïnSfax illustre l’interopérabilité par contrat, la séparation des responsabilités et un scénario d’orchestration simple entre REST, SOAP et persistance. » |

## Liste de plans de démonstration

1. Lancer séparément le serveur SOAP et Tomcat, puis ouvrir l’interface.
2. Présenter les indicateurs avec le badge « prototype pédagogique » visible.
3. Ouvrir `zones.xml`, `zones.xsd` et `/api/zones?prioritaires=true`.
4. Ouvrir le WSDL et faire un appel SoapUI/Postman positif, puis l’appel Fault négatif.
5. Créer un signalement via le formulaire, éditer sa description, changer son statut, puis supprimer un dossier temporaire.
6. Terminer sur le diagramme d’architecture et le dépôt local GitHub-ready.

**Avant l’enregistrement :** remettre la base H2 à zéro en arrêtant Tomcat puis en supprimant son fichier de données de démonstration ; vérifier que les trois enregistrements de départ sont synthétiques. Masquer les variables d’environnement et chemins personnels du terminal.

## Régénérer la capsule narrée

Sous Windows, installer les dépendances listées dans `video/requirements.txt`, puis exécuter depuis la racine du projet :

```powershell
python -m pip install -r video/requirements.txt
python scripts/create_explainer_video.py
```

Le script assemble les PNG des diapositives, les voix off WAV et une piste de sous-titres. Il ne lance pas les services Java.

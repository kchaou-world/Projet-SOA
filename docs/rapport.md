# AïnSfax — observatoire citoyen des fuites d’eau à Sfax

**Mini-projet — Architecture SOA et services web · LSI3 · 2026**  
**Auteur :** Mohamed Kchaou · **Établissement :** Université Virtuelle de Tunis

> Toutes les zones, populations, débits et interventions montrés dans ce prototype constituent un jeu de données pédagogique synthétique. Ils ne décrivent ni le réseau réel de Sfax ni des signalements vérifiés.

## 1. Sujet et valeur ajoutée

Une fuite d’eau peut rester peu visible jusqu’à ce qu’un agent la constate. AïnSfax propose une maquette de suivi : saisir un lieu, le type de fuite et quelques indicateurs ; obtenir une estimation de perte et un niveau de priorité ; conserver le dossier et suivre son statut. Le prototype n’ordonne aucune intervention réelle. Son intérêt est de rendre le parcours et les échanges entre services démontrables dans un sujet concret lié à la gestion de l’eau.

Le choix apporte une valeur pédagogique à trois niveaux : le catalogue XML donne un modèle territorial lisible ; le service SOAP concentre une règle métier réutilisable ; l’API REST sert l’interface web et les clients externes. Les contrats documentent les échanges et réduisent le couplage entre composants.

## 2. Architecture générale

```mermaid
flowchart LR
  C[Citoyen / navigateur<br/>HTML, CSS, JavaScript] -->|HTTP JSON| R[API REST Jersey<br/>Tomcat 10.1]
  R -->|JPA| P[(Hibernate ORM<br/>H2 par défaut / MySQL)]
  R -->|proxy JAX-WS créé depuis WSDL| S[Service SOAP Jakarta XML WS<br/>serveur séparé :9998]
  S -->|JAXB : score, niveau, conseil, fault| R
  R -->|XML| X[Catalogue des zones]
  V[JAXP Validator] -->|XSD| X
  Q[XPath] -->|sélection risqueBase ≥ 65| X
```

La séparation des couches est explicite : l’interface web ne connaît que les chemins REST ; la ressource REST transforme et valide les demandes ; la logique de calcul réside dans un service SOAP ; `LeakRepository` utilise l’EntityManager JPA pour les opérations relationnelles. La ressource orchestre le calcul distant avant d’enregistrer les résultats. Le catalogue statique décrit les zones et est validé au démarrage.

### Scénario d’un POST

1. Le navigateur envoie un JSON à `POST /api/leaks`.
2. Jersey désérialise le corps vers `LeakReportRequest` et délègue la validation au service métier.
3. Le service vérifie que la zone existe dans le catalogue XML et que les bornes sont respectées.
4. `PrioritySoapClient` lit le WSDL à `http://localhost:9998/soap/priority?wsdl`, crée un proxy via `Service.create(URL, QName)` puis appelle `assessLeak`.
5. Le serveur SOAP calcule score, niveau, volume journalier estimé et recommandation. JAXB lie les paramètres, la réponse et la faute SOAP.
6. `LeakRepository` persiste le dossier avec JPA/Hibernate. La réponse REST contient le DTO et le navigateur actualise le tableau.

Si SOAP est indisponible, l’API renvoie `503 SERVICE_SOAP_INDISPONIBLE` ; une entrée métier hors bornes produit une faute typée convertie en erreur JSON `422`.

## 3. Modèle XML, XSD et XPath

Le fichier `src/main/resources/catalogue/zones.xml` contient cinq zones de démonstration avec un code, un nom, une délégation, une population fictive et un score de risque de base. Le XSD impose l’ordre des éléments, les types numériques et un identifiant de zone unique. `ZoneCatalogService.validateCatalog()` construit un `Schema` par `SchemaFactory` puis valide le XML avec `Validator` avant de démarrer les services REST.

L’expression XPath utilisée pour l’extraction prioritaire est :

```xpath
/catalogue/zone[number(risqueBase) >= 65]
```

Elle alimente `GET /api/zones?prioritaires=true`. La lecture DOM désactive les DTD et les entités externes afin de ne traiter que le document local fourni avec l’application.

## 4. Service SOAP

Le service `PrioritySoapPort` expose l’opération `assessLeak` avec les annotations `@WebService`, `@WebMethod` et `@WebParam`. `PrioritySoapService` est publié séparément par `Endpoint.publish` sur `http://localhost:9998/soap/priority`. Metro génère le WSDL et les schémas consultables à l’adresse `?wsdl`. Le client utilise le WSDL pour créer un proxy Java dynamique. Le contrat évite au consommateur de dépendre de l’implémentation du calcul.

La réponse JAXB `PriorityAssessment` contient un score, un niveau, une estimation de litres par jour et un conseil. Pour les valeurs négatives ou supérieures aux maxima définis, `InvalidAssessmentException`, annotée `@WebFault`, transporte `PriorityFaultInfo` et le code `DONNEES_INVALIDES`.

La règle de priorité est volontairement transparente et pédagogique : débit normalisé × 40 points, population concernée normalisée × 25, présence d’un équipement sensible +20, ancienneté normalisée × 15 ; le total est borné à 100. Niveaux : critique ≥75, haute ≥55, modérée ≥30, sinon basse. Le volume journalier vaut débit déclaré ×24. Cette règle est illustratrice, non calibrée sur des mesures hydrauliques. Les valeurs préchargées sont choisies pour couvrir plusieurs niveaux de priorité ; elles restent fictives.

## 5. Service REST et données

Jersey expose des ressources REST sous `/api`. Les verbes HTTP reflètent les opérations : GET lit, POST crée, PUT modifie la ressource, PATCH fait évoluer son état et DELETE supprime. Les réponses utilisent des codes explicites : `201 Created`, `204 No Content`, `400 Bad Request`, `404 Not Found`, `409 Conflict`, `422 Unprocessable Entity` et `503 Service Unavailable` selon le cas.

`LeakReportEntity` est une entité JPA stockant lieu, débit déclaré, indicateurs, description, statut et résultat de calcul. `LeakRepository` isole les opérations EntityManager et transactions. Hibernate met le schéma H2 à jour en environnement de démonstration. H2 fichier facilite le démarrage sans service externe ; `sql/mysql-schema.sql` permet l’usage de MySQL via les variables d’environnement `AINSFAX_DB_URL`, `AINSFAX_DB_USER` et `AINSFAX_DB_PASSWORD`.

Le cycle d’état contrôle la cohérence : `SIGNALEE → ANALYSEE → INTERVENTION_PLANIFIEE → RESOLUE`. Les retours d’étape utiles à une correction sont autorisés ; les transitions inattendues renvoient `409`. Les erreurs sont exposées dans un même format JSON avec code, message et horodatage.

### Endpoints principaux

| Méthode et chemin | Fonction |
|---|---|
| `GET /api/health` | état du service |
| `GET /api/zones` | zones du catalogue |
| `GET /api/zones?prioritaires=true` | filtre XPath |
| `GET /api/zones/catalogue.xml` et `.xsd` | documents de modélisation |
| `GET /api/leaks?statut=&zone=` | collection filtrable |
| `GET /api/leaks/{id}` | détail |
| `POST /api/leaks` | création avec appel SOAP |
| `PUT /api/leaks/{id}` | mise à jour et recalcul |
| `PATCH /api/leaks/{id}/statut` | évolution du statut |
| `DELETE /api/leaks/{id}` | suppression |

## 6. Interface et choix graphiques

L’interface est une application web responsive HTML/CSS/JavaScript servie par le même WAR que l’API. Elle comprend les indicateurs, les filtres, une liste de dossiers, un formulaire de création/édition, les actions de suppression et de transition d’état, des liens vers XML, WSDL et état REST. Les erreurs de l’API apparaissent dans un message visible.

La palette reprend celle du portfolio fourni : fond papier `#f4f2ee`, carte blanche `#fff`, texte `#0d0d0d`, texte secondaire `#3a3a3a`, muet `#77756f`, ligne translucide `#0d0d0d1a` et surface douce `#e9e6e0`. La hiérarchie éditoriale repose sur de grands titres compacts, des lignes fines, beaucoup d’espace et des boutons noirs arrondis. Les indicateurs et formulaires distinguent les fonctions sans ajouter une palette étrangère à la référence.

## 7. Applications distribuées : service, RMI et CORBA

Une application distribuée répartit données ou traitements sur plusieurs processus et les relie par un protocole. Le client et le serveur communiquent par contrat ; réseau indisponible, délais et erreurs de sérialisation deviennent des cas normaux à traiter.

- **Service web** : AïnSfax utilise SOAP/WSDL pour un contrat XML et un proxy consommateur ; REST expose une interface HTTP/JSON orientée ressources. Les deux s’appuient sur des standards interopérables, y compris entre langages différents.
- **RMI** : l’invocation distante Java permet à une JVM cliente d’appeler des objets distants Java. Elle simplifie un environnement Java homogène mais lie davantage le client au langage et au contrat Java ; elle n’offre pas la même neutralité de format que SOAP ou REST.
- **CORBA** : la Common Object Request Broker Architecture définit un ORB et l’IDL pour invoquer des objets distribués entre langages. Elle a porté l’interopérabilité multi-langage avant l’adoption massive des services web, avec un modèle d’infrastructure plus riche à déployer.

Dans le projet, la création d’un dossier REST qui appelle un calcul SOAP est une orchestration interservices simple. Elle démontre qu’un service métier peut être consommé par plusieurs clients sans dupliquer son calcul. En production, il faudrait aussi traiter sécurité, authentification, TLS, délais, reprise, idempotence, journalisation, supervision, politique de versionnement et gouvernance des données.

## 8. Lancement, reproduction et limites

Le détail des commandes Windows PowerShell est dans `README.md`. Ordre recommandé : lancer `PrioritySoapServer`, construire le WAR, déployer dans Tomcat 10.1, puis ouvrir `http://localhost:8080/ainsfax/`. La collection `postman/AinSfax.postman_collection.json` contient un parcours manuel positif et négatif incluant XML, XSD, CRUD, fault SOAP et erreurs métier. Une capsule explicative narrée en MP4 avec sous-titres accompagne aussi la présentation.

Limites : données inventées ; aucun géocodage ni authentification ; score non validé par un spécialiste ; aucune relation avec un système d’eau réel ; le lancement attendu est local. La capsule fournie explique le projet à partir du deck ; elle ne montre pas une session d’exécution réelle. Pour compléter la démonstration recommandée, capturer l’interface et les appels SoapUI/Postman réellement exécutés, publier le dépôt GitHub de l’étudiant et compléter les fiches d’évaluation par les pairs.

## 9. Correspondance avec la grille de notation

| Critère (2 points chacun) | Preuve proposée |
|---|---|
| XML, schéma, XPath | catalogue, validation de démarrage, endpoint prioritaire |
| notions SOA | diagramme, contrats et couches dans ce rapport |
| SOAP / Jakarta / JAXB | endpoint, WSDL, proxy dynamique et faute typée |
| REST relié à la base | Jersey → JPA/Hibernate → H2/MySQL |
| CRUD complet | collection Postman et commandes d’interface |
| interface graphique | page responsive HTML/CSS/JS |
| vidéo | MP4 narré, sous-titres, storyboard et voix off ; capture d’exécution réelle à joindre si demandée |
| originalité | observatoire de fuites d’eau et priorisation pédagogique |
| applications distribuées | comparaison service web / RMI / CORBA |
| évaluation des pairs | fiche duplicable fournie |

## 10. Références techniques

- [Jakarta XML Web Services](https://jakarta.ee/specifications/xml-web-services/)
- [Jersey — versions et publications](https://github.com/eclipse-ee4j/jersey/releases)
- [Metro/Jakarta XML Web Services — versions](https://github.com/eclipse-ee4j/metro-jax-ws/releases)
- [Hibernate ORM — versions](https://hibernate.org/orm/releases/)
- [Apache Tomcat — guide de versions](https://tomcat.apache.org/whichversion)
- [H2 — dépôt Maven Central](https://central.sonatype.com/artifact/com.h2database/h2)

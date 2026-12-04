# AïnSfax

AïnSfax est une application de démonstration autour d’un problème concret : les fuites d’eau dans l’espace public. On peut y déclarer une fuite, obtenir une estimation de la perte et une priorité indicative, puis suivre l’avancement du dossier.

Le projet a été réalisé pour le mini-projet SOA LSI3, en 2026. Les zones, populations, débits et signalements préchargés sont fictifs. Ils servent à montrer le fonctionnement de l’application et ne décrivent pas le réseau réel de Sfax.

## Comment ça fonctionne

L’interface web envoie des requêtes JSON à l’API REST. À la création ou à la modification d’un dossier, l’API demande au service SOAP de calculer la priorité. Elle enregistre ensuite le signalement et le résultat dans la base de données.

Le catalogue des zones est conservé dans un fichier XML. Au démarrage, l’application le vérifie avec son schéma XSD. Une requête XPath permet de retrouver les zones dont le risque de démonstration est supérieur ou égal à 65.

~~~text
Navigateur → API REST (Jersey / Tomcat)
                  ├── Service SOAP (calcul de priorité)
                  ├── XML / XSD / XPath (catalogue des zones)
                  └── JPA / Hibernate → H2 ou MySQL
~~~

Le calcul est volontairement simple et lisible. Il prend en compte le débit (40 points maximum), la population concernée (25), la proximité d’un équipement sensible (20) et l’ancienneté (15). Le résultat est classé en priorité basse, modérée, haute ou critique. Le volume journalier affiché correspond au débit déclaré multiplié par 24. Ces chiffres restent des estimations pédagogiques.

## Lancer l’application sous Windows

Il faut Java 17 ou plus récent, Maven 3.9 ou plus récent et Apache Tomcat 10.1. Ouvre deux fenêtres PowerShell depuis le dossier du projet.

Dans la première fenêtre, construis le fichier WAR :

~~~powershell
mvn clean package -DskipTests
~~~

Puis démarre le service SOAP :

~~~powershell
mvn exec:java "-Dexec.mainClass=tn.uvt.ainsfax.soap.PrioritySoapServer"
~~~

Le WSDL du service sera disponible à l’adresse http://localhost:9998/soap/priority?wsdl. Laisse cette fenêtre ouverte.

Dans la deuxième fenêtre, indique où Java et Tomcat sont installés, copie le WAR dans Tomcat, puis démarre-le. Adapte les deux chemins à ton installation :

~~~powershell
$env:JAVA_HOME = 'C:\chemin\vers\ton\jdk'
$tomcat = 'C:\apache-tomcat-10.1'
Copy-Item .\target\ainsfax.war "$tomcat\webapps\ainsfax.war" -Force
Set-Location $tomcat
.\bin\catalina.bat run
~~~

Garde aussi cette fenêtre ouverte. L’interface sera accessible sur http://localhost:8080/ainsfax/. Pour arrêter un service, appuie sur Ctrl+C dans sa fenêtre.

H2 est utilisée par défaut et ne demande aucune installation supplémentaire. Sa base fichier est créée dans data/ainsfax, relativement au dossier depuis lequel Tomcat est lancé. Le schéma est mis à jour par Hibernate au démarrage ; trois dossiers de démonstration sont ajoutés si la base est vide.

### Utiliser MySQL à la place de H2

Le script sql/mysql-schema.sql prépare le schéma. Avant de lancer Tomcat, renseigne ces variables dans la même fenêtre PowerShell :

~~~powershell
$env:AINSFAX_DB_URL = 'jdbc:mysql://localhost:3306/ainsfax?useSSL=false&serverTimezone=UTC'
$env:AINSFAX_DB_USER = 'ainsfax'
$env:AINSFAX_DB_PASSWORD = 'ton-mot-de-passe'
~~~

Garde ton vrai mot de passe local : ne l’ajoute pas au dépôt.

## API REST

La racine de l’API est http://localhost:8080/ainsfax/api.

| Requête | Fonction |
|---|---|
| GET /health | Vérifier que l’API répond |
| GET /zones | Lire les zones du catalogue |
| GET /zones?prioritaires=true | Filtrer les zones avec XPath |
| GET /zones/catalogue.xml | Consulter le catalogue XML |
| GET /zones/catalogue.xsd | Consulter son schéma XSD |
| GET /leaks?statut=SIGNALEE&zone=SF-01 | Lister et filtrer les signalements |
| GET /leaks/{id} | Lire un signalement |
| POST /leaks | Créer un signalement et calculer sa priorité par SOAP |
| PUT /leaks/{id} | Modifier un signalement et recalculer sa priorité |
| PATCH /leaks/{id}/statut | Faire évoluer son statut |
| DELETE /leaks/{id} | Supprimer un signalement |

Les statuts suivent un parcours contrôlé : SIGNALEE, ANALYSEE, INTERVENTION_PLANIFIEE, puis RESOLUE. Certaines transitions de retour sont autorisées pour corriger un dossier. Une transition invalide est refusée par l’API.

La collection postman/AinSfax.postman_collection.json contient des requêtes prêtes à essayer.

## Technologies et fichiers utiles

- src/main/webapp/ contient la page HTML, le CSS et le JavaScript de l’interface.
- src/main/java/tn/uvt/ainsfax/api/ contient les ressources REST.
- src/main/java/tn/uvt/ainsfax/service/ porte les règles métier et la lecture du catalogue XML.
- src/main/java/tn/uvt/ainsfax/soap/ contient le service SOAP, son contrat et son client.
- src/main/java/tn/uvt/ainsfax/persistence/ contient les entités JPA et le dépôt de données.
- src/main/resources/catalogue/ contient le XML et le XSD des zones.
- docs/rapport.md présente l’architecture, le déroulement d’une requête et les notions SOA du projet, dont RMI et CORBA.
- output/pdf/rapport-ainsfax.pdf et output/video/ainsfax-explicatif.mp4 sont les livrables de présentation. Les sous-titres sont dans video/ainsfax-explicatif.srt.

L’interface utilise HTML, CSS et JavaScript natif. Sa palette reprend le fond papier, le noir et les gris du portfolio fourni. Le projet est un prototype local : il ne comprend pas de comptes utilisateurs, de géolocalisation ni de connexion à un service réel de gestion de l’eau.

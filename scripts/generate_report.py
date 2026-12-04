from pathlib import Path
from html import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Flowable, Frame, PageTemplate, PageBreak,
                                Paragraph, Spacer, Table, TableStyle, KeepTogether)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "pdf" / "rapport-ainsfax.pdf"
OUT.parent.mkdir(parents=True, exist_ok=True)
FONT = Path(r"C:\Windows\Fonts\arial.ttf")
FONT_BOLD = Path(r"C:\Windows\Fonts\arialbd.ttf")
FONT_ITALIC = Path(r"C:\Windows\Fonts\ariali.ttf")
if FONT.exists():
    pdfmetrics.registerFont(TTFont("Arial", str(FONT)))
    pdfmetrics.registerFont(TTFont("Arial-Bold", str(FONT_BOLD)))
    pdfmetrics.registerFont(TTFont("Arial-Italic", str(FONT_ITALIC)))
    BASE, BOLD, ITALIC = "Arial", "Arial-Bold", "Arial-Italic"
else:
    BASE, BOLD, ITALIC = "Helvetica", "Helvetica-Bold", "Helvetica-Oblique"

PAPER = colors.HexColor("#f4f2ee")
CARD = colors.HexColor("#ffffff")
INK = colors.HexColor("#0d0d0d")
INK2 = colors.HexColor("#3a3a3a")
MUTE = colors.HexColor("#77756f")
FAINT = colors.HexColor("#a9a6a0")
SOFT = colors.HexColor("#e9e6e0")
LINE = colors.HexColor("#dedbd5")

PAGE_W, PAGE_H = A4
LEFT, RIGHT, TOP, BOTTOM = 19 * mm, 19 * mm, 22 * mm, 19 * mm

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="Kicker", fontName=BOLD, fontSize=7.5, leading=10, textColor=MUTE, spaceAfter=6, tracking=1.1))
styles.add(ParagraphStyle(name="Title1x", fontName=BOLD, fontSize=29, leading=31, textColor=INK, spaceAfter=11, tracking=-.5))
styles.add(ParagraphStyle(name="Title2x", fontName=BOLD, fontSize=18, leading=21, textColor=INK, spaceBefore=2, spaceAfter=7))
styles.add(ParagraphStyle(name="Title3x", fontName=BOLD, fontSize=10.8, leading=14, textColor=INK, spaceBefore=5, spaceAfter=4))
styles.add(ParagraphStyle(name="Bodyx", fontName=BASE, fontSize=8.55, leading=12.1, textColor=INK2, spaceAfter=6))
styles.add(ParagraphStyle(name="Smallx", fontName=BASE, fontSize=7.5, leading=10.2, textColor=INK2, spaceAfter=4))
styles.add(ParagraphStyle(name="Tablex", fontName=BASE, fontSize=7.1, leading=9.1, textColor=INK2))
styles.add(ParagraphStyle(name="TableHeadx", fontName=BOLD, fontSize=7.1, leading=9.1, textColor=CARD))
styles.add(ParagraphStyle(name="CodeBlockx", fontName=BASE, fontSize=7.8, leading=10.4, textColor=INK, backColor=SOFT, borderPadding=8, leftIndent=7, rightIndent=7, spaceBefore=4, spaceAfter=8))
styles.add(ParagraphStyle(name="QuoteX", fontName=ITALIC, fontSize=9, leading=13, textColor=INK2, leftIndent=10, rightIndent=10, borderColor=INK, borderWidth=.7, borderPadding=7, spaceBefore=5, spaceAfter=9))
styles.add(ParagraphStyle(name="Bulletx", fontName=BASE, fontSize=8.25, leading=11.4, textColor=INK2, leftIndent=12, firstLineIndent=-9, spaceAfter=3))


def p(text, style="Bodyx"):
    text = text.replace("`", "")
    return Paragraph(text, styles[style])


def para(text, style="Bodyx"):
    return p(escape(text), style)


def bullet(text):
    return p("<font color='#77756f'>•</font> " + escape(text), "Bulletx")


def heading(kicker, title):
    return [para(kicker.upper(), "Kicker"), para(title, "Title1x")]


def table(rows, widths, header=True):
    converted = []
    for ri, row in enumerate(rows):
        style = "TableHeadx" if header and ri == 0 else "Tablex"
        converted.append([p(escape(str(cell)), style) for cell in row])
    t = Table(converted, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LINEBELOW", (0, -1), (-1, -1), .5, LINE),
        ("INNERGRID", (0, 1 if header else 0), (-1, -1), .35, LINE),
        ("BOX", (0, 0), (-1, -1), .45, LINE),
    ]
    if header:
        commands.append(("BACKGROUND", (0, 0), (-1, 0), INK))
        if len(rows) > 1:
            commands.append(("ROWBACKGROUNDS", (0, 1), (-1, -1), [CARD, colors.HexColor("#faf9f7")]))
    else:
        commands.append(("ROWBACKGROUNDS", (0, 0), (-1, -1), [CARD, colors.HexColor("#faf9f7")]))
    t.setStyle(TableStyle(commands))
    return t


class Cover(Flowable):
    def __init__(self):
        super().__init__()
        self.width = PAGE_W - LEFT - RIGHT
        self.height = PAGE_H - TOP - BOTTOM - 10

    def draw(self):
        c = self.canv
        w, h = self.width, self.height
        c.setFillColor(SOFT)
        c.roundRect(w - 172, h - 195, 150, 150, 75, fill=1, stroke=0)
        c.setFillColor(INK)
        c.circle(w - 97, h - 120, 41, fill=1, stroke=0)
        c.setFillColor(CARD)
        c.setFont(BOLD, 18)
        c.drawCentredString(w - 97, h - 125, "A.")
        c.setStrokeColor(LINE)
        c.setLineWidth(.7)
        c.line(0, h - 30, w, h - 30)
        c.setFillColor(MUTE)
        c.setFont(BOLD, 8)
        c.drawString(0, h - 18, "MINI-PROJET SOA  /  LSI3  /  2026")
        c.setFillColor(INK)
        c.setFont(BOLD, 42)
        c.drawString(0, h - 290, "AïnSfax")
        c.setFont(ITALIC, 22)
        c.setFillColor(INK2)
        c.drawString(2, h - 325, "L’eau qui se perd, rendue visible.")
        c.setStrokeColor(INK)
        c.setLineWidth(1.2)
        c.line(0, h - 355, 72, h - 355)
        c.setFillColor(MUTE)
        c.setFont(BASE, 11)
        lines = [
            "Observatoire citoyen des fuites d’eau à Sfax",
            "XML · SOAP · REST · Hibernate / JPA · interface web",
        ]
        c.drawString(0, h - 386, lines[0])
        c.drawString(0, h - 406, lines[1])
        c.setFillColor(INK)
        c.setFont(BOLD, 9)
        c.drawString(0, 118, "Mohamed Kchaou")
        c.setFillColor(MUTE)
        c.setFont(BASE, 9)
        c.drawString(0, 101, "Université Virtuelle de Tunis  ·  Architecture SOA et services web")
        c.setFillColor(SOFT)
        c.roundRect(0, 30, w, 50, 4, fill=1, stroke=0)
        c.setFillColor(INK2)
        c.setFont(BASE, 8.2)
        c.drawString(12, 59, "Prototype pédagogique — les zones et mesures sont entièrement synthétiques.")
        c.setFillColor(MUTE)
        c.setFont(BASE, 7.5)
        c.drawString(12, 44, "Aucune donnée de ce rapport ne décrit le réseau réel de Sfax.")


class Architecture(Flowable):
    def __init__(self):
        super().__init__()
        self.width = PAGE_W - LEFT - RIGHT
        self.height = 138

    def draw(self):
        c = self.canv
        boxes = [
            (0, 58, 88, 48, "Navigateur", "HTML · CSS · JS", CARD),
            (122, 58, 105, 48, "API REST", "Jersey · Tomcat", SOFT),
            (258, 86, 100, 48, "SOAP", "Metro · JAXB", SOFT),
            (258, 25, 100, 48, "Persistance", "Hibernate · JPA", CARD),
            (394, 25, 90, 48, "Données", "H2 / MySQL", SOFT),
        ]
        c.setStrokeColor(LINE)
        c.setFillColor(INK2)
        c.setLineWidth(.8)
        for x, y, bw, bh, title, detail, fill in boxes:
            c.setFillColor(fill)
            c.roundRect(x, y, bw, bh, 4, fill=1, stroke=1)
            c.setFillColor(INK)
            c.setFont(BOLD, 8)
            c.drawCentredString(x + bw / 2, y + 29, title)
            c.setFillColor(MUTE)
            c.setFont(BASE, 6.8)
            c.drawCentredString(x + bw / 2, y + 14, detail)
        def arrow(x1, y1, x2, y2, label):
            c.setStrokeColor(INK2)
            c.setLineWidth(.75)
            c.line(x1, y1, x2, y2)
            c.line(x2, y2, x2 - 4, y2 + 3)
            c.line(x2, y2, x2 - 4, y2 - 3)
            c.setFillColor(MUTE)
            c.setFont(BASE, 6.2)
            c.drawCentredString((x1 + x2) / 2, (y1 + y2) / 2 + 5, label)
        arrow(88, 82, 122, 82, "JSON")
        arrow(227, 88, 258, 108, "SOAP call")
        arrow(258, 96, 227, 75, "result")
        arrow(227, 68, 258, 49, "JPA")
        arrow(358, 49, 394, 49, "SQL")
        c.setFont(BASE, 6.7)
        c.setFillColor(MUTE)
        c.drawString(8, 8, "Le catalogue XML et son XSD sont chargés et validés par l’application REST ; XPath extrait les zones prioritaires.")


class ReportDoc(BaseDocTemplate):
    def __init__(self, filename):
        super().__init__(filename, pagesize=A4, leftMargin=LEFT, rightMargin=RIGHT,
                         topMargin=TOP, bottomMargin=BOTTOM, title="AïnSfax — Rapport de projet SOA",
                         author="Mohamed Kchaou", subject="Mini-projet Architecture SOA et services web")
        frame = Frame(LEFT, BOTTOM, PAGE_W - LEFT - RIGHT, PAGE_H - TOP - BOTTOM,
                      leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0, id="normal")
        self.addPageTemplates([PageTemplate(id="main", frames=[frame], onPage=self.decorate)])

    def decorate(self, canvas, doc):
        canvas.saveState()
        canvas.setFillColor(PAPER)
        canvas.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
        canvas.setFillColor(CARD)
        canvas.roundRect(12, 12, PAGE_W - 24, PAGE_H - 24, 5, fill=1, stroke=0)
        canvas.setStrokeColor(LINE)
        canvas.setLineWidth(.5)
        canvas.line(LEFT, PAGE_H - 15 * mm, PAGE_W - RIGHT, PAGE_H - 15 * mm)
        canvas.setFont(BOLD, 7)
        canvas.setFillColor(INK)
        canvas.drawString(LEFT, PAGE_H - 11 * mm, "AÏNSFAX")
        canvas.setFont(BASE, 7)
        canvas.setFillColor(MUTE)
        canvas.drawRightString(PAGE_W - RIGHT, PAGE_H - 11 * mm, "RAPPORT DE PROJET  /  SOA 2026")
        canvas.line(LEFT, 13 * mm, PAGE_W - RIGHT, 13 * mm)
        canvas.setFont(BASE, 7)
        canvas.drawString(LEFT, 8 * mm, "Données de démonstration synthétiques")
        canvas.drawRightString(PAGE_W - RIGHT, 8 * mm, f"{canvas.getPageNumber():02d}")
        canvas.restoreState()


story = [Cover(), PageBreak()]

# 02 — Sujet et architecture
story += heading("01 / Sujet et architecture", "Un parcours, trois contrats.")
story.append(p("AïnSfax est un observatoire citoyen fictif qui transforme un signalement de fuite en dossier suivi. L’application estime le volume perdu par jour, calcule une priorité indicative et conserve l’évolution du traitement. Elle ne représente pas un service public et ne commande aucune intervention réelle."))
story.append(p("Le scénario rassemble les notions du cours : un catalogue de zones structuré en XML ; une règle métier exposée par SOAP ; une API REST qui orchestre le calcul et la persistance ; une interface web qui consomme l’API."))
story.append(Architecture())
story.append(Spacer(1, 3))
story.append(para("Séparation des responsabilités", "Title3x"))
story.append(table([
    ["Composant", "Responsabilité"],
    ["Interface web", "Formulaire, filtres, indicateurs et actions. Elle ne connaît que l’API JSON."],
    ["REST / Jersey", "Validation métier, orchestration SOAP, conversion des erreurs et ressources HTTP."],
    ["SOAP / Jakarta XML WS", "Calcul de priorité indépendant, avec contrat WSDL et fault typée."],
    ["JPA / Hibernate", "Persistance transactionnelle dans H2 ou MySQL."],
    ["XML / XSD / XPath", "Catalogue contrôlé et extraction des zones de priorité élevée."],
], [110, 400]))
story.append(Spacer(1, 8))
story.append(p("Valeur pédagogique : suivre l’échange complet d’un navigateur jusqu’à un service métier distant et un stockage relationnel, avec un contrat lisible à chaque frontière.", "QuoteX"))
story.append(PageBreak())

# 03 — XML and SOAP
story += heading("02 / Modéliser et calculer", "XML, XPath, SOAP.")
story.append(para("Catalogue XML et validation XSD", "Title3x"))
story.append(p("Le catalogue local contient cinq zones fictives (code, nom, délégation, population et score de base). Au démarrage, `SchemaFactory` crée le schéma et `Validator` vérifie le document. Le XSD impose l’ordre et le type des éléments ; le code de zone est unique."))
story.append(p("La recherche prioritaire utilise XPath :", "Bodyx"))
story.append(p("/catalogue/zone[number(risqueBase) >= 65]", "CodeBlockx"))
story.append(p("`GET /api/zones?prioritaires=true` retourne le résultat. Le parseur DOM désactive DTD et entités externes ; les sources XML et XSD restent des ressources locales du WAR."))
story.append(para("Cycle SOAP et proxy", "Title3x"))
story.append(p("`PrioritySoapService` est publié par `Endpoint.publish` sur le port 9998. Le WSDL présente le service et les types. `PrioritySoapClient` lit ce WSDL avec `Service.create(URL, QName)` pour fabriquer le proxy consommateur ; le client REST ne dépend donc pas de l’implémentation concrète du serveur."))
story.append(table([
    ["Étape", "Réalisation dans AïnSfax"],
    ["Contrat", "Interface annotée `@WebService`, `@WebMethod`, `@WebParam`."],
    ["Publication", "Endpoint autonome : `http://localhost:9998/soap/priority?wsdl`."],
    ["Sérialisation", "JAXB lie les paramètres, `PriorityAssessment` et `PriorityFaultInfo`."],
    ["Erreur", "`InvalidAssessmentException` expose une fault avec code métier et limites attendues."],
], [105, 405]))
story.append(Spacer(1, 8))
story.append(para("Règle transparente : débit normalisé ×40, population normalisée ×25, proximité d’un équipement sensible +20, ancienneté normalisée ×15 ; total plafonné à 100. Les niveaux sont basse, modérée, haute et critique. La perte journalière est débit ×24. Cette heuristique ne constitue pas une mesure hydraulique.", "QuoteX"))
story.append(p("Un POST REST valide appelle SOAP avant la sauvegarde. Le résultat et la recommandation sont conservés dans l’entité. Une fault est convertie en réponse JSON 422 ; une indisponibilité du endpoint donne 503.", "Smallx"))
story.append(PageBreak())

# 04 — REST and data
story += heading("03 / Exposer et persister", "REST, CRUD, JPA.")
story.append(p("Jersey expose les ressources sous `/api` en JSON. Les verbes HTTP expriment le CRUD : GET lit, POST crée, PUT met à jour, PATCH fait évoluer le statut et DELETE supprime. `LeakService` applique les règles avant l’appel au dépôt JPA."))
story.append(table([
    ["Méthode / chemin", "Fonction et résultat"],
    ["GET /api/health", "État du service."],
    ["GET /api/zones?prioritaires=true", "Zones issues du filtre XPath."],
    ["GET /api/leaks?statut=&zone=", "Collection et filtres optionnels."],
    ["GET /api/leaks/{id}", "Détail ou 404 si absent."],
    ["POST /api/leaks", "Création ; 201 + Location ; calcul SOAP préalable."],
    ["PUT /api/leaks/{id}", "Modification complète et recalcul de priorité."],
    ["PATCH /api/leaks/{id}/statut", "Transition vérifiée ; 409 si interdite."],
    ["DELETE /api/leaks/{id}", "Suppression ; 204 ou 404."],
], [190, 320]))
story.append(Spacer(1, 8))
story.append(para("Persistance", "Title3x"))
story.append(p("`LeakReportEntity` mappe un signalement relationnel. `LeakRepository` crée l’EntityManager, encadre les écritures dans une transaction et ferme les ressources. Hibernate met à jour le schéma de démonstration H2, stocké en fichier. `sql/mysql-schema.sql` propose l’équivalent MySQL ; l’URL et les identifiants sont injectés par variables d’environnement."))
story.append(para("Validation et cycle de vie", "Title3x"))
story.append(p("Les champs sont bornés côté serveur. La zone doit exister dans le catalogue ; les champs descriptifs ont des longueurs maximales. Les transitions suivent `SIGNALEE → ANALYSEE → INTERVENTION_PLANIFIEE → RESOLUE`, avec retours d’étape documentés pour corriger un dossier. Une erreur REST uniforme fournit code, message et horodatage."))
story.append(p("Exemples de réponses attendues : `201 Created` après création ; `404 Not Found` pour un identifiant absent ; `409 Conflict` pour une transition interdite ; `422 Unprocessable Entity` pour une zone ou un débit invalide ; `503 Service Unavailable` si SOAP est arrêté.", "QuoteX"))
story.append(PageBreak())

# 05 — UI and distributed comparison
story += heading("04 / Interface et distribution", "Une interface éditoriale.")
story.append(p("L’application web responsive présente indicateurs, filtres, dossiers, création et modification, suppression et transition de statut. Un message visible donne le retour API. Les données d’exemple et leurs estimations sont explicitement signalées comme pédagogiques."))
story.append(table([
    ["Élément", "Référence portfolio"],
    ["Fond", "Papier chaud — #f4f2ee"],
    ["Texte", "Noir #0d0d0d ; secondaire #3a3a3a ; muet #77756f"],
    ["Surfaces", "Blanc #fff et doux #e9e6e0"],
    ["Composition", "Grands titres compacts, espace généreux, lignes fines et boutons noirs arrondis."],
], [120, 390]))
story.append(Spacer(1, 10))
story.append(para("Lien avec les applications distribuées", "Title3x"))
story.append(p("Dans une application distribuée, des processus communiquent par réseau et contrat ; les délais, les fautes de sérialisation et les indisponibilités doivent être traités. Ici, la ressource REST orchestre un calcul SOAP distant et transforme les fautes en réponses adaptées au navigateur."))
story.append(table([
    ["Approche", "Relation avec le projet"],
    ["Services web", "SOAP/WSDL donne un contrat XML et un proxy ; REST/HTTP-JSON expose des ressources interopérables."],
    ["Java RMI", "Appel d’objets distants entre JVM ; pratique en environnement Java homogène, plus lié au langage et aux classes Java."],
    ["CORBA", "ORB et IDL pour objets distribués multilangages ; interopérabilité forte, infrastructure plus riche à configurer."],
], [105, 405]))
story.append(Spacer(1, 7))
story.append(p("Le scénario illustre le bénéfice de contrats explicites sans duplication du calcul. Pour un vrai service, ajouter authentification, TLS, contrôle d’accès, délais et reprise, idempotence, journalisation, surveillance et gouvernance des données.", "Smallx"))
story.append(PageBreak())

# 06 — run & deliverables
story += heading("05 / Utilisation et preuve", "Reproduire la démonstration.")
story.append(p("Prérequis : JDK 17, Maven 3.9+ et Tomcat 10.1. Construire avec `mvn clean package -DskipTests`. Dans un terminal, démarrer `mvn exec:java -Dexec.mainClass=tn.uvt.ainsfax.soap.PrioritySoapServer`. Déployer `target/ainsfax.war` dans Tomcat, puis ouvrir `http://localhost:8080/ainsfax/`. La base H2 est créée automatiquement et reçoit trois exemples synthétiques."))
story.append(p("Pour MySQL, exécuter `sql/mysql-schema.sql`, puis configurer `AINSFAX_DB_URL`, `AINSFAX_DB_USER` et `AINSFAX_DB_PASSWORD` avant Tomcat. Les appels manuels SOAP et REST sont listés dans la collection Postman ; une démonstration d’erreur négative est incluse."))
story.append(para("Pièces de livraison", "Title3x"))
story.append(table([
    ["Livrable", "Emplacement dans le dépôt"],
    ["Projet Maven / sources Java", "`pom.xml` et `src/main/java`"],
    ["XML + XSD", "`src/main/resources/catalogue/`"],
    ["Interface", "`src/main/webapp/`"],
    ["Script DB et collection Postman", "`sql/mysql-schema.sql`, `postman/AinSfax.postman_collection.json`"],
    ["Rapport et source éditable", "`output/pdf/rapport-ainsfax.pdf`, `docs/rapport.md`"],
    ["Vidéo", "Capsule MP4 narrée avec sous-titres ; storyboard et voix off fournis."],
    ["Évaluation par les pairs", "Modèle duplicable : `forms/fiche-evaluation-pairs.md`"],
], [170, 340]))
story.append(Spacer(1, 8))
story.append(para("Correspondance avec la grille", "Title3x"))
story.append(p("XML/XSD/XPath : catalogue validé et endpoint filtré. SOA : couches et contrats. SOAP : WSDL, proxy, JAXB et Fault. REST/BDD : Jersey, JPA et H2/MySQL. CRUD : Postman et interface. Interface : page responsive. Sujet original : observatoire fictif. Applications distribuées : comparaison avec RMI et CORBA. Pair evaluation : fiche fournie. Vidéo : capsule narrée et sous-titrée ; une capture live peut compléter la présentation.", "Bodyx"))
story.append(PageBreak())

# 07 — limitations and references
story += heading("06 / Limites et suite", "Une maquette, pas une mesure.")
story.append(p("Les observations, populations, débits et zones sont synthétiques. Le score est une heuristique écrite pour le cours, sans validation de terrain ou d’expert hydraulique. Le prototype ne comprend ni géolocalisation, ni comptes, ni authentification. Il doit rester local et ne recevoir aucune donnée personnelle."))
story.append(p("La capsule fournie explique le projet à partir du deck mais ne montre pas une session d’exécution réelle. Pour compléter la démonstration recommandée, lancer les composants, capturer les réponses réellement observées dans Postman/SoapUI, publier le dépôt GitHub de l’étudiant et compléter les fiches de pair evaluation. Ces actions ne sont pas simulées dans le rapport."))
story.append(para("Pistes d’évolution", "Title3x"))
story += [bullet("Remplacer les scores fictifs par des indicateurs définis avec l’opérateur du réseau."),
          bullet("Ajouter authentification et rôles, protections anti-abus et politique de rétention."),
          bullet("Ajouter une carte si des coordonnées autorisées sont disponibles."),
          bullet("Versionner les contrats REST et WSDL, instrumenter les erreurs et latences."),
          bullet("Intégrer une file asynchrone si plusieurs services doivent être notifiés."),
          Spacer(1, 8), para("Références techniques", "Title3x")]
refs = [
    ("Jakarta XML Web Services", "https://jakarta.ee/specifications/xml-web-services/"),
    ("Jersey releases", "https://github.com/eclipse-ee4j/jersey/releases"),
    ("Metro releases", "https://github.com/eclipse-ee4j/metro-jax-ws/releases"),
    ("Hibernate ORM", "https://hibernate.org/orm/releases/"),
    ("Apache Tomcat version guide", "https://tomcat.apache.org/whichversion"),
    ("H2 on Maven Central", "https://central.sonatype.com/artifact/com.h2database/h2"),
]
for label, url in refs:
    story.append(p(f"<font color='#77756f'>•</font> <link href='{url}' color='#0d0d0d'>{escape(label)}</link>", "Smallx"))
story.append(Spacer(1, 9))
story.append(p("Le rapport et le prototype suivent une idée directrice : rendre chaque échange observable, chaque donnée de démonstration explicite et chaque responsabilité facile à retrouver.", "QuoteX"))

doc = ReportDoc(str(OUT))
doc.build(story)
print(OUT)

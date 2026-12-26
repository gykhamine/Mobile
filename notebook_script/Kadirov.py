# -*- coding: utf-8 -*-

# %%
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CV Professionnel - Pedro Boun Da Charvet
ReportLab - Design moderne deux colonnes avec demande d'image
"""

import os
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate,
    Paragraph, Spacer, Image, NextPageTemplate, ListFlowable, ListItem
)


# ──────────────────────────────────────────────
# Configuration
# ──────────────────────────────────────────────
NOM_FICHIER = "CV_Pedro_Boun_Da_Charvet.pdf"

# Couleurs
COULEUR_SIDEBAR = HexColor("#1e293b")
COULEUR_ACCENT = HexColor("#3b82f6")
COULEUR_TEXTE_CLAIR = HexColor("#f1f5f9")
COULEUR_TEXTE_SOMBRE = HexColor("#1e293b")
COULEUR_TEXTE_GRIS = HexColor("#64748b")

LARGEUR_PAGE, HAUTEUR_PAGE = A4
LARGEUR_SIDEBAR = 6.5 * cm


# ──────────────────────────────────────────────
# Demande de l'image (CLI + interactif)
# ──────────────────────────────────────────────
def demander_image():
    """
    Récupère le chemin de la photo selon 3 modes :
      1. Argument en ligne de commande : python3 script.py photo.jpg
      2. Saisie interactive au prompt
      3. Option "sans photo"
    """
    extensions_valides = ('.jpg', '.jpeg', '.png', '.gif', '.webp')

    # Mode 1 : argument CLI
    if len(sys.argv) > 1:
        chemin = sys.argv[1]
        print(f"[INFO] Chemin fourni en CLI : {chemin}")
    # Mode 2 : saisie interactive
    else:
        print("\n" + "=" * 50)
        print("  Génération du CV - Pedro Boun Da Charvet")
        print("=" * 50)
        chemin = input("\n📸  Chemin de la photo (ou 'none' pour sans) : ").strip()

    # Option "sans photo"
    if chemin.lower() in ('none', 'non', 'sans', 'vide', ''):
        print("[INFO] Génération du CV sans photo.")
        return None

    # Développement du tilde (~) si présent
    chemin = os.path.expanduser(chemin)

    # Validation de l'existence
    if not os.path.exists(chemin):
        print(f"[ERREUR] Fichier introuvable : {chemin}")
        reponse = input("🔄  Réessayer ? (o/n) : ").strip().lower()
        if reponse == 'o':
            return demander_image()
        print("[INFO] Génération du CV sans photo.")
        return None

    # Validation du format
    if not chemin.lower().endswith(extensions_valides):
        print(f"[AVERTISSEMENT] Format non standard : {chemin}")
        reponse = input("Continuer quand même ? (o/n) : ").strip().lower()
        if reponse != 'o':
            return demander_image()

    print(f"[OK] Photo chargée : {chemin}")
    return chemin


CHEMIN_IMAGE = demander_image()


# ──────────────────────────────────────────────
# Dessin de la sidebar
# ──────────────────────────────────────────────
def dessiner_sidebar(c, doc):
    """Dessine le fond de la sidebar sur toute la page."""
    c.saveState()
    c.setFillColor(COULEUR_SIDEBAR)
    c.rect(0, 0, LARGEUR_SIDEBAR, HAUTEUR_PAGE, fill=1, stroke=0)
    c.restoreState()


# ──────────────────────────────────────────────
# Styles
# ──────────────────────────────────────────────
def creer_styles():
    """Crée et retourne tous les styles personnalisés."""
    styles = getSampleStyleSheet()

    # Styles sidebar
    styles.add(ParagraphStyle(
        name='SidebarTitre',
        fontName='Helvetica-Bold',
        fontSize=11,
        textColor=COULEUR_ACCENT,
        spaceBefore=10,
        spaceAfter=4,
        leading=14
    ))
    styles.add(ParagraphStyle(
        name='SidebarTexte',
        fontName='Helvetica',
        fontSize=9,
        textColor=COULEUR_TEXTE_CLAIR,
        leading=12,
        spaceAfter=2
    ))
    styles.add(ParagraphStyle(
        name='SidebarNom',
        fontName='Helvetica-Bold',
        fontSize=16,
        textColor=white,
        alignment=TA_CENTER,
        leading=20,
        spaceAfter=2
    ))
    styles.add(ParagraphStyle(
        name='SidebarSousTitre',
        fontName='Helvetica-Oblique',
        fontSize=9,
        textColor=COULEUR_ACCENT,
        alignment=TA_CENTER,
        leading=12,
        spaceAfter=12
    ))

    # Styles zone principale
    styles.add(ParagraphStyle(
        name='PrincipalNom',
        fontName='Helvetica-Bold',
        fontSize=24,
        textColor=COULEUR_TEXTE_SOMBRE,
        spaceAfter=2,
        leading=28
    ))
    styles.add(ParagraphStyle(
        name='PrincipalSousTitre',
        fontName='Helvetica-Oblique',
        fontSize=11,
        textColor=COULEUR_ACCENT,
        spaceAfter=8,
        leading=14
    ))
    styles.add(ParagraphStyle(
        name='SectionTitre',
        fontName='Helvetica-Bold',
        fontSize=13,
        textColor=COULEUR_ACCENT,
        spaceBefore=10,
        spaceAfter=4,
        leading=16
    ))
    styles.add(ParagraphStyle(
        name='SectionCorps',
        fontName='Helvetica',
        fontSize=10,
        textColor=COULEUR_TEXTE_SOMBRE,
        leading=13,
        spaceAfter=3
    ))
    styles.add(ParagraphStyle(
        name='ElementTitre',
        fontName='Helvetica-Bold',
        fontSize=10.5,
        textColor=COULEUR_TEXTE_SOMBRE,
        leading=13,
        spaceAfter=1
    ))
    styles.add(ParagraphStyle(
        name='ElementMeta',
        fontName='Helvetica-Oblique',
        fontSize=9,
        textColor=COULEUR_TEXTE_GRIS,
        leading=11,
        spaceAfter=2
    ))
    styles.add(ParagraphStyle(
        name='ElementDesc',
        fontName='Helvetica',
        fontSize=9.5,
        textColor=COULEUR_TEXTE_SOMBRE,
        leading=12,
        spaceAfter=6,
        leftIndent=4
    ))

    return styles


# ──────────────────────────────────────────────
# Contenu SIDEBAR
# ──────────────────────────────────────────────
def contenu_sidebar(styles):
    """Construit le contenu de la colonne de gauche."""
    elements = []

    # Photo
    if CHEMIN_IMAGE:
        try:
            img = Image(CHEMIN_IMAGE, width=4*cm, height=4*cm)
            img.hAlign = 'CENTER'
            elements.append(img)
            elements.append(Spacer(1, 0.3*cm))
        except Exception as e:
            print(f"[ERREUR] Impossible de charger l'image : {e}")
            elements.append(Spacer(1, 4*cm))
    else:
        elements.append(Spacer(1, 4*cm))

    # Nom et titre
    elements.append(Paragraph("Pedro Boun Da Charvet", styles['SidebarNom']))
    elements.append(Paragraph("Data Scientist", styles['SidebarSousTitre']))
    elements.append(Spacer(1, 0.2*cm))

    # Contact
    elements.append(Paragraph("CONTACT", styles['SidebarTitre']))
    elements.append(Paragraph("📧 pedro.charvet@email.com", styles['SidebarTexte']))
    elements.append(Paragraph("📱 +33 6 00 00 00 00", styles['SidebarTexte']))
    elements.append(Paragraph("📍 France", styles['SidebarTexte']))
    elements.append(Paragraph("🔗 github.com/pedro-charvet", styles['SidebarTexte']))

    # Compétences
    elements.append(Spacer(1, 0.3*cm))
    elements.append(Paragraph("COMPÉTENCES", styles['SidebarTitre']))
    competences = [
        "Python (avancé)",
        "Django / PyGObject",
        "PostgreSQL / SQL",
        "Pandas / NumPy",
        "Linux (Fedora)",
        "Git / DevOps",
        "HTML / CSS / JS",
        "Data Visualisation"
    ]
    for c in competences:
        elements.append(Paragraph(f"▸ {c}", styles['SidebarTexte']))

    # Langues
    elements.append(Spacer(1, 0.3*cm))
    elements.append(Paragraph("LANGUES", styles['SidebarTitre']))
    elements.append(Paragraph("Français — Natif", styles['SidebarTexte']))
    elements.append(Paragraph("Anglais — Technique", styles['SidebarTexte']))

    # Outils
    elements.append(Spacer(1, 0.3*cm))
    elements.append(Paragraph("OUTILS", styles['SidebarTitre']))
    outils = ["VS Code", "Git", "Docker", "Postman", "GTK4 Builder"]
    for o in outils:
        elements.append(Paragraph(f"▸ {o}", styles['SidebarTexte']))

    return elements


# ──────────────────────────────────────────────
# Contenu PRINCIPAL
# ──────────────────────────────────────────────
def contenu_principal(styles):
    """Construit le contenu de la colonne de droite."""
    elements = []

    elements.append(Paragraph("Pedro Boun Da Charvet", styles['PrincipalNom']))
    elements.append(Paragraph(
        "Étudiant en 2ème année de Licence Data Science — Passionné par le développement "
        "d'outils RAD et l'analyse de données.",
        styles['PrincipalSousTitre']
    ))

    # Profil
    elements.append(Paragraph("PROFIL", styles['SectionTitre']))
    elements.append(Paragraph(
        "Étudiant en data science avec une forte appétence pour le développement "
        "logiciel et la conception d'interfaces no-code. Actuellement développeur "
        "d'un IDE visuel GTK4 pour Django, combinant analyse statique de code, "
        "architecture modulaire et expérience utilisateur intuitive.",
        styles['SectionCorps']
    ))

    # Formation
    elements.append(Paragraph("FORMATION", styles['SectionTitre']))
    elements.append(Paragraph("Licence Data Science — 2ème année", styles['ElementTitre']))
    elements.append(Paragraph("Université [Nom] — 2025 - 2027 (en cours)", styles['ElementMeta']))
    elements.append(Paragraph(
        "Cours : Machine Learning, Statistiques avancées, Bases de données, "
        "Développement Python, Analyse de données massives.",
        styles['ElementDesc']
    ))

    elements.append(Paragraph("Baccalauréat [Série]", styles['ElementTitre']))
    elements.append(Paragraph("Lycée [Nom] — 2024 — Mention [à compléter]", styles['ElementMeta']))

    # Projets
    elements.append(Paragraph("PROJETS", styles['SectionTitre']))
    elements.append(Paragraph("DJANGO TEMPLATE STUDIO", styles['ElementTitre']))
    elements.append(Paragraph("Projet personnel — 2025 - 2026", styles['ElementMeta']))
    elements.append(Paragraph(
        "IDE visuel GTK4 pour l'édition no-code de templates Django. "
        "Configuration graphique de balises, filtres, logique conditionnelle, "
        "boucles et CSS. Architecture orientée objet avec gestion complète des erreurs, "
        "parsing AST et génération de code Django cohérent.",
        styles['ElementDesc']
    ))

    elements.append(Paragraph("Projet Data Science — [À compléter]", styles['ElementTitre']))
    elements.append(Paragraph("Projet académique — 2025", styles['ElementMeta']))
    elements.append(Paragraph(
        "Analyse et visualisation de données avec Python, Pandas et Matplotlib. "
        "Modélisation prédictive et déploiement via interface web Django.",
        styles['ElementDesc']
    ))

    # Centres d'intérêt
    elements.append(Paragraph("CENTRES D'INTÉRÊT", styles['SectionTitre']))
    interets = [
        "Développement d'outils RAD et éditeurs visuels",
        "Linux, open-source et écosystèmes Fedora/RHEL",
        "Veille technologique en IA et Data Science",
        "Conception d'interfaces utilisateur intuitives"
    ]
    liste = ListFlowable(
        [ListItem(Paragraph(i, styles['SectionCorps'])) for i in interets],
        bulletColor=COULEUR_ACCENT,
        bulletFontSize=8,
        start='▸'
    )
    elements.append(liste)

    return elements


# ──────────────────────────────────────────────
# Génération du PDF
# ──────────────────────────────────────────────
def generer_cv():
    """Génère le PDF complet avec gestion d'erreurs."""
    try:
        doc = BaseDocTemplate(
            NOM_FICHIER,
            pagesize=A4,
            leftMargin=0,
            rightMargin=0,
            topMargin=0,
            bottomMargin=0,
            title="CV - Pedro Boun Da Charvet",
            author="Pedro Boun Da Charvet"
        )

        frame_sidebar = Frame(
            0.6*cm, 0.8*cm,
            LARGEUR_SIDEBAR - 1.2*cm, HAUTEUR_PAGE - 1.6*cm,
            id='sidebar'
        )

        frame_principal = Frame(
            LARGEUR_SIDEBAR + 0.6*cm, 1*cm,
            LARGEUR_PAGE - LARGEUR_SIDEBAR - 1.2*cm, HAUTEUR_PAGE - 2*cm,
            id='principal'
        )

        template = PageTemplate(
            id='cv_layout',
            frames=[frame_sidebar, frame_principal],
            onPage=dessiner_sidebar
        )
        doc.addPageTemplates([template])

        styles = creer_styles()
        story = []
        story.extend(contenu_sidebar(styles))
        story.append(NextPageTemplate('cv_layout'))
        story.extend(contenu_principal(styles))

        doc.build(story)

        if os.path.exists(NOM_FICHIER):
            taille = os.path.getsize(NOM_FICHIER) / 1024
            print(f"\n[SUCCÈS] CV généré : {NOM_FICHIER} ({taille:.1f} Ko)")
            print(f"[INFO] Chemin : {os.path.abspath(NOM_FICHIER)}")
            if CHEMIN_IMAGE:
                print(f"[INFO] Photo utilisée : {CHEMIN_IMAGE}")
            else:
                print("[INFO] Aucune photo dans le CV")
        else:
            print("[ERREUR] Le fichier PDF n'a pas été créé.")
            sys.exit(1)

    except Exception as e:
        print(f"\n[ERREUR CRITIQUE] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


# ──────────────────────────────────────────────
# Point d'entrée
# ──────────────────────────────────────────────
if __name__ == "__main__":
    generer_cv()

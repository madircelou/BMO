"""
Générateurs de documents pour les fiches de poste BMO.
Génère des fichiers Word (.docx) et PDF.
"""
import io
from datetime import date


def generate_word_fiche(demande):
    """Generate a Word document fiche de poste for a demand."""
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement

    doc = Document()

    # --- Styles ---
    style = doc.styles['Normal']
    style.font.name = 'Calibri'
    style.font.size = Pt(11)

    # --- Header ---
    header = doc.add_heading('', 0)
    run = header.add_run('FICHE DE POSTE - BESOIN EN MAIN D\'ŒUVRE')
    run.font.color.rgb = RGBColor(0x1e, 0x40, 0x8a)
    run.font.size = Pt(18)
    header.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Reference and date
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f'Référence : {demande.reference}   |   Date : {date.today().strftime("%d/%m/%Y")}')
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    doc.add_paragraph()

    def add_section_title(title):
        h = doc.add_heading(title, level=1)
        for run in h.runs:
            run.font.color.rgb = RGBColor(0x1e, 0x40, 0x8a)
        return h

    def add_info_table(data_rows):
        table = doc.add_table(rows=len(data_rows), cols=2)
        table.style = 'Table Grid'
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, (label, value) in enumerate(data_rows):
            row = table.rows[i]
            cell_label = row.cells[0]
            cell_value = row.cells[1]
            cell_label.text = label
            cell_value.text = str(value) if value else '-'
            # Bold labels
            for paragraph in cell_label.paragraphs:
                for run in paragraph.runs:
                    run.bold = True
            # Set column widths
            cell_label.width = Inches(2.5)
            cell_value.width = Inches(4.0)
        doc.add_paragraph()
        return table

    # --- 1. Informations générales ---
    add_section_title('1. Informations générales')
    add_info_table([
        ('Manager demandeur', demande.manager.get_full_name()),
        ('Société', str(demande.societe)),
        ('Lieu de prise de service', demande.lieu_prise_service),
        ('Type de contrat', demande.get_type_contrat_display()),
        ('Statut de la demande', demande.get_statut_display()),
        ('Date de démarrage souhaitée', demande.date_demarrage.strftime('%d/%m/%Y') if demande.date_demarrage else '-'),
        ('Date de fin', demande.date_fin.strftime('%d/%m/%Y') if demande.date_fin else '-'),
        ('Motif de recrutement', demande.get_motif_recrutement_display()),
    ])

    # --- 2. Caractéristiques du poste ---
    add_section_title('2. Caractéristiques du poste')

    vehicules_str = ', '.join([v.nom for v in demande.vehicules.all()]) or '-'
    formations_str = ', '.join([f.nom for f in demande.formations.all()]) or '-'

    add_info_table([
        ('Types de véhicules', vehicules_str),
        ('Formations requises', formations_str),
        ('Zone géographique', str(demande.zone_geographique) if demande.zone_geographique else '-'),
        ('Manutention', demande.get_manutention_display()),
        ('Détail manutention', demande.detail_manutention or '-'),
        ('Horaires de travail', demande.horaires_travail or '-'),
        ('Jours de travail', demande.jours_travail or '-'),
    ])

    # --- 3. Détails spécifiques selon type contrat ---
    add_section_title(f'3. Conditions du {demande.get_type_contrat_display()}')

    if demande.type_contrat == 'CDI':
        add_info_table([
            ('Salaire proposé', f'{demande.salaire_propose} €/mois' if demande.salaire_propose else '-'),
            ('Période d\'essai', f'{demande.periode_essai} mois' if demande.periode_essai else '-'),
        ])
    elif demande.type_contrat == 'CDD':
        add_info_table([
            ('Durée du contrat', f'{demande.duree_contrat} jours' if demande.duree_contrat else '-'),
            ('Motif du CDD', demande.motif_cdd or '-'),
        ])
    elif demande.type_contrat == 'INTERIM':
        add_info_table([
            ('Agence d\'intérim', demande.agence_interim or '-'),
            ('Taux horaire', f'{demande.taux_horaire_interim} €/h' if demande.taux_horaire_interim else '-'),
            ('Durée estimée', f'{demande.duree_contrat} jours' if demande.duree_contrat else '-'),
        ])

    # --- 4. Détails de la tournée ---
    if demande.details_tournee:
        add_section_title('4. Détails de la tournée')
        doc.add_paragraph(demande.details_tournee)
        doc.add_paragraph()

    # --- 5. Commentaires ---
    if demande.commentaire_manager:
        add_section_title('5. Commentaires du manager')
        doc.add_paragraph(demande.commentaire_manager)
        doc.add_paragraph()

    if demande.commentaire_validation:
        add_section_title('6. Commentaire de validation')
        doc.add_paragraph(demande.commentaire_validation)
        doc.add_paragraph()

    # --- Validation info ---
    if demande.statut in ['VALIDEE', 'REJETEE'] and demande.validateur:
        add_section_title('Décision')
        add_info_table([
            ('Décision', demande.get_statut_display()),
            ('Validé par', demande.validateur.get_full_name()),
            ('Date de décision', demande.date_validation.strftime('%d/%m/%Y %H:%M') if demande.date_validation else '-'),
        ])

    # --- Footer ---
    section = doc.sections[0]
    footer = section.footer
    footer_para = footer.paragraphs[0]
    footer_para.text = f'BMO - Gestion des Besoins en Main d\'Œuvre | Généré le {date.today().strftime("%d/%m/%Y")} | Document confidentiel'
    footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Save to bytes
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()


def generate_pdf_fiche(demande):
    """Generate a PDF fiche de poste for a demand."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.lib.colors import HexColor, black, white, grey
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=2*cm, leftMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm,
        title=f'Fiche de poste - {demande.reference}'
    )

    PRIMARY = HexColor('#1e408a')
    LIGHT_BG = HexColor('#f0f4ff')
    GREY = HexColor('#666666')
    GREEN = HexColor('#198754')
    RED = HexColor('#dc3545')
    ORANGE = HexColor('#ffc107')

    styles = getSampleStyleSheet()
    style_title = ParagraphStyle('Title', parent=styles['Title'],
                                  fontSize=20, textColor=PRIMARY, alignment=TA_CENTER, spaceAfter=6)
    style_subtitle = ParagraphStyle('Subtitle', parent=styles['Normal'],
                                     fontSize=10, textColor=GREY, alignment=TA_CENTER, spaceAfter=12)
    style_section = ParagraphStyle('Section', parent=styles['Heading1'],
                                    fontSize=13, textColor=PRIMARY, spaceBefore=16, spaceAfter=6)
    style_normal = ParagraphStyle('Normal2', parent=styles['Normal'], fontSize=10, spaceAfter=4)
    style_footer = ParagraphStyle('Footer', parent=styles['Normal'],
                                   fontSize=8, textColor=GREY, alignment=TA_CENTER)

    content = []

    # Header
    content.append(Paragraph('FICHE DE POSTE - BESOIN EN MAIN D\'ŒUVRE', style_title))
    content.append(Paragraph(
        f'Référence : <b>{demande.reference}</b>   |   Date : {date.today().strftime("%d/%m/%Y")}',
        style_subtitle
    ))

    # Status badge color
    status_color = {'BROUILLON': GREY, 'EN_ATTENTE': ORANGE, 'VALIDEE': GREEN, 'REJETEE': RED}
    sc = status_color.get(demande.statut, GREY)

    status_style = ParagraphStyle('Status', fontSize=12, textColor=white, backColor=sc,
                                   alignment=TA_CENTER, spaceBefore=4, spaceAfter=12,
                                   leftIndent=0, borderPadding=6)
    content.append(Paragraph(f'  {demande.get_statut_display()}  ', status_style))
    content.append(HRFlowable(width='100%', thickness=2, color=PRIMARY))
    content.append(Spacer(1, 12))

    def section_title(title):
        return Paragraph(title, style_section)

    def info_table(rows):
        table_data = [[Paragraph(f'<b>{label}</b>', style_normal),
                       Paragraph(str(val) if val else '-', style_normal)]
                      for label, val in rows]
        t = Table(table_data, colWidths=[6*cm, 11*cm])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), LIGHT_BG),
            ('GRID', (0, 0), (-1, -1), 0.5, grey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ]))
        return t

    # 1. General info
    content.append(section_title('1. Informations générales'))
    content.append(info_table([
        ('Manager', demande.manager.get_full_name()),
        ('Société', str(demande.societe)),
        ('Lieu de prise de service', demande.lieu_prise_service),
        ('Type de contrat', demande.get_type_contrat_display()),
        ('Date de démarrage', demande.date_demarrage.strftime('%d/%m/%Y') if demande.date_demarrage else '-'),
        ('Date de fin', demande.date_fin.strftime('%d/%m/%Y') if demande.date_fin else '-'),
        ('Motif de recrutement', demande.get_motif_recrutement_display()),
    ]))
    content.append(Spacer(1, 10))

    # 2. Post characteristics
    vehicules_str = ', '.join([v.nom for v in demande.vehicules.all()]) or '-'
    formations_str = ', '.join([f.nom for f in demande.formations.all()]) or '-'
    content.append(section_title('2. Caractéristiques du poste'))
    content.append(info_table([
        ('Véhicules', vehicules_str),
        ('Formations requises', formations_str),
        ('Zone géographique', str(demande.zone_geographique) if demande.zone_geographique else '-'),
        ('Manutention', demande.get_manutention_display()),
        ('Horaires', demande.horaires_travail or '-'),
        ('Jours de travail', demande.jours_travail or '-'),
    ]))
    content.append(Spacer(1, 10))

    # 3. Contract-specific
    content.append(section_title(f'3. Conditions du {demande.get_type_contrat_display()}'))
    if demande.type_contrat == 'CDI':
        rows = [
            ('Salaire proposé', f'{demande.salaire_propose} €/mois' if demande.salaire_propose else '-'),
            ('Période d\'essai', f'{demande.periode_essai} mois' if demande.periode_essai else '-'),
        ]
    elif demande.type_contrat == 'CDD':
        rows = [
            ('Durée', f'{demande.duree_contrat} jours' if demande.duree_contrat else '-'),
            ('Motif CDD', demande.motif_cdd or '-'),
        ]
    else:
        rows = [
            ('Agence d\'intérim', demande.agence_interim or '-'),
            ('Taux horaire', f'{demande.taux_horaire_interim} €/h' if demande.taux_horaire_interim else '-'),
        ]
    content.append(info_table(rows))
    content.append(Spacer(1, 10))

    # 4. Tour details
    if demande.details_tournee:
        content.append(section_title('4. Détails de la tournée'))
        content.append(Paragraph(demande.details_tournee, style_normal))
        content.append(Spacer(1, 10))

    # 5. Decision
    if demande.statut in ['VALIDEE', 'REJETEE'] and demande.validateur:
        content.append(HRFlowable(width='100%', thickness=1, color=GREY))
        content.append(section_title('Décision de validation'))
        content.append(info_table([
            ('Décision', demande.get_statut_display()),
            ('Par', demande.validateur.get_full_name()),
            ('Le', demande.date_validation.strftime('%d/%m/%Y %H:%M') if demande.date_validation else '-'),
            ('Commentaire', demande.commentaire_validation or '-'),
        ]))

    content.append(Spacer(1, 30))
    content.append(HRFlowable(width='100%', thickness=1, color=GREY))
    content.append(Spacer(1, 6))
    content.append(Paragraph(
        f'BMO - Gestion des Besoins en Main d\'Œuvre | Généré le {date.today().strftime("%d/%m/%Y")} | Document confidentiel',
        style_footer
    ))

    doc.build(content)
    buffer.seek(0)
    return buffer.getvalue()

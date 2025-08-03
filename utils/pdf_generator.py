# Génération PDF
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from datetime import datetime
import os
# from config import Config

class PDFGenerator:
    """Générateur de factures PDF professionnelles"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
        self.pdf_folder = "uploads/invoices"
        os.makedirs(self.pdf_folder, exist_ok=True)
    
    def _setup_custom_styles(self):
        """Configurer les styles personnalisés"""
        # Style pour le titre
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Title'],
            fontSize=24,
            textColor=colors.HexColor('#1a73e8'),
            spaceAfter=30,
            alignment=TA_CENTER
        ))
        
        # Style pour les en-têtes
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#333333'),
            spaceAfter=12
        ))
        
        # Style pour le texte aligné à droite
        self.styles.add(ParagraphStyle(
            name='RightAlign',
            parent=self.styles['Normal'],
            alignment=TA_RIGHT
        ))
        
        # Style pour les informations importantes
        self.styles.add(ParagraphStyle(
            name='InfoStyle',
            parent=self.styles['Normal'],
            fontSize=10,
            leading=14
        ))
    
    def generate_invoice(self, purchase):
        """Générer une facture PDF complète"""
        # Nom du fichier
        filename = f"facture_{purchase.numero_facture}.pdf"
        filepath = os.path.join(self.pdf_folder, filename)
        
        # Créer le document
        doc = SimpleDocTemplate(
            filepath,
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm
        )
        
        # Contenu du document
        story = []
        
        # En-tête avec logo et titre
        story.append(Paragraph("SMART SALES", self.styles['CustomTitle']))
        story.append(Paragraph("FACTURE", self.styles['CustomTitle']))
        story.append(Spacer(1, 0.5*inch))
        
        # Informations de la facture
        invoice_info = [
            [Paragraph("<b>Numéro de facture:</b>", self.styles['InfoStyle']), 
             Paragraph(purchase.numero_facture, self.styles['InfoStyle'])],
            [Paragraph("<b>Date:</b>", self.styles['InfoStyle']), 
             Paragraph(datetime.now().strftime("%d/%m/%Y %H:%M"), self.styles['InfoStyle'])],
        ]
        
        invoice_table = Table(invoice_info, colWidths=[3*inch, 3*inch])
        invoice_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ]))
        story.append(invoice_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Informations vendeur et acheteur
        acheteur = purchase.acheteur
        vendeur = purchase.vendeur if purchase.vendeur else None
        
        vendor_buyer_data = [
            [Paragraph("<b>VENDEUR</b>", self.styles['CustomHeading']), 
             Paragraph("<b>ACHETEUR</b>", self.styles['CustomHeading'])],
            [
                Paragraph(f"{vendeur.nom_complet or vendeur.username if vendeur else 'Smart Sales'}<br/>"
                         f"{vendeur.email if vendeur else 'contact@smartsales.sn'}<br/>"
                         f"SMART SALES SENEGAL<br/>"
                         f"Dakar, Sénégal", self.styles['InfoStyle']),
                Paragraph(f"{acheteur.nom_complet or acheteur.username}<br/>"
                         f"{acheteur.email}<br/>"
                         f"{getattr(acheteur, 'telephone', 'N/A') or 'N/A'}<br/>"
                         f"{getattr(acheteur, 'adresse', 'N/A') or 'N/A'}", self.styles['InfoStyle'])
            ]
        ]
        
        vendor_buyer_table = Table(vendor_buyer_data, colWidths=[3*inch, 3*inch])
        vendor_buyer_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('LINEBELOW', (0, 0), (-1, 0), 1, colors.HexColor('#1a73e8')),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ]))
        story.append(vendor_buyer_table)
        story.append(Spacer(1, 0.5*inch))
        
        # Détails des produits
        story.append(Paragraph("<b>DÉTAILS DE LA COMMANDE</b>", self.styles['CustomHeading']))
        
        # Tableau des produits
        products_data = [
            ['Catégorie', 'Produit', 'Quantité', 'Prix Unit.', 'Prix Total']
        ]
        
        # Utiliser les détails des produits du purchase
        items = purchase.details_produits or []
        
        # Grouper par catégorie pour un meilleur affichage
        categories_dict = {}
        for item in items:
            cat = item.get('categorie', 'Non catégorisé')
            if cat not in categories_dict:
                categories_dict[cat] = []
            categories_dict[cat].append(item)
        
        # Ajouter les produits au tableau
        for category, cat_items in categories_dict.items():
            for i, item in enumerate(cat_items):
                products_data.append([
                    category if i == 0 else '',  # N'afficher la catégorie qu'une fois
                    item.get('nom', item.get('produit', 'Produit inconnu')),
                    str(item.get('quantite', 1)),
                    f"{item.get('prix_unitaire', 0):.0f} FCFA",
                    f"{item.get('prix_total', 0):.0f} FCFA"
                ])
        
        # Créer le tableau des produits
        products_table = Table(products_data, colWidths=[2*inch, 2.5*inch, 1*inch, 1*inch, 1.2*inch])
        products_table.setStyle(TableStyle([
            # En-tête
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a73e8')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            
            # Corps du tableau
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ALIGN', (2, 1), (4, -1), 'RIGHT'),  # Aligner les nombres à droite
            
            # Alterner les couleurs des lignes
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
        ]))
        
        story.append(products_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Totaux
        total_ht = purchase.montant_total / 1.18  # Prix HT (TVA 18%)
        tva = purchase.montant_total - total_ht
        
        totals_data = [
            ['', '', '', 'Sous-total HT:', f"{total_ht:.2f} FCFA"],
            ['', '', '', 'TVA (18%):', f"{tva:.2f} FCFA"],
            ['', '', '', 'TOTAL TTC:', f"{purchase.montant_total:.2f} FCFA"]
        ]
        
        totals_table = Table(totals_data, colWidths=[2*inch, 2.5*inch, 1*inch, 1.5*inch, 1.2*inch])
        totals_table.setStyle(TableStyle([
            ('ALIGN', (3, 0), (-1, -1), 'RIGHT'),
            ('FONTNAME', (3, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (3, 0), (-1, -1), 10),
            ('FONTNAME', (3, 2), (-1, 2), 'Helvetica-Bold'),
            ('FONTSIZE', (3, 2), (-1, 2), 12),
            ('LINEABOVE', (3, 2), (-1, 2), 2, colors.HexColor('#1a73e8')),
            ('BACKGROUND', (3, 2), (-1, 2), colors.HexColor('#e3f2fd')),
            ('TEXTCOLOR', (3, 2), (-1, 2), colors.HexColor('#1a73e8')),
        ]))
        
        story.append(totals_table)
        story.append(Spacer(1, 0.5*inch))
        
        # Conditions et mentions légales
        story.append(Paragraph("<b>CONDITIONS DE VENTE</b>", self.styles['CustomHeading']))
        conditions = """
        • Paiement comptant à la livraison<br/>
        • Les produits livrés restent la propriété de Smart Sales jusqu'au paiement complet<br/>
        • Toute réclamation doit être faite dans les 48h suivant la livraison<br/>
        • Cette facture est payable immédiatement
        """
        story.append(Paragraph(conditions, self.styles['InfoStyle']))
        story.append(Spacer(1, 0.3*inch))
        
        # Pied de page
        footer_text = f"""
        <para align="center">
        <b>SMART SALES</b> - Votre partenaire commercial au Sénégal<br/>
        Email: contact@smartsales.sn | Tél: +221 78 631 84 60<br/>
        <i>Merci pour votre confiance !</i>
        </para>
        """
        story.append(Paragraph(footer_text, self.styles['InfoStyle']))
        
        # Générer le PDF
        doc.build(story)
        
        return filepath
    
    def generate_sales_report(self, period_data, start_date, end_date):
        """Générer un rapport de ventes pour une période"""
        filename = f"rapport_ventes_{start_date.strftime('%Y%m%d')}_{end_date.strftime('%Y%m%d')}.pdf"
        filepath = os.path.join(self.pdf_folder, filename)
        
        doc = SimpleDocTemplate(filepath, pagesize=A4)
        story = []
        
        # Titre du rapport
        story.append(Paragraph("RAPPORT DE VENTES", self.styles['CustomTitle']))
        story.append(Paragraph(f"Période: {start_date.strftime('%d/%m/%Y')} - {end_date.strftime('%d/%m/%Y')}", 
                             self.styles['Normal']))
        story.append(Spacer(1, 0.5*inch))
        
        # Résumé des KPIs
        story.append(Paragraph("<b>RÉSUMÉ EXÉCUTIF</b>", self.styles['CustomHeading']))
        
        kpi_data = [
            ['Indicateur', 'Valeur'],
            ['Chiffre d\'affaires total', f"{period_data['total_revenue']:.2f} FCFA"],
            ['Nombre de ventes', str(period_data['total_sales'])],
            ['Panier moyen', f"{period_data['average_basket']:.2f} FCFA"],
            ['Produits vendus', str(period_data['total_products'])],
        ]
        
        kpi_table = Table(kpi_data, colWidths=[4*inch, 2*inch])
        kpi_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a73e8')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
        ]))
        
        story.append(kpi_table)
        story.append(Spacer(1, 0.5*inch))
        
        # Top catégories
        if 'top_categories' in period_data:
            story.append(Paragraph("<b>TOP 5 CATÉGORIES</b>", self.styles['CustomHeading']))
            
            cat_data = [['Catégorie', 'Chiffre d\'affaires', '% du total']]
            total_ca = sum(period_data['top_categories'].values())
            
            for cat, ca in period_data['top_categories'].items():
                percentage = (ca / total_ca * 100) if total_ca > 0 else 0
                cat_data.append([cat, f"{ca:.2f} FCFA", f"{percentage:.1f}%"])
            
            cat_table = Table(cat_data, colWidths=[3*inch, 2*inch, 1.5*inch])
            cat_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a73e8')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ]))
            
            story.append(cat_table)
        
        # Générer le PDF
        doc.build(story)
        
        return filepath 
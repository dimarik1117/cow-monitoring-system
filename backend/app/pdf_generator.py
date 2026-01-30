from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from datetime import datetime
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
import io

class PDFReportGenerator:
    def __init__(self, output_dir: str = "backend/reports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.styles = getSampleStyleSheet()
        
        if not hasattr(self.styles, 'CustomTitle'):
            self.styles.add(ParagraphStyle(
                name='CustomTitle',
                parent=self.styles['Title'],
                fontSize=24,
                spaceAfter=30,
                alignment=1
            ))
        
        if not hasattr(self.styles, 'CustomHeading1'):
            self.styles.add(ParagraphStyle(
                name='CustomHeading1',
                parent=self.styles['Heading1'],
                fontSize=16,
                spaceAfter=12
            ))
        
        if not hasattr(self.styles, 'BodyText'):
            self.styles.add(ParagraphStyle(
                name='BodyText',
                parent=self.styles['Normal'],
                fontSize=11,
                spaceAfter=8
            ))
        
        if not hasattr(self.styles, 'Footer'):
            self.styles.add(ParagraphStyle(
                name='Footer',
                parent=self.styles['Italic'],
                fontSize=9,
                textColor=colors.grey,
                alignment=1
            ))
    
    def generate_detection_report(self, detection_data: dict, entry_id: str) -> str:
        confidence_value = detection_data.get('confidence_threshold', 0.25)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"cow_detection_report_{timestamp}_{entry_id}.pdf"
        filepath = self.output_dir / filename
        
        doc = SimpleDocTemplate(
            str(filepath), 
            pagesize=A4,
            title=f"Cow Detection Report - {entry_id}",
            author="Cow Monitoring System"
        )
        story = []
        
        story.append(Paragraph("Cow Detection Report", self.styles['CustomTitle']))
        story.append(Spacer(1, 12))
        
        story.append(Paragraph(f"Date and Time: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}", 
                             self.styles['BodyText']))
        story.append(Paragraph(f"Filename: {detection_data['filename']}", 
                             self.styles['BodyText']))
        story.append(Spacer(1, 12))
        
        story.append(Paragraph("Detection Results:", self.styles['CustomHeading1']))
        
        stats_data = [
            ["Metric", "Value"],
            ["Cows Detected", str(detection_data['cow_count'])],
            ["Total Objects", str(detection_data['total_objects'])],
            ["Confidence Threshold", f"{confidence_value}"],
            ["Processing Time", f"{detection_data['processing_time']} sec"],
            ["Average Confidence", f"{detection_data['average_confidence']:.3f}"]
        ]
        
        stats_table = Table(stats_data, colWidths=[2.5*inch, 2*inch])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(stats_table)
        story.append(Spacer(1, 20))
        
        if detection_data['cow_count'] > 0:
            story.append(Paragraph("Detection Details:", self.styles['CustomHeading1']))
            
            boxes_data = [["#", "X1", "Y1", "X2", "Y2", "Confidence", "Width", "Height"]]
            
            for i, box in enumerate(detection_data['bounding_boxes'], 1):
                boxes_data.append([
                    str(i),
                    f"{box['x1']:.1f}",
                    f"{box['y1']:.1f}",
                    f"{box['x2']:.1f}",
                    f"{box['y2']:.1f}",
                    f"{box['confidence']:.3f}",
                    f"{box['width']:.1f}",
                    f"{box['height']:.1f}"
                ])
            
            boxes_table = Table(boxes_data, colWidths=[0.4*inch] + [0.8*inch]*7)
            boxes_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
                ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
            ]))
            
            story.append(boxes_table)
            story.append(Spacer(1, 20))
            
            try:
                story.append(Paragraph("Confidence Distribution:", self.styles['CustomHeading1']))
                
                confidences = [box['confidence'] for box in detection_data['bounding_boxes']]
                
                import matplotlib
                matplotlib.use('Agg')
                
                fig, ax = plt.subplots(figsize=(6, 3))
                ax.hist(confidences, bins=10, edgecolor='black', alpha=0.7, color='skyblue')
                ax.set_xlabel('Confidence')
                ax.set_ylabel('Count')
                ax.set_title('Confidence Distribution')
                ax.grid(True, alpha=0.3)
                
                img_buffer = io.BytesIO()
                plt.tight_layout()
                plt.savefig(img_buffer, format='png', dpi=100, bbox_inches='tight')
                plt.close(fig)
                
                img_buffer.seek(0)
                story.append(Image(img_buffer, width=5*inch, height=2.5*inch))
            except Exception as e:
                print(f"Warning: Could not create histogram: {e}")
        
        story.append(Spacer(1, 20))
        story.append(Paragraph("Image Information:", self.styles['CustomHeading1']))
        
        image_info = [
            ["Parameter", "Value"],
            ["Image Width", f"{detection_data.get('image_size', {}).get('width', 0)} px"],
            ["Image Height", f"{detection_data.get('image_size', {}).get('height', 0)} px"],
            ["Report ID", entry_id],
            ["Detection Date", datetime.now().strftime('%Y-%m-%d')]
        ]
        
        info_table = Table(image_info, colWidths=[2*inch, 2.5*inch])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey)
        ]))
        
        story.append(info_table)
        
        story.append(Spacer(1, 30))
        story.append(Paragraph("Generated by Cow Monitoring System", 
                             self.styles['Footer']))
        story.append(Paragraph(f"Report ID: {entry_id}", 
                             self.styles['Footer']))
        story.append(Paragraph(f"System Version: 1.0.0", 
                             self.styles['Footer']))
        
        doc.build(story)
        
        print(f"PDF report generated: {filename}")
        return str(filepath)

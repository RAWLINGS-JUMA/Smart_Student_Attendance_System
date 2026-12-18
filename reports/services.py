import csv
import io
from datetime import datetime

from django.http import HttpResponse
from django.utils import timezone
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether


NAVY = colors.HexColor('#172B43')
NAVY2 = colors.HexColor('#263B53')
LIGHT = colors.HexColor('#F4F6F8')
GREEN = colors.HexColor('#315C55')
AMBER = colors.HexColor('#A56E32')
RED = colors.HexColor('#A94442')
BORDER = colors.HexColor('#E1E6EB')


class ReportGenerator:
    """Generates PDF, Excel, and CSV attendance reports."""

    def __init__(self, title='Attendance Report'):
        self.title = title
        self.generated_at = timezone.now()

    def _header_elements(self, subtitle=''):
        styles = getSampleStyleSheet()
        styles.add(ParagraphStyle(name='RptTitle', fontName='Helvetica-Bold', fontSize=16, textColor=NAVY, spaceAfter=6))
        styles.add(ParagraphStyle(name='RptSub', fontName='Helvetica', fontSize=9, textColor=colors.HexColor('#687789'), spaceAfter=12))
        elems = [
            Paragraph('SMART STUDENT ATTENDANCE SYSTEM', styles['RptSub']),
            Paragraph(self.title, styles['RptTitle']),
        ]
        if subtitle:
            elems.append(Paragraph(subtitle, styles['RptSub']))
        elems.append(Paragraph(f'Generated: {self.generated_at.strftime("%d %B %Y, %H:%M")}', styles['RptSub']))
        elems.append(Spacer(1, 0.3 * cm))
        return elems

    def _table_style(self):
        return TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), NAVY),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, LIGHT]),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.HexColor('#263444')),
            ('GRID', (0, 0), (-1, -1), 0.5, BORDER),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('PADDING', (0, 0), (-1, -1), 5),
            ('TOPPADDING', (0, 0), (-1, 0), 7),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 7),
        ])

    def build_pdf(self, headers, rows, subtitle='', landscape_mode=True):
        buffer = io.BytesIO()
        pagesize = landscape(A4) if landscape_mode else A4
        doc = SimpleDocTemplate(buffer, pagesize=pagesize, leftMargin=1.2*cm, rightMargin=1.2*cm,
                                topMargin=1.2*cm, bottomMargin=1.2*cm)
        elems = self._header_elements(subtitle)
        data = [headers] + rows
        if len(data) == 1:
            data.append(['No records found.'] + [''] * (len(headers) - 1))
        # compute column widths
        avail = (pagesize[0] - 2.4*cm)
        col_width = avail / len(headers)
        table = Table(data, colWidths=[col_width] * len(headers), repeatRows=1)
        table.setStyle(self._table_style())
        elems.append(table)
        doc.build(elems)
        buffer.seek(0)
        return buffer

    def build_excel(self, headers, rows, subtitle=''):
        wb = Workbook()
        ws = wb.active
        ws.title = 'Attendance Report'
        # Title
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers))
        title_cell = ws.cell(row=1, column=1, value=self.title)
        title_cell.font = Font(name='Arial', size=14, bold=True, color='172B43')
        title_cell.alignment = Alignment(horizontal='left')
        ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=len(headers))
        sub_cell = ws.cell(row=2, column=1, value=f"{subtitle}  |  Generated: {self.generated_at.strftime('%d %B %Y, %H:%M')}")
        sub_cell.font = Font(name='Arial', size=9, color='687789')

        # Headers
        header_fill = PatternFill('solid', fgColor='172B43')
        header_font = Font(name='Arial', size=10, bold=True, color='FFFFFF')
        thin = Side(style='thin', color='E1E6EB')
        border = Border(left=thin, right=thin, top=thin, bottom=thin)
        for col, h in enumerate(headers, start=1):
            cell = ws.cell(row=4, column=col, value=h)
            cell.fill = header_fill
            cell.font = header_font
            cell.border = border
            cell.alignment = Alignment(horizontal='left', vertical='center')

        # Rows
        for r_idx, row in enumerate(rows, start=5):
            fill = PatternFill('solid', fgColor='F4F6F8') if r_idx % 2 == 0 else PatternFill('solid', fgColor='FFFFFF')
            for c_idx, val in enumerate(row, start=1):
                cell = ws.cell(row=r_idx, column=c_idx, value=val)
                cell.fill = fill
                cell.font = Font(name='Arial', size=9, color='263444')
                cell.border = border
                cell.alignment = Alignment(vertical='center')

        # Auto width
        for col in ws.columns:
            max_len = 10
            col_letter = col[0].column_letter
            for cell in col[:200]:
                try:
                    max_len = max(max_len, len(str(cell.value or '')))
                except Exception:
                    pass
            ws.column_dimensions[col_letter].width = min(max_len + 2, 35)

        ws.freeze_panes = 'A5'
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        return buffer

    def build_csv(self, headers, rows):
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow([self.title])
        writer.writerow([f'Generated: {self.generated_at.strftime("%d %B %Y, %H:%M")}'])
        writer.writerow([])
        writer.writerow(headers)
        for row in rows:
            writer.writerow(row)
        return buffer.getvalue()


def pdf_response(buffer, filename):
    resp = HttpResponse(buffer.getvalue(), content_type='application/pdf')
    resp['Content-Disposition'] = f'attachment; filename="{filename}"'
    return resp


def excel_response(buffer, filename):
    resp = HttpResponse(
        buffer.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    resp['Content-Disposition'] = f'attachment; filename="{filename}"'
    return resp


def csv_response(content, filename):
    resp = HttpResponse(content, content_type='text/csv')
    resp['Content-Disposition'] = f'attachment; filename="{filename}"'
    return resp

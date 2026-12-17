"""
Builds report FILE BYTES from already-aggregated analytics data.

These are point-in-time snapshot exports for HR to download/share, not
editable templates — every number is a static value baked in at generation
time, deliberately (a live formula would be wrong the moment someone reopens
last quarter's PDF a year later and it recalculates against today's data).

Two formats:
  - PDF   (reportlab)   -> narrative report with tables
  - EXCEL (xlsxwriter)  -> one sheet per section, for HR to pivot/filter further
"""
from __future__ import annotations

import io
from datetime import datetime
from typing import Any

from app.schemas.analytics import AnalyticsResponse


def _section_title(scope_label: str) -> str:
    return f"Exit Interview Report — {scope_label}"


def build_pdf_report(
    *, scope_label: str, generated_at: datetime, analytics: AnalyticsResponse, campaign_meta: dict[str, Any] | None
) -> bytes:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import inch
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.75 * inch, bottomMargin=0.75 * inch)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph(_section_title(scope_label), styles["Title"]))
    story.append(Paragraph(f"Generated {generated_at.strftime('%Y-%m-%d %H:%M UTC')}", styles["Normal"]))
    story.append(Spacer(1, 0.25 * inch))

    if campaign_meta:
        story.append(Paragraph("Campaign Summary", styles["Heading2"]))
        campaign_rows = [
            ["Name", campaign_meta.get("name", "")],
            ["Status", campaign_meta.get("status", "")],
            ["Window", f"{campaign_meta.get('start_at', '')} to {campaign_meta.get('end_at', '')}"],
        ]
        table = Table(campaign_rows, colWidths=[1.5 * inch, 5 * inch])
        table.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.grey), ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold")]))
        story.append(table)
        story.append(Spacer(1, 0.25 * inch))

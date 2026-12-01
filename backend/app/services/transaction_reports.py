from io import BytesIO
from datetime import datetime, timedelta, timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from app.models.transaction import Transaction


def parse_date_filter(preset: str, start_str: str = None, end_str: str = None):
    """Parse and validate report date range preset or custom YYYY-MM-DD dates."""
    preset = (preset or "all").strip().lower()
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

    if preset == "all":
        return None, None, "All Dates"
    if preset == "today":
        return today_start, now, f"Today ({today_start.strftime('%Y-%m-%d')})"
    if preset == "7d":
        start = today_start - timedelta(days=6)
        return start, now, f"Last 7 Days ({start.strftime('%Y-%m-%d')} to {now.strftime('%Y-%m-%d')})"
    if preset == "30d":
        start = today_start - timedelta(days=29)
        return start, now, f"Last 30 Days ({start.strftime('%Y-%m-%d')} to {now.strftime('%Y-%m-%d')})"
    if preset == "custom":
        if not start_str or not end_str:
            raise ValueError("Both start_date and end_date are required for a custom date range.")
        try:
            start_dt = datetime.strptime(start_str.strip(), "%Y-%m-%d").replace(tzinfo=timezone.utc)
            end_dt = datetime.strptime(end_str.strip(), "%Y-%m-%d").replace(
                hour=23, minute=59, second=59, tzinfo=timezone.utc
            )
        except ValueError:
            raise ValueError("Dates must follow YYYY-MM-DD format.")
        if start_dt > end_dt:
            raise ValueError("start_date cannot be after end_date.")
        return start_dt, end_dt, f"{start_str} to {end_str}"

    raise ValueError("Invalid date preset. Allowed: all, today, 7d, 30d, custom.")


def query_authorized_transactions(user, start_dt=None, end_dt=None):
    """Fetch SQLite transactions strictly scoped to the authenticated user's role."""
    query = Transaction.query
    if user.role == "farmer":
        query = query.filter(Transaction.farmer_id == user.id)
    elif user.role == "buyer":
        query = query.filter(Transaction.buyer_id == user.id)
    elif user.role != "admin":
        return []

    rows = query.order_by(Transaction.created_at.desc()).all()
    if start_dt is None and end_dt is None:
        return rows

    filtered = []
    for row in rows:
        created = row.created_at
        if created is None:
            continue
        if created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)
        if start_dt and created < start_dt:
            continue
        if end_dt and created > end_dt:
            continue
        filtered.append(row)
    return filtered


def compute_transaction_summary(txns):
    total_count = len(txns)
    completed_count = sum(1 for t in txns if t.transaction_status == "completed")
    total_qty = round(sum(float(t.quantity or 0) for t in txns), 2)
    total_value = round(sum(float(t.total_amount or 0) for t in txns), 2)
    paid_amount = round(
        sum(float(t.total_amount or 0) for t in txns if t.payment_status == "paid"), 2
    )
    pending_amount = round(
        sum(float(t.total_amount or 0) for t in txns if t.payment_status == "pending"), 2
    )
    return {
        "total_transactions": total_count,
        "completed_transactions": completed_count,
        "total_quantity": total_qty,
        "total_value": total_value,
        "paid_amount": paid_amount,
        "pending_amount": pending_amount,
    }


def build_pdf_report(txns, summary: dict, user, date_label: str) -> BytesIO:
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=landscape(A4),
        leftMargin=24,
        rightMargin=24,
        topMargin=24,
        bottomMargin=24,
    )
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("<b>AgriConnect AI — Direct Trading Transaction Report</b>", styles["Title"]))
    elements.append(
        Paragraph(
            f"Generated for: <b>{user.name}</b> ({user.role.title()}) &nbsp;|&nbsp; "
            f"Period: <b>{date_label}</b> &nbsp;|&nbsp; "
            f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
            styles["Normal"],
        )
    )
    elements.append(Spacer(1, 10))

    summary_data = [
        [
            "Total Deals",
            "Completed Deals",
            "Total Quantity",
            "Total Value (INR)",
            "Paid Amount (INR)",
            "Pending Amount (INR)",
        ],
        [
            str(summary["total_transactions"]),
            str(summary["completed_transactions"]),
            f"{summary['total_quantity']:.2f}",
            f"INR {summary['total_value']:,.2f}",
            f"INR {summary['paid_amount']:,.2f}",
            f"INR {summary['pending_amount']:,.2f}",
        ],
    ]
    summary_table = Table(summary_data, colWidths=[95, 105, 110, 145, 145, 145])
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EAF4E9")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#174D35")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#C5D6C9")),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(summary_table)
    elements.append(Spacer(1, 14))

    table_rows = [
        [
            "Txn ID",
            "Date",
            "Farmer",
            "Buyer",
            "Crop",
            "Qty",
            "Rate (INR)",
            "Total (INR)",
            "Payment",
            "Status",
        ]
    ]
    for t in txns:
        d = t.to_dict()
        dt_str = (d["created_at"] or "")[:10]
        table_rows.append(
            [
                d["reference_code"],
                dt_str,
                (d["farmer_name"] or "")[:20],
                (d["buyer_business"] or d["buyer_name"] or "")[:22],
                d["crop_name"],
                f"{d['quantity']} {d['unit']}",
                f"{d['agreed_price_per_unit']:,.2f}",
                f"{d['total_amount']:,.2f}",
                d["payment_status"].upper(),
                d["transaction_status"],
            ]
        )

    txn_table = Table(
        table_rows,
        colWidths=[82, 65, 85, 105, 65, 65, 72, 82, 60, 82],
        repeatRows=1,
    )
    txn_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#174D35")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F7F2")]),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D6E2D8")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    elements.append(txn_table)
    elements.append(Spacer(1, 10))
    elements.append(
        Paragraph(
            "Note: Prototype sandbox settlement records retrieved directly from SQLite.",
            styles["Italic"],
        )
    )

    doc.build(elements)
    buf.seek(0)
    return buf


def build_excel_report(txns, summary: dict, user, date_label: str) -> BytesIO:
    wb = Workbook()
    ws = wb.active
    ws.title = "Transactions"

    header_fill = PatternFill(start_color="174D35", end_color="174D35", fill_type="solid")
    summary_fill = PatternFill(start_color="EAF4E9", end_color="EAF4E9", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=11)
    title_font = Font(color="174D35", bold=True, size=14)

    ws["A1"] = "AgriConnect AI — Transaction Report"
    ws["A1"].font = title_font
    ws["A2"] = f"User: {user.name} ({user.role.title()}) | Period: {date_label}"

    headers = [
        "Transaction ID",
        "Transaction Date",
        "Farmer Name",
        "Buyer Name",
        "Crop Name",
        "Quantity",
        "Unit",
        "Agreed Price (INR)",
        "Total Value (INR)",
        "Payment Status",
        "Transaction Status",
    ]
    ws.append([])
    ws.append(headers)
    header_row_idx = 4
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=header_row_idx, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    for t in txns:
        d = t.to_dict()
        ws.append(
            [
                d["reference_code"],
                (d["created_at"] or "")[:19].replace("T", " "),
                d["farmer_name"] or "",
                d["buyer_business"] or d["buyer_name"] or "",
                d["crop_name"],
                float(d["quantity"]),
                d["unit"],
                float(d["agreed_price_per_unit"]),
                float(d["total_amount"]),
                d["payment_status"].upper(),
                d["transaction_status"],
            ]
        )

    # Summary sheet
    ws_sum = wb.create_sheet(title="Summary")
    ws_sum["A1"] = "AgriConnect AI — Report Summary"
    ws_sum["A1"].font = title_font
    ws_sum["A2"] = f"Period: {date_label}"
    summary_rows = [
        ("Metric", "Value"),
        ("Total Recorded Transactions", summary["total_transactions"]),
        ("Total Completed Transactions", summary["completed_transactions"]),
        ("Total Quantity Traded", summary["total_quantity"]),
        ("Total Transaction Value (INR)", summary["total_value"]),
        ("Total Paid Amount (INR)", summary["paid_amount"]),
        ("Total Pending Amount (INR)", summary["pending_amount"]),
    ]
    for idx, row_pair in enumerate(summary_rows, start=4):
        ws_sum.cell(row=idx, column=1, value=row_pair[0])
        ws_sum.cell(row=idx, column=2, value=row_pair[1])
        if idx == 4:
            ws_sum.cell(row=idx, column=1).fill = header_fill
            ws_sum.cell(row=idx, column=1).font = header_font
            ws_sum.cell(row=idx, column=2).fill = header_fill
            ws_sum.cell(row=idx, column=2).font = header_font
        else:
            ws_sum.cell(row=idx, column=1).fill = summary_fill

    for sheet in (ws, ws_sum):
        for col in sheet.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            sheet.column_dimensions[col[0].column_letter].width = min(max_len + 4, 36)

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf

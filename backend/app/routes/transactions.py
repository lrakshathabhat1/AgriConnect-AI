import uuid
from datetime import datetime, timezone
from flask import Blueprint, request, jsonify, send_file
from app.extensions import db
from app.models.transaction import Transaction
from app.models.wallet import Wallet, WalletTransaction
from app.models.user import Notification
from app.services.transaction_reports import (
    parse_date_filter,
    query_authorized_transactions,
    compute_transaction_summary,
    build_pdf_report,
    build_excel_report,
)
from app.utils.decorators import role_required, get_current_user

transactions_bp = Blueprint("transactions", __name__)


@transactions_bp.route("", methods=["GET"])
@role_required("farmer", "buyer", "admin")
def list_transactions():
    user = get_current_user()
    preset = request.args.get("preset", "all")
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")
    try:
        start_dt, end_dt, date_label = parse_date_filter(preset, start_date, end_date)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    txns = query_authorized_transactions(user, start_dt=start_dt, end_dt=end_dt)
    summary = compute_transaction_summary(txns)
    return jsonify(
        {
            "transactions": [t.to_dict() for t in txns],
            "summary": summary,
            "date_label": date_label,
        }
    )


@transactions_bp.route("/report/pdf", methods=["GET"])
@role_required("farmer", "buyer", "admin")
def export_pdf_report():
    user = get_current_user()
    preset = request.args.get("preset", "all")
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")
    try:
        start_dt, end_dt, date_label = parse_date_filter(preset, start_date, end_date)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    txns = query_authorized_transactions(user, start_dt=start_dt, end_dt=end_dt)
    if not txns:
        return jsonify({"error": "No transactions found for the selected date range."}), 404

    summary = compute_transaction_summary(txns)
    pdf_buf = build_pdf_report(txns, summary, user, date_label)
    filename = f"agriconnect_transactions_{user.role}_{datetime.now(timezone.utc).strftime('%Y%m%d')}.pdf"
    return send_file(
        pdf_buf,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filename,
    )


@transactions_bp.route("/report/excel", methods=["GET"])
@role_required("farmer", "buyer", "admin")
def export_excel_report():
    user = get_current_user()
    preset = request.args.get("preset", "all")
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")
    try:
        start_dt, end_dt, date_label = parse_date_filter(preset, start_date, end_date)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    txns = query_authorized_transactions(user, start_dt=start_dt, end_dt=end_dt)
    if not txns:
        return jsonify({"error": "No transactions found for the selected date range."}), 404

    summary = compute_transaction_summary(txns)
    xlsx_buf = build_excel_report(txns, summary, user, date_label)
    filename = f"agriconnect_transactions_{user.role}_{datetime.now(timezone.utc).strftime('%Y%m%d')}.xlsx"
    return send_file(
        xlsx_buf,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name=filename,
    )


@transactions_bp.route("/<int:txn_id>", methods=["GET"])
@role_required("farmer", "buyer", "admin")
def get_transaction(txn_id):
    user = get_current_user()
    txn = db.session.get(Transaction, txn_id)
    if not txn:
        return jsonify({"error": "Transaction not found."}), 404
    if user.role != "admin" and user.id not in {txn.farmer_id, txn.buyer_id}:
        return jsonify({"error": "Forbidden."}), 403
    return jsonify({"transaction": txn.to_dict()})


@transactions_bp.route("/<int:txn_id>/pay", methods=["POST"])
@role_required("buyer")
def pay_transaction(txn_id):
    user = get_current_user()
    data = request.get_json(silent=True) or {}
    idempotency_key = (data.get("idempotency_key") or f"pay_txn_{txn_id}").strip()

    txn = db.session.get(Transaction, txn_id)
    if not txn:
        return jsonify({"error": "Transaction not found."}), 404
    if txn.buyer_id != user.id:
        return jsonify({"error": "You can only pay for your own accepted bids."}), 403
    if txn.payment_status == "paid":
        return jsonify({"message": "Transaction is already paid.", "transaction": txn.to_dict()}), 200
    if txn.transaction_status == "cancelled":
        return jsonify({"error": "Cannot pay for a cancelled transaction."}), 400

    existing_wt = WalletTransaction.query.filter_by(idempotency_key=idempotency_key).first()
    if existing_wt:
        return jsonify({"message": "Payment already processed.", "transaction": txn.to_dict()}), 200

    wallet = user.wallet
    if not wallet:
        wallet = Wallet(user_id=user.id, balance=0.0, currency="INR")
        db.session.add(wallet)
        db.session.flush()

    if wallet.balance < txn.total_amount:
        return (
            jsonify(
                {
                    "error": f"Insufficient wallet balance (₹{wallet.balance:,.2f}) for total ₹{txn.total_amount:,.2f}. Please add demo funds in Wallet."
                }
            ),
            400,
        )

    wallet.balance = round(wallet.balance - txn.total_amount, 2)
    w_ref = f"WLT-{uuid.uuid4().hex[:8].upper()}"
    wt = WalletTransaction(
        wallet_id=wallet.id,
        tx_type="debit",
        amount=txn.total_amount,
        balance_after=wallet.balance,
        description=f"Demo Wallet Payment for {txn.crop_name} ({txn.reference_code})",
        payment_method="Demo Prepaid Wallet",
        reference_code=w_ref,
        idempotency_key=idempotency_key,
        status="completed",
    )
    db.session.add(wt)

    txn.payment_status = "paid"
    txn.transaction_status = "completed"
    txn.payment_method = "demo_wallet"
    txn.paid_at = datetime.now(timezone.utc)
    txn.receipt_notes = f"Simulated Sandbox Receipt {w_ref} — Settled via Buyer Prepaid Wallet"

    db.session.add(
        Notification(
            user_id=txn.farmer_id,
            title="Buyer Payment Settled (Demo)",
            message=f"Buyer {user.name} settled ₹{txn.total_amount:,.2f} for {txn.crop_name} ({txn.reference_code}).",
            category="transaction",
            reference_id=txn.id,
        )
    )
    db.session.add(
        Notification(
            user_id=user.id,
            title="Payment Confirmed — Digital Receipt Ready",
            message=f"Paid ₹{txn.total_amount:,.2f} for {txn.crop_name} ({txn.reference_code}). Remaining wallet balance: ₹{wallet.balance:,.2f}.",
            category="wallet",
            reference_id=txn.id,
        )
    )

    if wallet.balance < 5000.0:
        db.session.add(
            Notification(
                user_id=user.id,
                title="Low Wallet Balance Alert",
                message=f"Your demo wallet balance is ₹{wallet.balance:,.2f}. Top up to continue bidding seamlessly.",
                category="wallet",
            )
        )

    db.session.commit()
    return jsonify(
        {
            "message": "Simulated payment completed and digital receipt generated.",
            "transaction": txn.to_dict(),
            "wallet": wallet.to_dict(),
            "wallet_transaction": wt.to_dict(),
        }
    )


@transactions_bp.route("/<int:txn_id>/refund", methods=["POST"])
@role_required("buyer", "admin")
def refund_transaction(txn_id):
    user = get_current_user()
    txn = db.session.get(Transaction, txn_id)
    if not txn:
        return jsonify({"error": "Transaction not found."}), 404
    if user.role != "admin" and txn.buyer_id != user.id:
        return jsonify({"error": "Forbidden."}), 403
    if txn.payment_status != "paid":
        return jsonify({"error": "Only paid transactions are eligible for a simulated refund."}), 400

    wallet = Wallet.query.filter_by(user_id=txn.buyer_id).first()
    if not wallet:
        wallet = Wallet(user_id=txn.buyer_id, balance=0.0, currency="INR")
        db.session.add(wallet)
        db.session.flush()

    idempotency_key = f"refund_txn_{txn.id}"
    if WalletTransaction.query.filter_by(idempotency_key=idempotency_key).first():
        return jsonify({"message": "Refund already processed.", "transaction": txn.to_dict()}), 200

    wallet.balance = round(wallet.balance + txn.total_amount, 2)
    w_ref = f"RFD-{uuid.uuid4().hex[:8].upper()}"
    wt = WalletTransaction(
        wallet_id=wallet.id,
        tx_type="refund",
        amount=txn.total_amount,
        balance_after=wallet.balance,
        description=f"Simulated Refund for Cancelled Order {txn.reference_code}",
        payment_method="Simulated Refund Sandbox",
        reference_code=w_ref,
        idempotency_key=idempotency_key,
        status="completed",
    )
    db.session.add(wt)

    txn.payment_status = "refunded"
    txn.transaction_status = "cancelled"
    txn.receipt_notes = f"Simulated Refund {w_ref} credited back to buyer demo wallet."

    db.session.add(
        Notification(
            user_id=txn.buyer_id,
            title="Simulated Refund Processed",
            message=f"₹{txn.total_amount:,.2f} refunded to your demo wallet for {txn.reference_code}.",
            category="wallet",
            reference_id=txn.id,
        )
    )
    db.session.commit()

    return jsonify(
        {
            "message": "Simulated refund processed back to buyer wallet.",
            "transaction": txn.to_dict(),
            "wallet": wallet.to_dict(),
        }
    )

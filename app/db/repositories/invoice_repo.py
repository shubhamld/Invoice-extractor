from app.db.models.invoice_record import InvoiceRecord
from app.db.database import SessionLocal
from app.logger import logger


def save_invoice(invoice_data: dict) -> None:
    db = SessionLocal()
    try:
        logger.info(f"Saving invoice: {invoice_data}")
        record = InvoiceRecord(**invoice_data)
        db.add(record)
        db.commit()
        logger.info(f"Invoice saved with ID: {record.id}")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
from sqlalchemy import Column, Integer, String, Float, JSON
from app.db.database import Base

class InvoiceRecord(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    invoice_number = Column(String, nullable=True)
    invoice_date = Column(String, nullable=True)
    vendor_name = Column(String, nullable=True)
    vendor_address = Column(String, nullable=True)
    customer_address = Column(String, nullable=True)
    customer_name = Column(String, nullable=True)
    delivery_date = Column(String, nullable=True)
    subtotal = Column(Float, nullable=True)
    tax = Column(Float, nullable=True)
    total_amount = Column(Float, nullable=True)
    currency = Column(String, nullable=True)
    total_amount_in_dollars = Column(Float, nullable=True)
    line_items = Column(JSON, nullable=True)

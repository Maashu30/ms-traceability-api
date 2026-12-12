from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, create_engine
from sqlalchemy.orm import DeclarativeBase, relationship, sessionmaker

# 1. Database connection (SQLite file created automatically in your folder)
DATABASE_URL = "sqlite:///./traceability.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 2. Base class that all database tables inherit from
class Base(DeclarativeBase):
    pass

# 3. Master table for physical parts
class Part(Base):
    __tablename__ = "parts"

    id = Column(Integer, primary_key=True, index=True)
    serial_id = Column(String, unique=True, index=True, nullable=False)
    part_name = Column(String, nullable=False)
    batch_number = Column(String, nullable=False)
    status = Column(String, default="IN_PRODUCTION")  # IN_PRODUCTION, PASSED, QUARANTINED, SHIPPED
    qr_code_path = Column(String, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Links this part to all its trace events in chronological order
    events = relationship("TraceEvent", back_populates="part", order_by="TraceEvent.timestamp")

# 4. Event log table for PLM / MES / AI / ERP updates
class TraceEvent(Base):
    __tablename__ = "trace_events"

    id = Column(Integer, primary_key=True, index=True)
    part_id = Column(Integer, ForeignKey("parts.id"), nullable=False)
    source_system = Column(String, nullable=False)  # PLM, MES, AI_VISION, ERP
    event_type = Column(String, nullable=False)     # e.g., CNC_MACHINED, DEFECT_CHECK, SHIPPED
    result = Column(String, nullable=False)         # PASS, FAIL, INFO
    confidence_score = Column(Float, nullable=True) # Optional: for AI inspection confidence
    details = Column(String, nullable=True)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Links this event back to its parent Part
    part = relationship("Part", back_populates="events")

# 5. Helper function to create the tables if they don't exist yet
def init_db():
    Base.metadata.create_all(bind=engine)
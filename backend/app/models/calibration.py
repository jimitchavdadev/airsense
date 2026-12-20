from datetime import UTC, datetime
from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class SensorCalibration(Base):
    __tablename__ = "sensor_calibrations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    station_id: Mapped[int] = mapped_column(
        ForeignKey("stations.id", ondelete="CASCADE"), index=True, nullable=False
    )
    pollutant: Mapped[str] = mapped_column(String(24), nullable=False)
    slope: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    intercept: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    drift_pct: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    calibrated_by: Mapped[str] = mapped_column(String(120), nullable=False)
    calibrated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)

    station = relationship("Station", back_populates="calibrations")

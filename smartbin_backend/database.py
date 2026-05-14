from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class BinTelemetry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    bin_id = db.Column(db.String(50), nullable=False)
    fill_level = db.Column(db.Integer, nullable=False)
    lat = db.Column(db.Float, nullable=False)
    lng = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "bin_id": self.bin_id,
            "fill_level": self.fill_level,
            "lat": self.lat,
            "lng": self.lng,
            "timestamp": self.timestamp,
            "status": self.status
        }
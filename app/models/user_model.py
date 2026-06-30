from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db
from app.utils import utc_now

class User(db.Model):
    __tablename__ = "users"

    users_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_name = db.Column(db.String(100), nullable=False)
    user_email = db.Column(db.String(150), nullable=False, unique=True)
    password = db.Column(db.String(255), nullable=False)
    location = db.Column(db.String(150))
    profile_image = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=utc_now)

    user_skills = db.relationship("UserSkill", back_populates="user", cascade="all, delete-orphan")
    sent_requests = db.relationship("SwapRequest", foreign_keys="SwapRequest.sender_id", back_populates="sender", cascade="all, delete-orphan")
    received_requests = db.relationship("SwapRequest", foreign_keys="SwapRequest.reciver_id", back_populates="reciver", cascade="all, delete-orphan")

    def set_password(self, raw_password):
        self.password = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password, raw_password)

    def to_dict(self):
        result = {}
        result["users_id"] = self.users_id
        result["user_name"] = self.user_name
        result["user_email"] = self.user_email
        result["location"] = self.location
        result["profile_image"] = self.profile_image
        if self.created_at != None:
            result["created_at"] = self.created_at.isoformat()
        else:
            result["created_at"] = None
        return result

from app.extensions import db
from app.models.user_model import User

def get_users(search=None, location=None):
    query = User.query

    if search:
        query = query.filter(User.user_name.ilike("%" + search + "%"))
    if location:
        query = query.filter(User.location.ilike("%" + location + "%"))

    users = query.order_by(User.user_name.asc()).all()

    user_list = []
    for u in users:
        user_list.append(u.to_dict())

    return {"users": user_list}, 200


def get_user(user_id):
    user = User.query.get(user_id)
    if user == None:
        return {"error": "User not found."}, 404
    return {"user": user.to_dict()}, 200


def update_user(user_id, data):
    user = User.query.get(user_id)
    if user == None:
        return {"error": "User not found."}, 404

    if "user_email" in data and data["user_email"]:
        existing = User.query.filter(User.user_email == data["user_email"], User.users_id != user_id).first()
        if existing != None:
            return {"errors": ["user_email is already in use by another account."]}, 400

    try:
        if "user_name" in data:
            user.user_name = data["user_name"]
        if "user_email" in data:
            user.user_email = data["user_email"]
        if "location" in data:
            user.location = data["location"]
        if "profile_image" in data:
            user.profile_image = data["profile_image"]
        if "password" in data and data["password"]:
            user.set_password(data["password"])

        db.session.commit()
        return {"message": "User profile updated successfully.", "user": user.to_dict()}, 200
    except:
        db.session.rollback()
        return {"error": "Something went wrong while updating the user."}, 500


def delete_user(user_id):
    user = User.query.get(user_id)
    if user == None:
        return {"error": "User not found."}, 404

    try:
        db.session.delete(user)
        db.session.commit()
        return {"message": "User deleted successfully."}, 200
    except:
        db.session.rollback()
        return {"error": "Something went wrong while deleting the user."}, 500

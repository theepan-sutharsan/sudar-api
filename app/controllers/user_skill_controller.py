from app.extensions import db
from app.models.user_skill_model import UserSkill
from app.models.skill_model import Skill
from app.models.user_model import User

def create_user_skill(data):
    errors = []

    if not data.get("user_id"):
        errors.append("user_id is required.")
    else:
        u = User.query.get(data["user_id"])
        if u == None:
            errors.append("user_id does not match an existing user.")

    if not data.get("skill_id"):
        errors.append("skill_id is required.")
    else:
        s = Skill.query.get(data["skill_id"])
        if s == None:
            errors.append("skill_id does not match an existing skill.")

    if not data.get("type"):
        errors.append("type is required (offer/wanted).")
    elif data["type"] != "offer" and data["type"] != "wanted":
        errors.append("type must be offer or wanted.")

    if not data.get("level"):
        errors.append("level is required.")
    elif data["level"] != "beginner" and data["level"] != "Intermediate" and data["level"] != "advanced":
        errors.append("level must be beginner, Intermediate or advanced.")

    if len(errors) > 0:
        return {"errors": errors}, 400

    try:
        user_skill = UserSkill()
        user_skill.user_id = data["user_id"]
        user_skill.skill_id = data["skill_id"]
        user_skill.type = data["type"]
        user_skill.level = data["level"]

        db.session.add(user_skill)
        db.session.commit()
        return {"message": "Skill posted successfully.", "user_skill": user_skill.to_dict()}, 201
    except:
        db.session.rollback()
        return {"error": "Something went wrong while posting the skill."}, 500


def get_user_skills(user_id=None, type_=None, category=None, search=None):
    query = UserSkill.query.join(Skill)

    if user_id:
        query = query.filter(UserSkill.user_id == user_id)
    if type_:
        query = query.filter(UserSkill.type == type_)
    if category:
        query = query.filter(Skill.category.ilike("%" + category + "%"))
    if search:
        query = query.filter(Skill.skill_name.ilike("%" + search + "%"))

    user_skills = query.all()

    result = []
    for us in user_skills:
        result.append(us.to_dict())

    return {"user_skills": result}, 200


def get_user_skill(user_skills_id):
    user_skill = UserSkill.query.get(user_skills_id)
    if user_skill == None:
        return {"error": "User skill not found."}, 404
    return {"user_skill": user_skill.to_dict()}, 200


def update_user_skill(user_skills_id, data):
    user_skill = UserSkill.query.get(user_skills_id)
    if user_skill == None:
        return {"error": "User skill not found."}, 404

    if "type" in data:
        if data["type"] != "offer" and data["type"] != "wanted":
            return {"errors": ["type must be offer or wanted."]}, 400

    if "level" in data:
        if data["level"] != "beginner" and data["level"] != "Intermediate" and data["level"] != "advanced":
            return {"errors": ["level must be beginner, Intermediate or advanced."]}, 400

    try:
        if "skill_id" in data:
            s = Skill.query.get(data["skill_id"])
            if s == None:
                return {"errors": ["skill_id does not match an existing skill."]}, 400
            user_skill.skill_id = data["skill_id"]
        if "type" in data:
            user_skill.type = data["type"]
        if "level" in data:
            user_skill.level = data["level"]

        db.session.commit()
        return {"message": "User skill updated successfully.", "user_skill": user_skill.to_dict()}, 200
    except:
        db.session.rollback()
        return {"error": "Something went wrong while updating the user skill."}, 500


def delete_user_skill(user_skills_id):
    user_skill = UserSkill.query.get(user_skills_id)
    if user_skill == None:
        return {"error": "User skill not found."}, 404

    try:
        db.session.delete(user_skill)
        db.session.commit()
        return {"message": "User skill deleted successfully."}, 200
    except:
        db.session.rollback()
        return {"error": "Something went wrong while deleting the user skill."}, 500

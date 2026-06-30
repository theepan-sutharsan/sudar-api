from app.extensions import db
from app.models.skill_model import Skill

def create_skill(data):
    errors = []

    if not data.get("skill_name"):
        errors.append("skill_name is required.")
    else:
        check = Skill.query.filter(Skill.skill_name == data["skill_name"]).first()
        if check != None:
            errors.append("skill_name already exists.")

    if len(errors) > 0:
        return {"errors": errors}, 400

    try:
        skill = Skill()
        skill.skill_name = data["skill_name"]
        skill.category = data.get("category")

        db.session.add(skill)
        db.session.commit()
        return {"message": "Skill created successfully.", "skill": skill.to_dict()}, 201
    except:
        db.session.rollback()
        return {"error": "Something went wrong while creating the skill."}, 500


def get_skills(search=None, category=None):
    query = Skill.query

    if search:
        query = query.filter(Skill.skill_name.ilike("%" + search + "%"))
    if category:
        query = query.filter(Skill.category.ilike("%" + category + "%"))

    skills = query.order_by(Skill.skill_name.asc()).all()

    skill_list = []
    for s in skills:
        skill_list.append(s.to_dict())

    return {"skills": skill_list}, 200


def get_skill(skill_id):
    skill = Skill.query.get(skill_id)
    if skill == None:
        return {"error": "Skill not found."}, 404
    return {"skill": skill.to_dict()}, 200


def update_skill(skill_id, data):
    skill = Skill.query.get(skill_id)
    if skill == None:
        return {"error": "Skill not found."}, 404

    if "skill_name" in data and data["skill_name"]:
        check = Skill.query.filter(Skill.skill_name == data["skill_name"], Skill.skill_id != skill_id).first()
        if check != None:
            return {"errors": ["skill_name already exists."]}, 400

    try:
        if "skill_name" in data:
            skill.skill_name = data["skill_name"]
        if "category" in data:
            skill.category = data["category"]

        db.session.commit()
        return {"message": "Skill updated successfully.", "skill": skill.to_dict()}, 200
    except:
        db.session.rollback()
        return {"error": "Something went wrong while updating the skill."}, 500


def delete_skill(skill_id):
    skill = Skill.query.get(skill_id)
    if skill == None:
        return {"error": "Skill not found."}, 404

    try:
        db.session.delete(skill)
        db.session.commit()
        return {"message": "Skill deleted successfully."}, 200
    except:
        db.session.rollback()
        return {"error": "Something went wrong while deleting the skill."}, 500

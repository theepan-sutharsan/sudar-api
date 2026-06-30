from app.extensions import db
from app.models.swap_request_model import SwapRequest
from app.models.user_skill_model import UserSkill
from app.models.user_model import User

def create_swap_request(data):
    errors = []

    if not data.get("sender_id"):
        errors.append("sender_id is required.")
    else:
        sender = User.query.get(data["sender_id"])
        if sender == None:
            errors.append("sender_id does not match an existing user.")

    if not data.get("reciver_id"):
        errors.append("reciver_id is required.")
    else:
        reciver = User.query.get(data["reciver_id"])
        if reciver == None:
            errors.append("reciver_id does not match an existing user.")

    if data.get("sender_id") and data.get("reciver_id"):
        if data["sender_id"] == data["reciver_id"]:
            errors.append("sender_id and reciver_id cannot be the same user.")

    offered_skill = None
    wanted_skill = None

    if not data.get("offter_skill_id"):
        errors.append("offter_skill_id is required.")
    else:
        offered_skill = UserSkill.query.get(data["offter_skill_id"])
        if offered_skill == None:
            errors.append("offter_skill_id does not match an existing user skill.")
        elif offered_skill.type != "offer":
            errors.append("offter_skill_id must be type offer.")
        elif data.get("sender_id") and offered_skill.user_id != data["sender_id"]:
            errors.append("offter_skill_id must belong to the sender.")

    if not data.get("wanted_skill_id"):
        errors.append("wanted_skill_id is required.")
    else:
        wanted_skill = UserSkill.query.get(data["wanted_skill_id"])
        if wanted_skill == None:
            errors.append("wanted_skill_id does not match an existing user skill.")
        elif wanted_skill.type != "offer":
            errors.append("wanted_skill_id must be a skill the receiver is offering.")
        elif data.get("reciver_id") and wanted_skill.user_id != data["reciver_id"]:
            errors.append("wanted_skill_id must belong to the receiver.")

    if len(errors) > 0:
        return {"errors": errors}, 400

    try:
        swap_request = SwapRequest()
        swap_request.sender_id = data["sender_id"]
        swap_request.reciver_id = data["reciver_id"]
        swap_request.offter_skill_id = data["offter_skill_id"]
        swap_request.wanted_skill_id = data["wanted_skill_id"]
        swap_request.status = "pending"

        db.session.add(swap_request)
        db.session.commit()
        return {"message": "Swap request sent successfully.", "swap_request": swap_request.to_dict()}, 201
    except:
        db.session.rollback()
        return {"error": "Something went wrong while sending the swap request."}, 500


def get_swap_requests(sender_id=None, reciver_id=None, status=None):
    query = SwapRequest.query

    if sender_id:
        query = query.filter(SwapRequest.sender_id == sender_id)
    if reciver_id:
        query = query.filter(SwapRequest.reciver_id == reciver_id)
    if status:
        query = query.filter(SwapRequest.status == status)

    requests = query.order_by(SwapRequest.request_date.desc()).all()

    result = []
    for r in requests:
        result.append(r.to_dict())

    return {"swap_requests": result}, 200


def get_swap_request(request_id):
    swap_request = SwapRequest.query.get(request_id)
    if swap_request == None:
        return {"error": "Swap request not found."}, 404
    return {"swap_request": swap_request.to_dict()}, 200


def update_swap_request_status(request_id, data, acting_user_id=None):
    swap_request = SwapRequest.query.get(request_id)
    if swap_request == None:
        return {"error": "Swap request not found."}, 404

    new_status = data.get("status")
    if not new_status:
        return {"errors": ["status is required."]}, 400
    if new_status != "pending" and new_status != "accepted" and new_status != "declined":
        return {"errors": ["status must be pending, accepted or declined."]}, 400

    if swap_request.status != "pending":
        return {"error": "This swap request has already been responded to."}, 400

    if acting_user_id != None:
        if swap_request.reciver_id != acting_user_id:
            return {"error": "Only the receiver can accept or decline this request."}, 403

    try:
        swap_request.status = new_status
        db.session.commit()
        msg = "Swap request " + new_status + " successfully."
        return {"message": msg, "swap_request": swap_request.to_dict()}, 200
    except:
        db.session.rollback()
        return {"error": "Something went wrong while updating the swap request."}, 500


def delete_swap_request(request_id):
    swap_request = SwapRequest.query.get(request_id)
    if swap_request == None:
        return {"error": "Swap request not found."}, 404

    try:
        db.session.delete(swap_request)
        db.session.commit()
        return {"message": "Swap request deleted successfully."}, 200
    except:
        db.session.rollback()
        return {"error": "Something went wrong while deleting the swap request."}, 500

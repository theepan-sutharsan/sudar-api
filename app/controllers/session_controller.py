from datetime import datetime
from app.extensions import db
from app.models.session_model import Session
from app.models.swap_request_model import SwapRequest

def create_session(data):
    errors = []

    request_id = data.get("request_id")
    swap_request = None

    if not request_id:
        errors.append("request_id is required.")
    else:
        swap_request = SwapRequest.query.get(request_id)
        if swap_request == None:
            errors.append("request_id does not match an existing swap request.")
        elif swap_request.status != "accepted":
            errors.append("Session can only be scheduled for accepted swap request.")
        elif swap_request.session != None:
            errors.append("This swap request already has a session.")

    if not data.get("session_date"):
        errors.append("session_date is required (YYYY-MM-DD).")
    else:
        try:
            datetime.strptime(data["session_date"], "%Y-%m-%d")
        except ValueError:
            errors.append("session_date must be YYYY-MM-DD format.")

    if not data.get("session_time"):
        errors.append("session_time is required (HH:MM).")
    else:
        try:
            datetime.strptime(data["session_time"], "%H:%M")
        except ValueError:
            errors.append("session_time must be HH:MM format.")

    if len(errors) > 0:
        return {"errors": errors}, 400

    try:
        session_date = datetime.strptime(data["session_date"], "%Y-%m-%d").date()
        session_time = datetime.strptime(data["session_time"], "%H:%M").time()

        session = Session()
        session.request_id = data["request_id"]
        session.session_date = session_date
        session.session_time = session_time
        session.meeting_link = data.get("meeting_link")
        session.status = "scheduled"

        db.session.add(session)
        db.session.commit()
        return {"message": "Session scheduled successfully.", "session": session.to_dict()}, 201
    except:
        db.session.rollback()
        return {"error": "Something went wrong while scheduling the session."}, 500


def get_sessions(user_id=None, status=None):
    query = Session.query.join(SwapRequest)

    if user_id:
        query = query.filter((SwapRequest.sender_id == user_id) | (SwapRequest.reciver_id == user_id))
    if status:
        query = query.filter(Session.status == status)

    sessions = query.order_by(Session.session_date.asc(), Session.session_time.asc()).all()

    result = []
    for s in sessions:
        result.append(s.to_dict())

    return {"sessions": result}, 200


def get_session(session_id):
    session = Session.query.get(session_id)
    if session == None:
        return {"error": "Session not found."}, 404
    return {"session": session.to_dict()}, 200


def update_session(session_id, data):
    session = Session.query.get(session_id)
    if session == None:
        return {"error": "Session not found."}, 404

    if "status" in data:
        st = data["status"]
        if st != "scheduled" and st != "completed" and st != "cancelled":
            return {"errors": ["status must be scheduled, completed or cancelled."]}, 400

    try:
        if "session_date" in data:
            session.session_date = datetime.strptime(data["session_date"], "%Y-%m-%d").date()
        if "session_time" in data:
            session.session_time = datetime.strptime(data["session_time"], "%H:%M").time()
        if "meeting_link" in data:
            session.meeting_link = data["meeting_link"]
        if "status" in data:
            session.status = data["status"]

        db.session.commit()
        return {"message": "Session updated successfully.", "session": session.to_dict()}, 200
    except ValueError:
        return {"errors": ["Invalid date or time format."]}, 400
    except:
        db.session.rollback()
        return {"error": "Something went wrong while updating the session."}, 500


def delete_session(session_id):
    session = Session.query.get(session_id)
    if session == None:
        return {"error": "Session not found."}, 404

    try:
        db.session.delete(session)
        db.session.commit()
        return {"message": "Session deleted successfully."}, 200
    except:
        db.session.rollback()
        return {"error": "Something went wrong while deleting the session."}, 500

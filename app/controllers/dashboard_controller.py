from app.models.user_model import User
from app.models.user_skill_model import UserSkill
from app.models.swap_request_model import SwapRequest
from app.models.session_model import Session

def get_dashboard(user_id):
    user = User.query.get(user_id)
    if user == None:
        return {"error": "User not found."}, 404

    my_offers = UserSkill.query.filter_by(user_id=user_id, type="offer").all()
    my_wanted = UserSkill.query.filter_by(user_id=user_id, type="wanted").all()

    requests_sent = SwapRequest.query.filter_by(sender_id=user_id).order_by(SwapRequest.request_date.desc()).all()
    requests_received = SwapRequest.query.filter_by(reciver_id=user_id).order_by(SwapRequest.request_date.desc()).all()

    confirmed_sessions = Session.query.join(SwapRequest).filter(
        (SwapRequest.sender_id == user_id) | (SwapRequest.reciver_id == user_id)
    ).order_by(Session.session_date.asc(), Session.session_time.asc()).all()

    offers_list = []
    for s in my_offers:
        offers_list.append(s.to_dict())

    wanted_list = []
    for s in my_wanted:
        wanted_list.append(s.to_dict())

    sent_list = []
    for r in requests_sent:
        sent_list.append(r.to_dict())

    received_list = []
    for r in requests_received:
        received_list.append(r.to_dict())

    sessions_list = []
    for s in confirmed_sessions:
        sessions_list.append(s.to_dict())

    return {
        "user": user.to_dict(),
        "my_offers": offers_list,
        "my_wanted": wanted_list,
        "requests_sent": sent_list,
        "requests_received": received_list,
        "confirmed_sessions": sessions_list
    }, 200

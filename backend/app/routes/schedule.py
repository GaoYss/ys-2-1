from flask import Blueprint, jsonify, request

from app.data.store import store
from app.services.scheduler import enrich_session, generate_schedule


schedule_bp = Blueprint("schedule", __name__)


@schedule_bp.get("")
def list_schedule():
    return jsonify([enrich_session(item) for item in store.schedule])


@schedule_bp.get("/conflicts")
def list_conflicts():
    return jsonify(store.schedule_conflicts)


@schedule_bp.post("/generate")
def generate():
    payload = request.get_json() or {}
    clear_first = payload.get("clear_first", True)
    if isinstance(clear_first, str):
        clear_first = clear_first.lower() in ("true", "1", "yes")
    result = generate_schedule(
        class_id=payload.get("class_id"),
        days=int(payload.get("days", 8)),
        clear_first=clear_first,
    )
    return (
        jsonify(
            {
                "generated": [enrich_session(item) for item in result["generated"]],
                "conflicts": result["conflicts"],
                "cleared": result["cleared"],
            }
        ),
        201,
    )


@schedule_bp.post("/clear")
def clear():
    payload = request.get_json() or {}
    class_id = payload.get("class_id")
    store.clear_schedule(class_id=class_id)
    return jsonify({"success": True, "class_id": class_id})

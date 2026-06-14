from datetime import date, timedelta

from app.data.store import store


TIME_SLOTS = ["09:00-11:00", "14:00-16:00", "19:00-21:00"]


def _build_occupied_index(existing_schedule):
    teacher_index = {}
    room_index = {}
    for item in existing_schedule:
        key = (item["date"], item["time"])
        teacher_key = (*key, item["teacher"])
        room_key = (*key, item["room"])
        if teacher_key not in teacher_index:
            teacher_index[teacher_key] = []
        teacher_index[teacher_key].append(item)
        if room_key not in room_index:
            room_index[room_key] = []
        room_index[room_key].append(item)
    return teacher_index, room_index


def _check_conflicts(session, teacher_index, room_index):
    key = (session["date"], session["time"])
    teacher_key = (*key, session["teacher"])
    room_key = (*key, session["room"])
    reasons = []

    if teacher_key in teacher_index and teacher_index[teacher_key]:
        conflicting = teacher_index[teacher_key][0]
        training_class = next(
            (c for c in store.classes if c["id"] == conflicting["class_id"]), None
        )
        class_name = training_class["name"] if training_class else "未知班级"
        reasons.append(
            f"教师 {session['teacher']} 在 {session['date']} {session['time']} 已安排「{class_name}」"
        )

    if room_key in room_index and room_index[room_key]:
        conflicting = room_index[room_key][0]
        training_class = next(
            (c for c in store.classes if c["id"] == conflicting["class_id"]), None
        )
        class_name = training_class["name"] if training_class else "未知班级"
        reasons.append(
            f"教室 {session['room']} 在 {session['date']} {session['time']} 已安排「{class_name}」"
        )

    return reasons


def generate_schedule(class_id=None, days=10, clear_first=True):
    classes = store.classes
    if class_id:
        classes = [item for item in classes if item["id"] == int(class_id)]

    if not classes:
        store.schedule_conflicts = []
        return {"generated": [], "conflicts": [], "cleared": 0}

    cleared_count = 0
    if clear_first:
        if class_id:
            cleared_count = len(
                [s for s in store.schedule if s["class_id"] == int(class_id)]
            )
        else:
            cleared_count = len(store.schedule)
        store.clear_schedule(class_id=class_id)

    generated = []
    conflicts = []
    cursor = date.today() + timedelta(days=1)
    course_index = 0
    attempts = 0
    max_attempts = days * 30

    teacher_index, room_index = _build_occupied_index(store.schedule)

    while len(generated) < days and attempts < max_attempts:
        if cursor.weekday() < 5:
            for training_class in classes:
                if len(generated) >= days:
                    break
                course = store.courses[course_index % len(store.courses)]
                time_slot = TIME_SLOTS[course_index % len(TIME_SLOTS)]
                session = {
                    "id": store.next_id("schedule"),
                    "class_id": training_class["id"],
                    "course_id": course["id"],
                    "date": cursor.isoformat(),
                    "time": time_slot,
                    "room": training_class["room"],
                    "teacher": training_class["teacher"],
                }

                reasons = _check_conflicts(session, teacher_index, room_index)
                if reasons:
                    conflicts.append(
                        {
                            "class_id": training_class["id"],
                            "class_name": training_class["name"],
                            "course_id": course["id"],
                            "course_title": course["title"],
                            "date": session["date"],
                            "time": session["time"],
                            "room": session["room"],
                            "teacher": session["teacher"],
                            "reasons": reasons,
                        }
                    )
                else:
                    store.schedule.append(session)
                    generated.append(session)
                    key = (session["date"], session["time"])
                    teacher_key = (*key, session["teacher"])
                    room_key = (*key, session["room"])
                    if teacher_key not in teacher_index:
                        teacher_index[teacher_key] = []
                    teacher_index[teacher_key].append(session)
                    if room_key not in room_index:
                        room_index[room_key] = []
                    room_index[room_key].append(session)

                course_index += 1
                attempts += 1
        cursor += timedelta(days=1)
        if cursor - (date.today() + timedelta(days=1)) > timedelta(days=365):
            break

    if class_id is None:
        store.schedule_conflicts = conflicts
    else:
        store.schedule_conflicts = [
            item
            for item in store.schedule_conflicts
            if item.get("class_id") != int(class_id)
        ] + conflicts

    return {
        "generated": generated,
        "conflicts": conflicts,
        "cleared": cleared_count,
    }


def enrich_session(session):
    training_class = next(
        (item for item in store.classes if item["id"] == session["class_id"]), None
    )
    course = next((item for item in store.courses if item["id"] == session["course_id"]), None)
    return {
        **session,
        "class_name": training_class["name"] if training_class else "未知班级",
        "course_title": course["title"] if course else "未知课程",
        "duration": course["duration"] if course else 0,
    }

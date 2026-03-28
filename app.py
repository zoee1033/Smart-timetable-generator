from flask import Flask, render_template, jsonify
import random

app = Flask(__name__)

# --- CONFIGURATION ---
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
SLOTS = ["08:00-09:00", "09:00-10:00", "10:00-10:15 (Break)", "10:15-11:15", "11:15-12:15", "12:15-01:00 (Lunch)", "01:00-02:00"]
SECTIONS = ["A", "B", "C", "D"]

SUBJECT_CONFIG = {
    "Mathematics": {"t": "Dr. Smith", "r": "101", "target": 4, "type": "theory"},
    "Physics": {"t": "Prof. Jones", "r": "102", "target": 4, "type": "theory"},
    "Data Structures": {"t": "Dr. Alan", "r": "103", "target": 3, "type": "theory"},
    "Electronics": {"t": "Mr. Tesla", "r": "104", "target": 2, "type": "theory"},
    "AI Lab": {"t": "Dr. Turing", "r": "Lab 1", "target": 1, "type": "lab"},
    "Hardware Lab": {"t": "Engr. Watt", "r": "Lab 2", "target": 1, "type": "lab"},
    "Skill Development": {"t": "Trainer X", "r": "Auditorium", "target": 2, "type": "special"},
    "Mentor-Mentee": {"t": "Dept Faculty", "r": "HOD Room", "target": 1, "type": "special"}
}

def generate_timetable():
    timetable = {sec: {day: {slot: None for slot in SLOTS} for day in DAYS} for sec in SECTIONS}
    section_quotas = {sec: {sub: 0 for sub in SUBJECT_CONFIG} for sec in SECTIONS}

    for day in DAYS:
        for i, slot in enumerate(SLOTS):
            # 1. Handle Breaks and Lunch
            if "Break" in slot or "Lunch" in slot:
                label = "☕ BREAK" if "Break" in slot else "🍴 LUNCH"
                for sec in SECTIONS:
                    timetable[sec][day][slot] = {"sub": label, "t": "-", "r": "-", "type": "break"}
                continue
            
            busy_teachers = set()
            busy_rooms = set()
            is_morning = i < SLOTS.index("12:15-01:00 (Lunch)")

            for sec in SECTIONS:
                # Skip if already filled (e.g., by a 2-hour lab)
                if timetable[sec][day][slot] is not None:
                    cell = timetable[sec][day][slot]
                    if cell['t'] != '-': 
                        busy_teachers.add(cell['t'])
                        busy_rooms.add(cell['r'])
                    continue

                # 2. Find available subjects for this section
                available = [sub for sub, info in SUBJECT_CONFIG.items() 
                            if section_quotas[sec][sub] < info["target"]]
                
                # Prevent same subject twice in one day
                available = [sub for sub in available if not any(timetable[sec][day][s] and timetable[sec][day][s]["sub"] == sub for s in SLOTS)]
                
                random.shuffle(available)
                assigned = False

                for sub in available:
                    info = SUBJECT_CONFIG[sub]
                    
                    # Check Teacher/Room availability
                    if info["t"] not in busy_teachers and info["r"] not in busy_rooms:
                        # Lab Logic
                        if info["type"] == "lab":
                            if i + 1 < len(SLOTS) and "Break" not in SLOTS[i+1] and "Lunch" not in SLOTS[i+1]:
                                lab_data = {"sub": sub, "t": info["t"], "r": info["r"], "type": "lab"}
                                timetable[sec][day][slot] = lab_data
                                timetable[sec][day][SLOTS[i+1]] = lab_data
                                busy_teachers.add(info["t"])
                                busy_rooms.add(info["r"])
                                section_quotas[sec][sub] += 1
                                assigned = True
                                break
                        # Theory Logic
                        else:
                            timetable[sec][day][slot] = {"sub": sub, "t": info["t"], "r": info["r"], "type": info["type"]}
                            busy_teachers.add(info["t"])
                            busy_rooms.add(info["r"])
                            section_quotas[sec][sub] += 1
                            assigned = True
                            break

                # 3. Mandatory Morning Check & Fallback
                if not assigned:
                    if is_morning:
                        # If it's morning and no core subject fit, assign an "Upskilling" workshop
                        timetable[sec][day][slot] = {"sub": "Upskilling Workshop", "t": "Expert", "r": "Seminar Hall", "type": "special"}
                    else:
                        # Afternoon can be more relaxed
                        timetable[sec][day][slot] = {"sub": "Project / Research", "t": "-", "r": "Library", "type": "study"}
                    
    return timetable

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/generate')
def get_timetable():
    data = generate_timetable()
    return jsonify({"sections": SECTIONS, "days": DAYS, "slots": SLOTS, "data": data})

if __name__ == '__main__':
    app.run(debug=True)
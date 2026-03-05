from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO, emit
import xml.etree.ElementTree as ET
import threading
import time
from datetime import datetime
from collections import defaultdict

app = Flask(__name__)
socketio = SocketIO(app)

NS = {"e": "http://schemas.microsoft.com/win/2004/08/events/event"}

logs = []
scenario_running = False
scenario_paused = False
student_count = 0
stream_thread = None

# ---------------------------
# PARSE WINDOWS EVENT LOG XML
# ---------------------------

def parse_xml(file):

    tree = ET.parse(file)
    root = tree.getroot()

    parsed = []

    # Try with namespace first
    events = root.findall("e:Event", NS)
    if not events:
        # Try without namespace
        events = root.findall("Event")

    for event in events:

        # Try with namespace
        system = event.find("e:System", NS)
        if system is None:
            system = event.find("System")

        event_id = system.find("e:EventID", NS)
        if event_id is None:
            event_id = system.find("EventID")
        event_id = event_id.text

        time_created = system.find("e:TimeCreated", NS)
        if time_created is None:
            time_created = system.find("TimeCreated")
        time_created = time_created.attrib["SystemTime"]

        computer = system.find("e:Computer", NS)
        if computer is None:
            computer = system.find("Computer")
        computer = computer.text

        channel = system.find("e:Channel", NS)
        if channel is None:
            channel = system.find("Channel")
        channel = channel.text if channel is not None else "Security"

        data = {}

        eventdata = event.find("e:EventData", NS)
        if eventdata is None:
            eventdata = event.find("EventData")

        if eventdata is not None:
            for d in eventdata.findall("e:Data", NS):
                name = d.attrib.get("Name")
                value = d.text
                data[name] = value
            if not data:
                for d in eventdata.findall("Data"):
                    name = d.attrib.get("Name")
                    value = d.text
                    data[name] = value

        parsed.append({
            "time": time_created,
            "event_id": event_id,
            "computer": computer,
            "channel": channel,
            "data": data
        })

    return parsed


# ---------------------------
# LOAD ALL LOGS
# ---------------------------

def load_logs(scenario="1"):
    global logs
    print(f"Loading logs for scenario {scenario}...")
    
    if scenario == "2":
        logs = (
            parse_xml("security_scenario2.xml") +
            parse_xml("sysmon_scenario2.xml") +
            parse_xml("system_scenario2.xml")
        )
    else:
        logs = (
            parse_xml("security_demo.xml") +
            parse_xml("sysmon_demo.xml") +
            parse_xml("system_demo.xml")
        )
    
    logs.sort(key=lambda x: x["time"])
    print(f"Loaded {len(logs)} total events")


# ---------------------------
# ALERT RULES
# ---------------------------

def detect_alert(log):
    # Detection engine disabled - students must flag events manually
    # This function only returns None to maintain compatibility
    return None, None, "INFO"


# ---------------------------
# STREAM EVENTS
# ---------------------------

def stream_logs():
    global scenario_running, scenario_paused

    print(f"Starting stream with {len(logs)} events...")
    
    time.sleep(3)

    for idx, log in enumerate(logs):
        if not scenario_running:
            print("Scenario stopped")
            break

        while scenario_paused:
            time.sleep(0.5)
            if not scenario_running:
                break

        if not scenario_running:
            break

        alert, mitre, severity = detect_alert(log)

        print(f"Streaming: {log['event_id']} at {log['time']}")

        socketio.emit("event", {
            "id": idx,
            "time": log["time"],
            "event_id": log["event_id"],
            "computer": log["computer"],
            "channel": log["channel"],
            "data": log["data"],
            "alert": alert,
            "mitre": mitre,
            "severity": severity
        })
        
        if idx < 10:
            time.sleep(3)
        else:
            time.sleep(2)


# ---------------------------
# WEB ROUTE
# ---------------------------

@app.route("/")
def index():
    return render_template("role_select.html")

@app.route("/scenario1")
def scenario1():
    return render_template("dashboard.html", scenario="1")

@app.route("/scenario2")
def scenario2():
    return render_template("dashboard.html", scenario="2")

@socketio.on('connect')
def handle_connect():
    print("Client connected")

@socketio.on('mentor_connect')
def handle_mentor_connect():
    global student_count
    print("Mentor connected")
    socketio.emit('student_count', {'count': student_count})

@socketio.on('mentor_start')
def handle_mentor_start():
    global scenario_running, scenario_paused, stream_thread
    if not scenario_running:
        scenario_running = True
        scenario_paused = False
        print("Mentor started scenario")
        stream_thread = threading.Thread(target=stream_logs)
        stream_thread.start()

@socketio.on('mentor_pause')
def handle_mentor_pause():
    global scenario_paused
    scenario_paused = True
    print("Mentor paused scenario")

@socketio.on('mentor_resume')
def handle_mentor_resume():
    global scenario_paused
    scenario_paused = False
    print("Mentor resumed scenario")

@socketio.on('mentor_stop')
def handle_mentor_stop():
    global scenario_running, scenario_paused
    scenario_running = False
    scenario_paused = False
    print("Mentor stopped scenario")

@socketio.on('mentor_reset')
def handle_mentor_reset():
    global scenario_running, scenario_paused
    scenario_running = False
    scenario_paused = False
    print("Mentor reset scenario")

@socketio.on('student_connect')
def handle_student_connect(data):
    global student_count, scenario_running, scenario_paused, stream_thread, logs
    scenario = data.get('scenario', '1')
    print(f"Student connected to scenario {scenario}")
    
    # Load and start streaming immediately
    if not scenario_running:
        load_logs(scenario)
        scenario_running = True
        scenario_paused = False
        stream_thread = threading.Thread(target=stream_logs)
        stream_thread.daemon = True
        stream_thread.start()
        print("Started streaming thread")

@socketio.on('disconnect')
def handle_disconnect():
    print("Client disconnected")

@socketio.on('response')
def handle_response(data):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] Event {data['event_id']} | Action: {data['action']}\n"
    with open("student_responses.log", "a") as f:
        f.write(log_entry)
    print(f"Student response: {data['action']} for Event {data['event_id']}")

@socketio.on('flag')
def handle_flag(data):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] Event {data['event_id']} | Flagged as: {data['severity']}\n"
    with open("student_flags.log", "a") as f:
        f.write(log_entry)
    print(f"Student flagged Event {data['event_id']} as {data['severity']}")
    socketio.emit('student_flag', data, broadcast=True)

@socketio.on('containment')
def handle_containment(data):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] Host: {data['computer']} | Containment: {data['action']}\n"
    with open("containment_actions.log", "a") as f:
        f.write(log_entry)
    print(f"Containment action: {data['action']} on {data['computer']}")
    socketio.emit('student_containment', data, broadcast=True)


if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000)

# Mini SOC Simulator - Security Operations Center Training Platform

A professional web-based SOC monitoring system designed for cybersecurity training. Students act as SOC Level 1 analysts to detect, investigate, and respond to real-world attack scenarios.

---

## 🎯 Project Overview

This simulator provides hands-on experience with:
- Real-time SIEM log monitoring
- Windows Event Log analysis (Security, Sysmon, System)
- Attack chain reconstruction
- MITRE ATT&CK framework mapping
- Incident response workflows
- Threat containment procedures
- Two realistic attack scenarios

---

## 📁 Project Structure

```
soc_live_dashboard/
│
├── server.py                      # Flask backend with WebSocket streaming
├── requirements.txt               # Python dependencies
├── README.md                      # This file
│
├── Scenario 1 - Data Exfiltration:
│   ├── security_demo.xml          # Security event logs (16 events)
│   ├── sysmon_demo.xml            # Sysmon operational logs (16 events)
│   ├── system_demo.xml            # System service logs (12 events)
│   └── SCENARIO1_GUIDE.txt        # Attack timeline and IoCs
│
├── Scenario 2 - Ransomware:
│   ├── security_scenario2.xml     # Security event logs
│   ├── sysmon_scenario2.xml       # Sysmon operational logs
│   ├── system_scenario2.xml       # System service logs
│   └── SCENARIO2_GUIDE.txt        # Attack timeline and IoCs
│
├── templates/
│   ├── role_select.html           # Scenario selection page
│   ├── dashboard.html             # SOC dashboard interface
│   └── mentor.html                # Mentor control dashboard
│
└── Generated Files (after running):
    ├── student_responses.log      # Student investigation actions
    ├── student_flags.log          # Event severity assessments
    └── containment_actions.log    # Incident response actions
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.7+
- Modern web browser (Chrome, Firefox, Edge)

### Installation

1. **Install Dependencies**
```bash
pip install flask flask-socketio eventlet
```

Or use requirements file:
```bash
pip install -r requirements.txt
```

2. **Run the Server**
```bash
python server.py
```

3. **Access Dashboard**
Open browser and navigate to:
```
http://localhost:5000
```

4. **Select Attack Scenario**
- **Scenario 1**: Data Exfiltration Attack (SRV-DC01.corp.local)
- **Scenario 2**: Ransomware Attack (WKS-FIN02.corp.local)

5. **Start Monitoring**
Click "Start Monitoring" to begin log streaming

For network access (multiple students):
```
http://YOUR-IP-ADDRESS:5000
```

---

## 📊 Dashboard Features

### Scenario Selection Screen

**Two Attack Scenarios:**
1. **Scenario 1: Data Exfiltration**
   - Host: SRV-DC01.corp.local
   - Attack: Brute force → Compromise → Exfiltration
   - Duration: 14 minutes
   - Difficulty: Moderate

2. **Scenario 2: Ransomware Attack**
   - Host: WKS-FIN02.corp.local
   - Attack: Compromise → Defense Evasion → Encryption
   - Duration: 10 minutes
   - Difficulty: Moderate-High

### Main Dashboard Interface

**Top Statistics Bar:**
- Total Events: Real-time event counter
- Alerts: Student-flagged events
- Critical: Critical severity flags
- Status: Live streaming indicator

**Three-Panel Layout:**

1. **Left Panel - Active Alerts**
   - Student-flagged events
   - Click to investigate
   - Shows last 8 flags

2. **Center Panel - Live Event Stream**
   - All events displayed chronologically
   - Raw Windows Event Logs
   - Action buttons (Investigate, Flag)

3. **Right Panel - Investigation & Tools**
   - Investigation workspace
   - Related events timeline
   - Containment options
   - Investigation questions

---

## 🔍 Event Types & Detection Rules

### Security Logs (Channel: Security)

| Event ID | Description | Alert | Severity | MITRE |
|----------|-------------|-------|----------|-------|
| 4625 | Failed Login | FAILED LOGIN ATTEMPT | HIGH | T1110 - Brute Force |
| 4624 | Successful Login | SUCCESSFUL LOGIN | MEDIUM | - |
| 4672 | Special Privileges | ADMIN PRIVILEGES ASSIGNED | CRITICAL | T1078 - Valid Accounts |
| 5140 | Network Share Access | SMB SHARE ACCESS | HIGH | T1021.002 - SMB/Windows Admin Shares |
| 4634 | Logoff | - | INFO | - |

### Sysmon Logs (Channel: Microsoft-Windows-Sysmon/Operational)

| Event ID | Description | Alert | Severity | MITRE |
|----------|-------------|-------|----------|-------|
| 1 | Process Creation | RECON COMMANDS EXECUTED | CRITICAL | T1087 - Account Discovery |
| 1 | Process Creation | ARCHIVE CREATED | CRITICAL | T1560 - Archive Collected Data |
| 3 | Network Connection | OUTBOUND TRAFFIC TO SUSPICIOUS IP | CRITICAL | T1041 - Exfiltration Over C2 Channel |
| 11 | File Created | SUSPICIOUS FILE CREATED | HIGH | T1560 - Archive Collected Data |

**Detection Keywords:**
- `whoami`, `net user`, `net group` → Reconnaissance
- `rar.exe`, `data.rar` → Archive creation
- IP `185.220.101.45` → Suspicious destination

### System Logs (Channel: System)

| Event ID | Description | Alert | Severity |
|----------|-------------|-------|----------|
| 7036 | Service State Change | - | INFO |

---

## 🎓 Attack Scenarios

### Scenario 1: Data Exfiltration Attack
**Host:** SRV-DC01.corp.local  
**Duration:** 14 minutes (10:01 - 10:15)

**Attack Timeline:**
1. **Initial Access** - Brute force (4x failed logins)
2. **Compromise** - Successful administrator login
3. **Privilege Escalation** - Special privileges assigned
4. **Reconnaissance** - whoami, net user, net group commands
5. **Lateral Movement** - SMB admin share access (C$)
6. **Data Collection** - Archive creation (data.rar)
7. **Exfiltration** - Outbound connection to 185.220.101.45

**Key IoCs:**
- Attacker IP: 192.168.1.105
- Compromised Account: administrator
- Exfiltration IP: 185.220.101.45
- Stolen Data: C:\Temp\data.rar

**MITRE ATT&CK:**
- T1110 - Brute Force
- T1078 - Valid Accounts
- T1087 - Account Discovery
- T1021.002 - SMB/Windows Admin Shares
- T1560 - Archive Collected Data
- T1041 - Exfiltration Over C2 Channel

---

### Scenario 2: Ransomware Attack
**Host:** WKS-FIN02.corp.local  
**Duration:** 10 minutes (09:15 - 09:25)

**Attack Timeline:**
1. **Initial Compromise** - Compromised jsmith account
2. **Privilege Escalation** - Backup/Restore privileges
3. **Defense Evasion** - Shadow copy deletion (vssadmin)
4. **Defense Evasion** - Backup deletion (wbadmin)
5. **Malware Execution** - encrypt.exe launched
6. **File Encryption** - Files encrypted with .locked extension
7. **Ransom Note** - RANSOM_NOTE.txt deployed
8. **C2 Communication** - Connection to 198.51.100.77

**Key IoCs:**
- Attacker IP: 203.0.113.45
- Compromised Account: jsmith
- Malware: C:\Users\jsmith\AppData\Local\Temp\encrypt.exe
- C2 Server: 198.51.100.77:8443
- Encrypted Files: *.locked extension

**MITRE ATT&CK:**
- T1078 - Valid Accounts
- T1490 - Inhibit System Recovery
- T1486 - Data Encrypted for Impact
- T1071 - Application Layer Protocol
- T1021.002 - SMB/Windows Admin Shares

---

## 🛡️ Student Workflow

### 1. Select Scenario
- Choose between Data Exfiltration or Ransomware
- Each scenario has different attack patterns

### 2. Monitor Events
- Watch live event stream
- Look for suspicious patterns
- No automatic alerts - manual analysis required

### 3. Investigate Events
**Method 1: Click "Investigate" button**
- Opens investigation panel
- Shows related events in 15-minute window
- Displays both suspicious and normal activity

**Method 2: Double-click any log**
- Opens detailed event properties
- Shows all event data fields
- Includes flag options

### 4. Flag Suspicious Events
When viewing event details:
- Select severity: LOW | MEDIUM | HIGH | CRITICAL
- Provide reason for flagging
- Optional: Add MITRE ATT&CK technique
- Logged to `student_flags.log`

### 5. Reconstruct Attack Chain
Investigation panel shows:
- Related events in time window
- Both alerts and normal activity
- Chronological sequence
- Event IDs and timestamps

### 6. Answer Investigation Questions
Click "Investigation Questions" to see:
- 17 guided questions
- Initial compromise analysis
- Attacker activity identification
- Data exfiltration detection
- Response recommendations

### 7. Contain Threat
Click "Contain Threat" button to select:
- **Isolate Host from Network** - Network quarantine
- **Terminate Malicious Process** - Kill running threats
- **Disable Compromised Account** - Lock user account
- **Block Source IP Address** - Firewall rule
- **Remove Persistence Mechanism** - Clean registry/services

All actions logged to `containment_actions.log`

---

## 📝 Log Files Generated

### student_responses.log
Records investigation actions:
```
[2024-01-15 10:20:15] Event 4625 | Action: Investigate
[2024-01-15 10:21:30] Event 4672 | Action: Escalate
```

### student_flags.log
Records severity assessments:
```
[2024-01-15 10:22:45] Event 4625 | Flagged as: HIGH
[2024-01-15 10:23:10] Event 4672 | Flagged as: CRITICAL
```

### containment_actions.log
Records incident response:
```
[2024-01-15 10:25:00] Host: SRV-DC01.corp.local | Containment: Isolate Host
[2024-01-15 10:25:30] Host: SRV-DC01.corp.local | Containment: Disable User
```

---

## 🎯 Learning Objectives

Students will learn to:

1. **Identify Attack Patterns**
   - Brute force indicators
   - Privilege escalation signs
   - Reconnaissance activity
   - Data exfiltration techniques
   - Ransomware behavior
   - Defense evasion tactics

2. **Use MITRE ATT&CK Framework**
   - Map events to tactics
   - Understand attack techniques
   - Follow kill chain methodology
   - Identify TTP patterns

3. **Perform SOC Analysis**
   - Distinguish real threats from noise
   - Prioritize events by severity
   - Reconstruct attack timelines
   - Document findings
   - Manual log analysis (no automatic alerts)

4. **Execute Incident Response**
   - Choose appropriate containment
   - Follow escalation procedures
   - Preserve evidence
   - Document actions
   - Understand urgency differences (exfiltration vs ransomware)

5. **Compare Attack Types**
   - Data exfiltration vs ransomware
   - Stealthy vs destructive attacks
   - Different containment priorities
   - Recovery strategies

---

## 🔧 Technical Details

### Backend (server.py)

**Framework:** Flask + Flask-SocketIO

**Key Functions:**
- `parse_xml()` - Parses Windows Event XML with namespace handling
- `load_logs()` - Merges and sorts all log sources
- `detect_alert()` - SIEM detection rules engine
- `stream_logs()` - Real-time event streaming (2 sec intervals)

**WebSocket Events:**
- `connect` - Client connection handler
- `response` - Investigation action logging
- `flag` - Severity assessment logging
- `containment` - Incident response logging

**HTTP Routes:**
- `/` - Scenario selection page
- `/scenario1` - Data Exfiltration dashboard
- `/scenario2` - Ransomware dashboard

### Frontend (dashboard.html)

**Technologies:**
- HTML5 + CSS3
- JavaScript (ES6)
- Socket.IO client

**Key Features:**
- Real-time event display
- Modal event details viewer
- Attack chain visualization
- Interactive containment options

---

## 🎨 UI Design

**Color Scheme:**
- Background: #f5f5f5 (Light gray)
- Panels: #ffffff (White)
- Text: #333333 (Dark gray)
- Borders: #dddddd (Light border)

**Severity Colors:**
- CRITICAL: #dc3545 (Red)
- HIGH: #fd7e14 (Orange)
- MEDIUM: #ffc107 (Yellow)
- LOW: #28a745 (Green)
- INFO: #6c757d (Gray)

**Professional Design:**
- Clean corporate aesthetic
- Splunk/ELK-inspired layout
- No "hacker movie" effects
- Production SOC appearance

---

## 📚 Educational Use Cases

### Classroom Lab
- Instructor runs server on network
- Students connect via browser
- Each student selects scenario independently
- Live attack scenario walkthrough
- Group discussion of findings
- Compare different attack types

### Self-Study
- Run locally
- Follow SCENARIO1_GUIDE.txt or SCENARIO2_GUIDE.txt
- Practice threat hunting
- Learn at own pace
- Try both scenarios

### CTF/Competition
- Timed investigation challenge
- Score based on correct flags
- Fastest containment wins
- Team collaboration
- Multiple scenarios for variety

### Certification Prep
- SOC analyst training
- SIEM tool familiarization
- Incident response practice
- MITRE ATT&CK application
- Real-world attack patterns

---

## 📖 Documentation Files

- **README.md** - This file, project overview
- **SCENARIO1_GUIDE.txt** - Complete walkthrough of Data Exfiltration attack
- **SCENARIO2_GUIDE.txt** - Complete walkthrough of Ransomware attack
- **INVESTIGATION_GUIDE.txt** - General investigation methodology
- **INSTRUCTOR_GUIDE.txt** - Teaching tips and common issues
- **TEACHING_PHILOSOPHY.txt** - Educational approach and design decisions
- Timed investigation challenge
- Score based on correct flags
- Fastest containment wins
- Team collaboration

### Certification Prep
- SOC analyst training
- SIEM tool familiarization
- Incident response practice
- MITRE ATT&CK application

---

## 🔒 Security Notes

**This is a training simulator:**
- Uses synthetic log data
- No real network traffic
- Safe for classroom use
- No actual system compromise

**Do not use in production:**
- Not a real SIEM
- No threat intelligence feeds
- Limited detection rules
- Educational purposes only

---

## 🐛 Troubleshooting

### Port Already in Use
```
OSError: [WinError 10048] Only one usage of each socket address
```
**Solution:** Change port in server.py line 144:
```python
socketio.run(app, host="0.0.0.0", port=5001)
```

### No Events Appearing
**Check:**
1. XML files in same directory as server.py
2. Browser console for errors (F12)
3. Server terminal for "Client connected" message

### Export Not Working
**Ensure:**
- XML files exist in project root
- Flask send_file import present
- Browser allows downloads

---

## 📈 Future Enhancements

Potential additions:
- [ ] More attack scenarios (ransomware, lateral movement)
- [ ] Multi-host environment
- [ ] Real-time threat intelligence integration
- [ ] Student performance dashboard
- [ ] Automated scoring system
- [ ] Additional log sources (firewall, proxy, DNS)
- [ ] Custom detection rule builder
- [ ] Playbook automation

---

## 👨‍💻 Author

Built for cybersecurity education and SOC analyst training.

**Purpose:** Transform theoretical knowledge into practical skills through realistic simulation.

---

## 📄 License

Educational use only. Not for commercial deployment.

---

## 🙏 Acknowledgments

- MITRE ATT&CK Framework
- Windows Event Log documentation
- Sysmon by Mark Russinovich
- SOC analyst community

---

## 📞 Support

For issues or questions:
1. Check INVESTIGATION_GUIDE.txt
2. Review this README
3. Verify XML file format
4. Check browser console (F12)

---

## 🎓 Additional Resources

**Learn More:**
- [MITRE ATT&CK](https://attack.mitre.org/)
- [Windows Event IDs](https://www.ultimatewindowssecurity.com/securitylog/encyclopedia/)
- [Sysmon Documentation](https://docs.microsoft.com/en-us/sysinternals/downloads/sysmon)
- [SOC Analyst Career Path](https://www.sans.org/cyber-security-careers/soc-analyst/)

---

**Version:** 1.0  
**Last Updated:** 2024  
**Total Events:** 44 (16 Security + 16 Sysmon + 12 System)  
**Attack Phases:** 7  
**MITRE Techniques:** 6  

---

*"The best way to learn SOC analysis is to do SOC analysis."*

Happy Hunting! 🎯

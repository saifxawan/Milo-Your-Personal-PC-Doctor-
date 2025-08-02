# 💻 Milo — System Health Check

**Milo** is a modern, GUI-based **system monitoring tool** built in Python using `Tkinter`, `psutil`, and `plyer`. Designed with both functionality and clarity in mind, Milo provides a real-time snapshot of your system's performance, health, and activity — all in a clean, visually appealing dashboard.

---

## 📸 Demo

![Milo GUI Screenshot](assets/milo-demo.png)  
<sub>*Live system stats from a Windows 10 machine with AMD64 architecture*</sub>

---

## 🚀 Features

- 📊 **Real-Time Metrics**:  
  Monitor CPU, RAM, and Disk usage using graphical progress bars.

- 🔋 **System Information**:  
  Displays OS, architecture, hostname, processor, uptime, battery status, and startup app count.

- 🌐 **Network Activity**:  
  Track the amount of data sent and received in real-time.

- ✨ **Optimization Tool**:  
  Built-in button to clean temporary files and boost performance.

- 💡 **Performance Insights**:  
  Automatic analysis highlights potential slowdowns like high CPU/RAM usage or low disk space.

- 🔔 **Smart Notifications**:  
  Sends desktop alerts when CPU usage exceeds 85%.

- 🧼 **Dark-themed GUI**:  
  A clean, user-friendly interface styled for clarity and ease of use.

---

## 🛠️ Built With

- **Python 3.x**
- [Tkinter](https://docs.python.org/3/library/tkinter.html) – GUI framework
- [psutil](https://pypi.org/project/psutil/) – System monitoring
- [plyer](https://pypi.org/project/plyer/) – Cross-platform notification support
- `platform`, `shutil`, `socket`, `threading`, `datetime`, etc.

---

## 🔧 Installation

1. **Clone the repository**:

```bash
git clone https://github.com/yourusername/milo-system-health.git
cd milo-system-health

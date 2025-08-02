import psutil
import os
import platform
import shutil
import time
from datetime import datetime, timedelta
from plyer import notification
import threading
import tkinter as tk
from tkinter import ttk
import socket

# This is the GUI version of the PC Doctor tool.
# It uses Tkinter for the graphical interface and threads to keep the UI responsive.

# --------------------------- Helper Functions ---------------------------
# The core logic for gathering system data is kept from your original script.
def bytes_to_gb(bytes_val):
    """Converts bytes to gigabytes and rounds to two decimal places."""
    return round(bytes_val / (1024 ** 3), 2)

def notify_cpu_usage(cpu):
    """Sends a desktop notification if CPU usage is high."""
    if cpu > 85:
        notification.notify(
            title="High CPU Usage Alert!",
            message=f"Your CPU usage is at {cpu}%.",
            timeout=5
        )

# --------------------------- GUI Application Class ---------------------------
class SystemHealthApp(tk.Tk):
    """Main application class for the PC Doctor GUI."""

    def __init__(self):
        super().__init__()
        # Renamed the app to "Milo" as requested
        self.title("Milo — System Health Check")
        self.geometry("600x750")  # Adjusted geometry to accommodate the new section
        self.configure(bg="#2c3e50") # Dark background for a modern look
        self.style = ttk.Style(self)
        self.style.theme_use('clam')
        self.create_widgets()
        self.refresh_data()

    def create_widgets(self):
        """Builds all the GUI elements."""
        # Main container frame
        main_frame = tk.Frame(self, bg="#2c3e50", padx=20, pady=20)
        main_frame.pack(fill="both", expand=True)

        # Header - renamed to Milo
        header_label = tk.Label(main_frame, text="💻 Milo — System Health Check", font=("Arial", 20, "bold"), fg="#ecf0f1", bg="#2c3e50")
        header_label.pack(pady=(0, 20))

        # Status label for updates
        self.status_label = tk.Label(main_frame, text="Awaiting refresh...", font=("Arial", 12), fg="#f39c12", bg="#2c3e50")
        self.status_label.pack(pady=(0, 10))

        # Refresh button
        self.refresh_button = tk.Button(main_frame, text="Refresh Data", command=self.refresh_data, font=("Arial", 12, "bold"), bg="#3498db", fg="white", activebackground="#2980b9", relief="flat")
        self.refresh_button.pack(pady=(0, 20), ipadx=10, ipady=5)

        # System Information section
        sys_info_frame = self.create_section(main_frame, "📋 SYSTEM INFORMATION")
        self.os_label = self.create_data_label(sys_info_frame)
        self.arch_label = self.create_data_label(sys_info_frame)
        self.hostname_label = self.create_data_label(sys_info_frame)
        self.processor_label = self.create_data_label(sys_info_frame)
        self.uptime_label = self.create_data_label(sys_info_frame)
        self.battery_label = self.create_data_label(sys_info_frame)
        self.temp_label = self.create_data_label(sys_info_frame)
        self.startup_label = self.create_data_label(sys_info_frame)

        # Performance section
        perf_frame = self.create_section(main_frame, "🚀 PERFORMANCE METRICS")
        self.create_gauge(perf_frame, "CPU Usage", "cpu_progress")
        self.create_gauge(perf_frame, "RAM Usage", "ram_progress")
        self.create_gauge(perf_frame, "Disk Usage", "disk_progress")

        # Network section
        net_frame = self.create_section(main_frame, "🌐 NETWORK ACTIVITY")
        self.net_sent_label = self.create_data_label(net_frame)
        self.net_recv_label = self.create_data_label(net_frame)
        
        # Optimization section
        # Added a new section for cleaning temporary files to address potential performance issues
        opt_frame = self.create_section(main_frame, "✨ OPTIMIZATION")
        clean_button = tk.Button(opt_frame, text="Clean Temporary Files", command=self.clean_temp_files_threaded, font=("Arial", 12, "bold"), bg="#e74c3c", fg="white", activebackground="#c0392b", relief="flat")
        clean_button.pack(pady=5, ipadx=10, ipady=5)

        # New Performance Insights section to detect issues
        insights_frame = self.create_section(main_frame, "💡 PERFORMANCE INSIGHTS")
        self.insights_label = self.create_data_label(insights_frame)


    def create_section(self, parent, title):
        """Creates a section with a title and a frame for content."""
        frame = tk.Frame(parent, bg="#34495e", padx=15, pady=15, relief="raised", bd=2)
        frame.pack(fill="x", pady=10)
        title_label = tk.Label(frame, text=title, font=("Arial", 14, "bold"), fg="#ecf0f1", bg="#34495e")
        title_label.pack(anchor="w")
        return frame

    def create_data_label(self, parent):
        """Creates a label for displaying a piece of data."""
        label = tk.Label(parent, text="", font=("Arial", 11), fg="#bdc3c7", bg="#34495e", anchor="w")
        label.pack(fill="x", pady=2)
        return label

    def create_gauge(self, parent, title, progress_var_name):
        """Creates a label and progress bar for resource usage."""
        frame = tk.Frame(parent, bg="#34495e")
        frame.pack(fill="x", pady=5)
        label = tk.Label(frame, text=f"{title}:", font=("Arial", 11), fg="#ecf0f1", bg="#34495e")
        label.pack(side="left", anchor="w")
        
        progress_var = tk.DoubleVar()
        setattr(self, progress_var_name, progress_var)

        progressbar = ttk.Progressbar(frame, variable=progress_var, maximum=100, length=250, style="green.Horizontal.TProgressbar")
        progressbar.pack(side="left", padx=10, expand=True, fill="x")

        percent_label = tk.Label(frame, textvariable=progress_var, font=("Arial", 11), fg="#ecf0f1", bg="#34495e")
        percent_label.pack(side="right")
        self.style.configure("green.Horizontal.TProgressbar", foreground="green", background="green")

    def refresh_data(self):
        """Starts a new thread to update the data and keeps the UI responsive."""
        self.status_label.config(text="Updating data...", fg="#f39c12")
        self.refresh_button.config(state=tk.DISABLED)  # Disable button during update
        threading.Thread(target=self._update_data_in_thread).start()

    def _update_data_in_thread(self):
        """Worker function to collect all data and then update the GUI."""
        try:
            sys_info = self.get_system_info()
            cpu_usage, top_proc = self.get_cpu_usage()
            ram_percent, ram_free, ram_total = self.get_ram_usage()
            disk_percent, disk_used, disk_total = self.get_disk_usage()
            net_sent, net_recv = self.get_network_activity()
            uptime = self.get_system_uptime()
            startup_count = self.get_startup_apps()
            battery = self.get_battery_status()
            temperatures = self.get_temperature_info()
            
            # Use after() to update the GUI from the main thread
            self.after(0, self.update_gui, sys_info, cpu_usage, top_proc, ram_percent, ram_free, ram_total, disk_percent, disk_used, disk_total, net_sent, net_recv, uptime, startup_count, battery, temperatures)

        except Exception as e:
            self.after(0, self.show_error, e)

    def update_gui(self, sys_info, cpu_usage, top_proc, ram_percent, ram_free, ram_total, disk_percent, disk_used, disk_total, net_sent, net_recv, uptime, startup_count, battery, temperatures):
        """Updates all GUI elements with the new data."""
        
        # Update System Info
        self.os_label.config(text=f"OS: {sys_info['OS']}")
        self.arch_label.config(text=f"Architecture: {sys_info['Architecture']}")
        self.hostname_label.config(text=f"Hostname: {sys_info['Hostname']}")
        self.processor_label.config(text=f"Processor: {sys_info['Processor']}")
        self.uptime_label.config(text=f"Uptime: {uptime}")
        self.battery_label.config(text=f"Battery: {battery}")
        self.temp_label.config(text=f"Temperature: {', '.join(temperatures)}")
        self.startup_label.config(text=f"Startup Apps: {startup_count}")

        # Update Performance Metrics
        self.cpu_progress.set(cpu_usage)
        self.ram_progress.set(ram_percent)
        self.disk_progress.set(disk_percent)

        # Update Network Activity
        self.net_sent_label.config(text=f"Data Sent: {net_sent} GB")
        self.net_recv_label.config(text=f"Data Received: {net_recv} GB")

        # Check for performance issues and update the insights label
        insights = self._check_for_slow_pc_issues(cpu_usage, ram_percent, disk_percent)
        self.insights_label.config(text="\n".join(insights))

        self.status_label.config(text="Data updated successfully!", fg="#2ecc71")
        self.refresh_button.config(state=tk.NORMAL) # Re-enable the button

    def show_error(self, error):
        """Displays an error message in the status label."""
        self.status_label.config(text=f"An error occurred: {error}", fg="#e74c3c")
        self.refresh_button.config(state=tk.NORMAL)

    def clean_temp_files_threaded(self):
        """Starts a new thread to clean temporary files."""
        self.status_label.config(text="Cleaning temporary files...", fg="#e74c3c")
        self.refresh_button.config(state=tk.DISABLED)
        threading.Thread(target=self._clean_temp_files).start()

    def _clean_temp_files(self):
        """Worker function to clean temp files."""
        try:
            if platform.system() == "Windows":
                temp_dir = os.environ.get("TEMP")
                if temp_dir and os.path.exists(temp_dir):
                    shutil.rmtree(temp_dir, ignore_errors=True)
                    os.makedirs(temp_dir, exist_ok=True)
            elif platform.system() == "Linux":
                os.system("rm -rf /tmp/*")
            elif platform.system() == "Darwin":
                os.system("rm -rf /private/tmp/*")
            
            self.after(0, self.clean_success)
        except Exception as e:
            self.after(0, self.show_error, e)

    def clean_success(self):
        """Updates the UI after cleaning temp files."""
        self.status_label.config(text="Temporary files cleaned successfully!", fg="#2ecc71")
        self.refresh_data()
        self.refresh_button.config(state=tk.NORMAL)

    def _check_for_slow_pc_issues(self, cpu, ram, disk):
        """Analyzes system metrics and returns a list of potential performance issues."""
        issues = []
        if cpu > 80:
            issues.append("• High CPU Usage: Your CPU is under significant load. Check Task Manager for resource-intensive applications.")
        if ram > 85:
            issues.append("• High RAM Usage: Your system is using most of its available memory. Closing unnecessary programs may improve performance.")
        if disk > 90:
            issues.append("• Low Disk Space: Your disk is nearly full. This can severely impact performance. Consider deleting files or running disk cleanup.")
        if not issues:
            issues.append("• No major performance issues detected at this time.")
        return issues


    # --------------------------- Data Gathering Functions ---------------------------
    # These functions are adapted from your original script to return data instead of printing it.
    def get_system_info(self):
        return {
            "OS": platform.system() + " " + platform.release(),
            "Architecture": platform.machine(),
            "Hostname": socket.gethostname(),
            "Processor": platform.processor()
        }

    def get_cpu_usage(self):
        cpu_usage = psutil.cpu_percent(interval=1)
        top_process = max(psutil.process_iter(['pid', 'name', 'cpu_percent']), key=lambda p: p.info['cpu_percent'], default=None)
        notify_cpu_usage(cpu_usage)
        return cpu_usage, top_process

    def get_ram_usage(self):
        ram = psutil.virtual_memory()
        return ram.percent, bytes_to_gb(ram.available), bytes_to_gb(ram.total)

    def get_disk_usage(self):
        disk = psutil.disk_usage('/')
        return disk.percent, bytes_to_gb(disk.used), bytes_to_gb(disk.total)

    def get_network_activity(self):
        net = psutil.net_io_counters()
        return bytes_to_gb(net.bytes_sent), bytes_to_gb(net.bytes_recv)

    def get_system_uptime(self):
        boot_time = datetime.fromtimestamp(psutil.boot_time())
        now = datetime.now()
        uptime = now - boot_time
        return str(uptime).split('.')[0] # Remove microseconds for cleaner display

    def get_startup_apps(self):
        if platform.system() != "Windows":
            return "Windows only"
        try:
            import winreg
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run")
            count = 0
            while True:
                try:
                    winreg.EnumValue(key, count)
                    count += 1
                except OSError:
                    break
            return count
        except Exception:
            return "Error"

    def get_battery_status(self):
        if hasattr(psutil, "sensors_battery"):
            battery = psutil.sensors_battery()
            if battery:
                status = 'Charging' if battery.power_plugged else 'Not Charging'
                return f"{battery.percent}% ({status})"
        return "N/A"

    def get_temperature_info(self):
        temps = psutil.sensors_temperatures() if hasattr(psutil, 'sensors_temperatures') else {}
        output = []
        for name, entries in temps.items():
            for entry in entries:
                output.append(f"{entry.label or name}: {entry.current}°C")
        return output or ["Not supported"]

if __name__ == "__main__":
    app = SystemHealthApp()
    app.mainloop()

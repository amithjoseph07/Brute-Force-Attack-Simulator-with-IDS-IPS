import itertools
import string
from collections import defaultdict
import time
import tkinter as tk
from tkinter import ttk, messagebox

# Dummy login system
def check_login(username, password):
    correct_username = "admin"
    correct_password = "kichuzz123"
    return username == correct_username and password == correct_password

# Define a class for IDS and IPS
class IntrusionDetectionPreventionSystem:
    def __init__(self, max_attempts):
        self.attempts = defaultdict(int)
        self.max_attempts = max_attempts
        self.blocked_ips = set()
        self.log = []

    def is_blocked(self, ip):
        return ip in self.blocked_ips

    def record_attempt(self, ip, success):
        self.attempts[ip] += 1
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
        self.log.append((timestamp, ip, success))
        if not success and self.attempts[ip] >= self.max_attempts:
            self.blocked_ips.add(ip)
            print(f"IP {ip} has been blocked due to too many failed attempts")

    def reset_attempts(self, ip):
        self.attempts[ip] = 0

    def unblock_ip(self, ip):
        if ip in self.blocked_ips:
            self.blocked_ips.remove(ip)
            self.reset_attempts(ip)
            print(f"IP {ip} has been unblocked.")

    def display_log(self):
        log_str = "\nIntrusion Detection Log:\n"
        for entry in self.log:
            log_str += str(entry) + "\n"
        return log_str

# Dictionary attack simulation
def dictionary_attack(username, max_attempts, ids, ip, progress_callback, password_list):
    attempts = 0
    attack_log = []
    for guess in password_list:
        if ids.is_blocked(ip):
            ids.unblock_ip(ip)
        success = check_login(username, guess)
        ids.record_attempt(ip, success)
        attempts += 1
        progress_callback(attempts, guess)
        attack_log.append((attempts, guess, success))
        if success or attempts >= max_attempts:
            return success, guess, attempts, attack_log
    return False, None, attempts, attack_log

# GUI implementation
class App:
    def __init__(self, root):
        self.ids = IntrusionDetectionPreventionSystem(max_attempts=3)  # Set max attempts to 3
        self.attacker_ip = "192.168.1.100"

        self.root = root
        self.root.title("Dictionary Attack Simulator")
        self.root.geometry("600x500")
        self.root.configure(bg="#f0f0f0")

        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.style.configure("TButton", padding=6, relief="flat", background="#ccc")
        self.style.map("TButton", background=[("active", "#A9A9A9")])

        # Title Frame
        self.title_frame = ttk.Frame(root)
        self.title_frame.pack(fill="x", pady=10)

        self.title_label = ttk.Label(self.title_frame, text="Dictionary Attack Simulator", font=("Helvetica", 16, "bold"))
        self.title_label.pack()

        # Login Frame
        self.login_frame = ttk.LabelFrame(root, text="Login", padding=10)
        self.login_frame.pack(fill="x", padx=10, pady=10)

        self.label1 = ttk.Label(self.login_frame, text="Username:")
        self.label1.grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.username_entry = ttk.Entry(self.login_frame)
        self.username_entry.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        self.label2 = ttk.Label(self.login_frame, text="Password:")
        self.label2.grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.password_entry = ttk.Entry(self.login_frame, show="*")
        self.password_entry.grid(row=1, column=1, padx=5, pady=5, sticky="w")

        self.login_button = ttk.Button(self.login_frame, text="Login", command=self.login)
        self.login_button.grid(row=2, column=0, columnspan=2, pady=10)

        # Action Frame
        self.action_frame = ttk.Frame(root, padding=10)
        self.action_frame.pack(fill="x", padx=10, pady=10)

        self.unblock_button = ttk.Button(self.action_frame, text="Unblock IP", command=self.unblock_ip)
        self.unblock_button.pack(side="left", padx=5)

        self.log_button = ttk.Button(self.action_frame, text="Show Log", command=self.show_log)
        self.log_button.pack(side="right", padx=5)

        self.dictionary_attack_button = ttk.Button(self.action_frame, text="Start Dictionary Attack", command=self.start_dictionary_attack)
        self.dictionary_attack_button.pack(side="right", padx=5)

        # Progress Frame
        self.progress_frame = ttk.Frame(root, padding=10)
        self.progress_frame.pack(fill="x", padx=10, pady=10)

        self.progress_label = ttk.Label(self.progress_frame, text="Dictionary Attack Progress:")
        self.progress_label.pack(side="left", padx=5)

        self.progress_var = tk.StringVar()
        self.progress_label_dynamic = ttk.Label(self.progress_frame, textvariable=self.progress_var)
        self.progress_label_dynamic.pack(side="left", padx=5)

    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        if self.ids.is_blocked(self.attacker_ip):
            messagebox.showwarning("Blocked", f"IP {self.attacker_ip} is blocked due to too many failed attempts")
            return

        success = check_login(username, password)
        self.ids.record_attempt(self.attacker_ip, success)

        if success:
            messagebox.showinfo("Success", "Login successful!")
            self.ids.reset_attempts(self.attacker_ip)
        else:
            messagebox.showerror("Failed", "Login failed!")

    def unblock_ip(self):
        self.ids.unblock_ip(self.attacker_ip)
        messagebox.showinfo("Unblocked", f"IP {self.attacker_ip} has been unblocked")

    def show_log(self):
        log_str = self.ids.display_log()
        log_window = tk.Toplevel(self.root)
        log_window.title("Intrusion Detection Log")
        log_window.geometry("400x300")
        log_window.configure(bg="#f0f0f0")

        log_text = tk.Text(log_window, wrap=tk.WORD, bg="#f0f0f0", font=("Helvetica", 10))
        log_text.insert(tk.END, log_str)
        log_text.pack(expand=1, fill=tk.BOTH, padx=10, pady=10)

    def show_attack_log(self, attack_log):
        log_str = "\nDictionary Attack Log:\n"
        for entry in attack_log:
            log_str += f"Attempt {entry[0]}: Password '{entry[1]}', Success: {entry[2]}\n"
        log_window = tk.Toplevel(self.root)
        log_window.title("Dictionary Attack Log")
        log_window.geometry("400x300")
        log_window.configure(bg="#f0f0f0")

        log_text = tk.Text(log_window, wrap=tk.WORD, bg="#f0f0f0", font=("Helvetica", 10))
        log_text.insert(tk.END, log_str)
        log_text.pack(expand=1, fill=tk.BOTH, padx=10, pady=10)

    def start_dictionary_attack(self):
        username = self.username_entry.get()
        max_attempts = 1000  # Maximum attempts for dictionary attack

        # Sample list of common passwords for dictionary attack
        password_list = ["123456", "12345678", "qwerty", "123456789", "12345", "1234", "111111", "1234567", "dragon", "fruits","pqrs", "123pwd", "admin24", "45637","aswinayin", "kichuzz123","bettybuzzer"]

        def progress_callback(attempts, guess):
            self.progress_var.set(f"Attempts: {attempts}, Last guess: {guess}")
            self.root.update()

        success, guess, attempts, attack_log = dictionary_attack(username, max_attempts, self.ids, self.attacker_ip, progress_callback, password_list)
        if success:
            messagebox.showinfo("Dictionary Attack Success", f"Password found: {guess} in {attempts} attempts")
        else:
            messagebox.showinfo("Dictionary Attack Failed", f"Password not found in {attempts} attempts")
        
        self.show_attack_log(attack_log)

if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()

import tkinter as tk
from tkinter import messagebox, ttk, scrolledtext
import socket
import threading

def scan_ips():
    target_ips_str = entry_target.get().strip()
    num_ports_str = entry_num_ports.get().strip()

    # Input validation
    if not target_ips_str or not num_ports_str:
        messagebox.showwarning("Input Error", "Please enter both IPs and number of ports")
        return

    try:
        num_ports = int(num_ports_str)
        if num_ports < 1:
            raise ValueError
    except ValueError:
        messagebox.showerror("Input Error", "Number of Ports must be a positive number")
        return

    target_ips = [ip.strip() for ip in target_ips_str.split(',') if ip.strip()]
    
    # Reset UI
    btn_scan.config(state='disabled')
    text_results.delete(1.0, tk.END)
    progress['maximum'] = len(target_ips) * num_ports
    progress['value'] = 0
    
    # Run scan in background so GUI doesn't freeze
    threading.Thread(target=run_scan, args=(target_ips, num_ports), daemon=True).start()

def run_scan(target_ips, num_ports):
    for target_ip in target_ips:
        try:
            window.after(0, lambda ip=target_ip: text_results.insert(tk.END, f"Scanning {ip}...\n"))
            open_ports, closed_ports = perform_scan(target_ip, num_ports)
            result_text = format_results(target_ip, open_ports, closed_ports)
            window.after(0, lambda txt=result_text: text_results.insert(tk.END, txt + "\n\n"))
        except socket.gaierror:
            error_text = f"Error: Invalid IP/Hostname: {target_ip}\n\n"
            window.after(0, lambda txt=error_text: text_results.insert(tk.END, txt))
    
    window.after(0, lambda: btn_scan.config(state='normal'))
    window.after(0, lambda: text_results.insert(tk.END, "Scan Complete!\n"))

def perform_scan(target_ip, num_ports):
    open_ports = []
    closed_ports = []

    for port in range(1, num_ports + 1):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(0.3)  # faster
        result = sock.connect_ex((target_ip, port))
        if result == 0:
            open_ports.append(port)
        else:
            closed_ports.append(port)
        sock.close()
        
        # Update progress bar
        progress.step(1)
        window.update_idletasks()

    return open_ports, closed_ports

def get_service_name(port):
    try:
        return socket.getservbyport(port)
    except:
        return "Unknown"

def format_results(target_ip, open_ports, closed_ports):
    open_message = f"Open ports for {target_ip}:\n"
    if open_ports:
        for port in open_ports:
            service_name = get_service_name(port)
            open_message += f"  Port {port}: {service_name}\n"
    else:
        open_message += "  None found\n"

    # Don't flood with 1000 closed ports
    closed_message = f"Closed ports for {target_ip}: {len(closed_ports)} ports total"
    return f"{open_message}\n{closed_message}"

# GUI setup
window = tk.Tk()
window.title("IP Port Scanner by Fadila Bello Mukhtar")
window.geometry("450x450")

label_target = tk.Label(window, text="Target IPs (comma-separated):")
entry_target = tk.Entry(window, width=50)

label_num_ports = tk.Label(window, text="Number of Ports:")
entry_num_ports = tk.Entry(window, width=50)

btn_scan = tk.Button(window, text="Scan IPs", command=scan_ips, bg="#4CAF50", fg="white")

progress = ttk.Progressbar(window, orient='horizontal', length=400, mode='determinate')

label_results = tk.Label(window, text="Scan Results:")
text_results = scrolledtext.ScrolledText(window, width=55, height=15, wrap=tk.WORD)

# Layout
label_target.pack(pady=5)
entry_target.pack(pady=2)
label_num_ports.pack(pady=5)
entry_num_ports.pack(pady=2)
btn_scan.pack(pady=5)
progress.pack(pady=5)
label_results.pack(pady=2)
text_results.pack(pady=5)

window.mainloop()
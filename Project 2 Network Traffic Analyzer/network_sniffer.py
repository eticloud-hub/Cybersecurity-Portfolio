import customtkinter as ctk
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import datetime
import sys
import os

# Pip install commands:
# pip install customtkinter scapy

try:
    from scapy.all import sniff, IP, TCP, UDP, ICMP
except ImportError:
    messagebox.showerror("Missing Library", "Scapy is not installed.\nPlease run: pip install scapy")
    sys.exit(1)

# Configuration for CustomTkinter
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class NetworkSnifferApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Network Traffic Sniffer")
        self.geometry("900x600")
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.sniffing = False
        self.packet_count = 0
        self.capture_thread = None

        self.control_frame = ctk.CTkFrame(self)
        self.control_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")

        self.start_button = ctk.CTkButton(self.control_frame, text="Start Capture", 
                                          command=self.start_capture, fg_color="green", hover_color="darkgreen")
        self.start_button.grid(row=0, column=0, padx=10, pady=10)

        self.stop_button = ctk.CTkButton(self.control_frame, text="Stop Capture", 
                                         command=self.stop_capture, fg_color="red", hover_color="darkred", state="disabled")
        self.stop_button.grid(row=0, column=1, padx=10, pady=10)

        self.stats_label = ctk.CTkLabel(self.control_frame, text="Total Packets: 0", font=("Arial", 14, "bold"))
        self.stats_label.grid(row=0, column=2, padx=20, pady=10)

        self.tree_frame = ctk.CTkFrame(self)
        self.tree_frame.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="nsew")
        self.tree_frame.grid_columnconfigure(0, weight=1)
        self.tree_frame.grid_rowconfigure(0, weight=1)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", 
                        background="#2b2b2b", 
                        foreground="white", 
                        fieldbackground="#2b2b2b", 
                        rowheight=25)
        style.map("Treeview", background=[("selected", "#1f538d")])
        style.configure("Treeview.Heading", background="#333333", foreground="white", font=("Arial", 10, "bold"))

        self.columns = ("No", "Time", "Source", "Destination", "Protocol", "Length")
        self.tree = ttk.Treeview(self.tree_frame, columns=self.columns, show="headings", selectmode="browse")
        
        self.tree.heading("No", text="No.")
        self.tree.column("No", width=50, anchor="center")
        
        self.tree.heading("Time", text="Time")
        self.tree.column("Time", width=150, anchor="center")
        
        self.tree.heading("Source", text="Source IP")
        self.tree.column("Source", width=150, anchor="center")
        
        self.tree.heading("Destination", text="Destination IP")
        self.tree.column("Destination", width=150, anchor="center")
        
        self.tree.heading("Protocol", text="Protocol")
        self.tree.column("Protocol", width=80, anchor="center")
        
        self.tree.heading("Length", text="Length")
        self.tree.column("Length", width=80, anchor="center")

        self.scrollbar = ctk.CTkScrollbar(self.tree_frame, orientation="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=self.scrollbar.set)
        
        self.tree.grid(row=0, column=0, sticky="nsew")
        self.scrollbar.grid(row=0, column=1, sticky="ns")

    def start_capture(self):

        try:
            self.sniffing = True
            self.start_button.configure(state="disabled")
            self.stop_button.configure(state="normal")
            
            self.capture_thread = threading.Thread(target=self.sniff_packets, daemon=True)
            self.capture_thread.start()
            
        except Exception as e:
            self.sniffing = False
            self.start_button.configure(state="normal")
            self.stop_button.configure(state="disabled")
            messagebox.showerror("Error", f"Failed to start capture: {e}")

    def stop_capture(self):
        self.sniffing = False
        self.start_button.configure(state="normal")
        self.stop_button.configure(state="disabled")

    def sniff_packets(self):
        
        try:
            sniff(prn=self.process_packet, 
                  stop_filter=lambda x: not self.sniffing, 
                  store=0) # store=0 saves memory
        except PermissionError:
            self.after(0, lambda: messagebox.showerror("Permission Denied", 
                "You must run this app as Administrator/Root to capture traffic."))
            self.after(0, self.stop_capture)
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Error", f"Sniffing error: {e}"))
            self.after(0, self.stop_capture)

    def process_packet(self, packet):
        if not self.sniffing:
            return

        if IP in packet:
            src_ip = packet[IP].src
            dst_ip = packet[IP].dst
            pkt_len = len(packet)
            
            # Timestamp
            timestamp = datetime.datetime.now().strftime("%H:%M:%S")

            # Protocol Detection
            protocol = "Other"
            if TCP in packet:
                protocol = "TCP"
            elif UDP in packet:
                protocol = "UDP"
            elif ICMP in packet:
                protocol = "ICMP"
            
            pkt_data = (timestamp, src_ip, dst_ip, protocol, pkt_len)
            
            # Update GUI safely in the main thread
            self.after(0, self.update_gui, pkt_data)

    def update_gui(self, pkt_data):
        if not self.sniffing: 
            return # Extra safety
            
        self.packet_count += 1
        
        values = (self.packet_count, ) + pkt_data
        
        item_id = self.tree.insert("", "end", values=values)
        
        # Auto-scroll
        self.tree.see(item_id)
        
        # Update Stats Label
        self.stats_label.configure(text=f"Total Packets: {self.packet_count}")


if __name__ == "__main__":
    app = NetworkSnifferApp()
    app.mainloop()

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import hashlib
import os

# Cryptography imports
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import padding as asym_padding

# --- Configuration ---
ctk.set_appearance_mode("Dark")  
ctk.set_default_color_theme("blue")  
class EncryptionApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window Setup
        self.title("Text Encryption & Hashing Tool")
        self.geometry("900x700")

        # Layout Configuration
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Tab View
        self.tab_view = ctk.CTkTabview(self)
        self.tab_view.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")

        # Add Tabs
        self.tab_sym = self.tab_view.add("Symmetric (AES)")
        self.tab_asym = self.tab_view.add("Asymmetric (RSA)")
        self.tab_hash = self.tab_view.add("Hashing (SHA-256)")

        # Initialize Tabs
        self.setup_symmetric_tab()
        self.setup_asymmetric_tab()
        self.setup_hashing_tab()

        # State Variables
        self.fernet_key = None
        self.rsa_private_key = None
        self.rsa_public_key = None

    # =========================================================================
    # TAB 1: SYMMETRIC ENCRYPTION (AES)
    # =========================================================================
    def setup_symmetric_tab(self):
        """Sets up the layout and widgets for the Symmetric Encryption tab."""
        tab = self.tab_sym
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_columnconfigure(1, weight=1)

        # Header
        label_header = ctk.CTkLabel(tab, text="Symmetric Encryption (AES)", font=("Roboto", 20, "bold"))
        label_header.grid(row=0, column=0, columnspan=2, pady=(10, 20))

        # Key Management Frame
        frame_key = ctk.CTkFrame(tab)
        frame_key.grid(row=1, column=0, columnspan=2, padx=10, pady=10, sticky="ew")

        btn_gen_key = ctk.CTkButton(frame_key, text="Generate & Save Key", command=self.generate_aes_key)
        btn_gen_key.pack(side="left", padx=10, pady=10, expand=True)

        btn_load_key = ctk.CTkButton(frame_key, text="Load Key", command=self.load_aes_key)
        btn_load_key.pack(side="right", padx=10, pady=10, expand=True)
        
        self.label_aes_status = ctk.CTkLabel(frame_key, text="Status: No Key Loaded", text_color="orange")
        self.label_aes_status.pack(side="bottom", pady=5)

        # Input Area
        label_input = ctk.CTkLabel(tab, text="Enter Message:")
        label_input.grid(row=2, column=0, sticky="w", padx=10)
        
        self.text_aes_input = ctk.CTkTextbox(tab, height=100)
        self.text_aes_input.grid(row=3, column=0, columnspan=2, padx=10, pady=(0, 10), sticky="ew")

        # Action Buttons
        btn_encrypt = ctk.CTkButton(tab, text="Encrypt", command=self.encrypt_aes, fg_color="green")
        btn_encrypt.grid(row=4, column=0, padx=10, pady=10)

        btn_decrypt = ctk.CTkButton(tab, text="Decrypt", command=self.decrypt_aes, fg_color="red")
        btn_decrypt.grid(row=4, column=1, padx=10, pady=10)

        # Output Area
        label_output = ctk.CTkLabel(tab, text="Result:")
        label_output.grid(row=5, column=0, sticky="w", padx=10)

        self.text_aes_output = ctk.CTkTextbox(tab, height=100)
        self.text_aes_output.grid(row=6, column=0, columnspan=2, padx=10, pady=(0, 10), sticky="ew")

    def generate_aes_key(self):
        """Generates a Fernet key and saves it to 'secret.key'."""
        try:
            key = Fernet.generate_key()
            with open("secret.key", "wb") as key_file:
                key_file.write(key)
            self.fernet_key = key
            self.label_aes_status.configure(text="Status: Key Generated & Saved", text_color="#2CC985") # Success green
            messagebox.showinfo("Success", "Key generated and saved to 'secret.key'.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate key: {e}")

    def load_aes_key(self):
        """Loads the Fernet key from 'secret.key'."""
        if not os.path.exists("secret.key"):
            messagebox.showerror("Error", "Key file 'secret.key' not found. Please generate one first.")
            return
        try:
            with open("secret.key", "rb") as key_file:
                self.fernet_key = key_file.read()
            self.label_aes_status.configure(text="Status: Key Loaded", text_color="#2CC985")
            messagebox.showinfo("Success", "Key loaded successfully.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load key: {e}")

    def encrypt_aes(self):
        """Encrypts the input text using the loaded Fernet key."""
        if not self.fernet_key:
            messagebox.showwarning("Warning", "Please load or generate a key first.")
            return
        
        message = self.text_aes_input.get("1.0", "end-1c").encode()
        if not message:
            return

        try:
            f = Fernet(self.fernet_key)
            encrypted_message = f.encrypt(message)
            self.text_aes_output.delete("1.0", "end")
            self.text_aes_output.insert("1.0", encrypted_message.decode())
        except Exception as e:
            messagebox.showerror("Error", f"Encryption failed: {e}")

    def decrypt_aes(self):
        """Decrypts the input text using the loaded Fernet key."""
        if not self.fernet_key:
            messagebox.showwarning("Warning", "Please load or generate a key first.")
            return

        encrypted_message = self.text_aes_input.get("1.0", "end-1c").encode()
        if not encrypted_message:
            return

        try:
            f = Fernet(self.fernet_key)
            decrypted_message = f.decrypt(encrypted_message)
            self.text_aes_output.delete("1.0", "end")
            self.text_aes_output.insert("1.0", decrypted_message.decode())
        except Exception as e:
            messagebox.showerror("Error", "Invalid Key or Corrupted Data")

    # =========================================================================
    # TAB 2: ASYMMETRIC ENCRYPTION (RSA)
    # =========================================================================
    def setup_asymmetric_tab(self):
        """Sets up layout for RSA Encryption."""
        tab = self.tab_asym
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_columnconfigure(1, weight=1)
        
        # Header
        label_header = ctk.CTkLabel(tab, text="Asymmetric Encryption (RSA)", font=("Roboto", 20, "bold"))
        label_header.grid(row=0, column=0, columnspan=2, pady=(10, 20))

        # Key Generation
        btn_gen_keys = ctk.CTkButton(tab, text="Generate Key Pair", command=self.generate_rsa_keys)
        btn_gen_keys.grid(row=1, column=0, columnspan=2, pady=10)

        # Key Displays (Read-Only)
        label_pub = ctk.CTkLabel(tab, text="Public Key:")
        label_pub.grid(row=2, column=0, sticky="w", padx=10)
        self.text_rsa_pub = ctk.CTkTextbox(tab, height=80)
        self.text_rsa_pub.grid(row=3, column=0, padx=10, sticky="ew")
        self.text_rsa_pub.configure(state="disabled")

        label_priv = ctk.CTkLabel(tab, text="Private Key:")
        label_priv.grid(row=2, column=1, sticky="w", padx=10)
        self.text_rsa_priv = ctk.CTkTextbox(tab, height=80)
        self.text_rsa_priv.grid(row=3, column=1, padx=10, sticky="ew")
        self.text_rsa_priv.configure(state="disabled")

        # Input
        label_input = ctk.CTkLabel(tab, text="Enter Message:")
        label_input.grid(row=4, column=0, sticky="w", padx=10, pady=(10, 0))
        self.text_rsa_input = ctk.CTkTextbox(tab, height=80)
        self.text_rsa_input.grid(row=5, column=0, columnspan=2, padx=10, pady=(0, 10), sticky="ew")

        # Buttons
        btn_encrypt = ctk.CTkButton(tab, text="Encrypt (with Public Key)", command=self.encrypt_rsa, fg_color="green")
        btn_encrypt.grid(row=6, column=0, padx=10, pady=10)

        btn_decrypt = ctk.CTkButton(tab, text="Decrypt (with Private Key)", command=self.decrypt_rsa, fg_color="red")
        btn_decrypt.grid(row=6, column=1, padx=10, pady=10)

        # Output
        label_output = ctk.CTkLabel(tab, text="Result (Hex Encoded for Display):")
        label_output.grid(row=7, column=0, sticky="w", padx=10)
        self.text_rsa_output = ctk.CTkTextbox(tab, height=80)
        self.text_rsa_output.grid(row=8, column=0, columnspan=2, padx=10, pady=(0, 10), sticky="ew")

    def generate_rsa_keys(self):
        """Generates RSA Private and Public keys."""
        try:
            # Generate private key
            self.rsa_private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=2048,
            )
            # Generate public key
            self.rsa_public_key = self.rsa_private_key.public_key()

            # Serialize for display (PEM format)
            pem_private = self.rsa_private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()
            )
            pem_public = self.rsa_public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )

            # Display keys
            self.text_rsa_priv.configure(state="normal")
            self.text_rsa_priv.delete("1.0", "end")
            self.text_rsa_priv.insert("1.0", pem_private.decode())
            self.text_rsa_priv.configure(state="disabled")

            self.text_rsa_pub.configure(state="normal")
            self.text_rsa_pub.delete("1.0", "end")
            self.text_rsa_pub.insert("1.0", pem_public.decode())
            self.text_rsa_pub.configure(state="disabled")
            
            messagebox.showinfo("Success", "RSA Key Pair Generated!")

        except Exception as e:
            messagebox.showerror("Error", f"Key Generation Failed: {e}")

    def encrypt_rsa(self):
        """Encrypts message using the Public Key and OAEP padding."""
        if not self.rsa_public_key:
            messagebox.showwarning("Warning", "Please generate keys first.")
            return

        message = self.text_rsa_input.get("1.0", "end-1c").encode("utf-8")
        if not message:
            return

        try:
            ciphertext = self.rsa_public_key.encrypt(
                message,
                asym_padding.OAEP(
                    mgf=asym_padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )
            self.text_rsa_output.delete("1.0", "end")
            self.text_rsa_output.insert("1.0", ciphertext.hex())
        except Exception as e:
            messagebox.showerror("Error", f"Encryption Failed: {e}")

    def decrypt_rsa(self):
        """Decrypts hex-encoded ciphertext using the Private Key."""
        if not self.rsa_private_key:
            messagebox.showwarning("Warning", "Please generate keys first.")
            return

        hex_message = self.text_rsa_input.get("1.0", "end-1c").strip()
        if not hex_message:
            return

        try:
            # Convert back from hex
            ciphertext = bytes.fromhex(hex_message)
            
            plaintext = self.rsa_private_key.decrypt(
                ciphertext,
                asym_padding.OAEP(
                    mgf=asym_padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )
            self.text_rsa_output.delete("1.0", "end")
            self.text_rsa_output.insert("1.0", plaintext.decode("utf-8"))
        except ValueError:
             messagebox.showerror("Error", "Invalid Hex Input")
        except Exception as e:
            messagebox.showerror("Error", "Invalid Key or Corrupted Data")


    # =========================================================================
    # TAB 3: HASHING (SHA-256)
    # =========================================================================
    def setup_hashing_tab(self):
        """Sets up layout for Hashing."""
        tab = self.tab_hash
        tab.grid_columnconfigure(0, weight=1)

        # Header
        label_header = ctk.CTkLabel(tab, text="Hashing (SHA-256)", font=("Roboto", 20, "bold"))
        label_header.grid(row=0, column=0, pady=(10, 20))

        # Input
        label_input = ctk.CTkLabel(tab, text="Enter Text to Hash:")
        label_input.grid(row=1, column=0, sticky="w", padx=20)
        self.text_hash_input = ctk.CTkTextbox(tab, height=100)
        self.text_hash_input.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="ew")

        # Button
        btn_hash = ctk.CTkButton(tab, text="Generate Hash", command=self.generate_hash, fg_color="purple")
        btn_hash.grid(row=3, column=0, pady=10)

        # Output
        label_output = ctk.CTkLabel(tab, text="SHA-256 Digest (Hex):")
        label_output.grid(row=4, column=0, sticky="w", padx=20)
        self.text_hash_output = ctk.CTkTextbox(tab, height=80)
        self.text_hash_output.grid(row=5, column=0, padx=20, pady=(0, 20), sticky="ew")

    def generate_hash(self):
        """Generates SHA-256 digit of the input text."""
        message = self.text_hash_input.get("1.0", "end-1c").encode("utf-8")
        if not message:
            return
        
        digest = hashlib.sha256(message).hexdigest()
        
        self.text_hash_output.delete("1.0", "end")
        self.text_hash_output.insert("1.0", digest)


if __name__ == "__main__":
    app = EncryptionApp()
    app.mainloop()


import customtkinter as ctk
import sqlite3
import json
import math
import os
from PIL import Image, ImageTk, ImageDraw

# Install requirements if needed
# pip install customtkinter pillow

# Database File
DB_FILE = "users.db"
# Image File (if not present, a placeholder will be generated)
AUTH_IMAGE_FILE = "auth_bg.png"
# Tolerance radius for authentication (in pixels)
TOLERANCE_RADIUS = 20

def init_db():
    """Initializes the SQLite database and users table."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            points TEXT
        )
    """)
    conn.commit()
    conn.close()

class GraphicalAuthApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("PassPoints - Graphical Authentication")
        self.geometry("800x650")
        
        # Data storage for current session
        self.click_points = []
        
        # Load or Generate Image
        self.auth_image = self.load_or_generate_image()
        self.tk_image = ImageTk.PhotoImage(self.auth_image)
        
        # Layout
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.tab_view = ctk.CTkTabview(self)
        self.tab_view.pack(pady=20, padx=20, fill="both", expand=True)
        
        self.tab_signup = self.tab_view.add("Sign Up")
        self.tab_login = self.tab_view.add("Login")
        
        self.setup_tab(self.tab_signup, "Sign Up", self.on_signup_click, self.perform_signup)
        self.setup_tab(self.tab_login, "Login", self.on_login_click, self.perform_login)

    def load_or_generate_image(self):
        """Loads 'auth_bg.png' or generates a placeholder gradient image."""
        if os.path.exists(AUTH_IMAGE_FILE):
            try:
                img = Image.open(AUTH_IMAGE_FILE)
                img = img.resize((600, 400), Image.Resampling.LANCZOS)
                return img
            except Exception as e:
                print(f"Error loading image: {e}")
        
        # Generate Placeholder
        print("Generating placeholder image...")
        img = Image.new('RGB', (600, 400), color=(70, 70, 70))
        draw = ImageDraw.Draw(img)
        # Draw a simple pattern
        for i in range(0, 600, 20):
            draw.line([(i, 0), (i, 400)], fill=(80, 80, 80), width=1)
        for i in range(0, 400, 20):
            draw.line([(0, i), (600, i)], fill=(80, 80, 80), width=1)
        # Draw some distinctive shapes
        draw.rectangle([(100, 100), (200, 200)], outline=(100, 200, 255), width=3)
        draw.ellipse([(400, 150), (500, 250)], outline=(255, 100, 100), width=3)
        draw.polygon([(300, 300), (350, 350), (250, 350)], outline=(100, 255, 100), width=3)
        
        return img

    def setup_tab(self, parent, mode_name, click_handler, action_handler):
        # Username Frame
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(pady=10)
        
        ctk.CTkLabel(frame, text="Username:").pack(side="left", padx=5)
        entry = ctk.CTkEntry(frame, width=200)
        entry.pack(side="left", padx=5)
        
        # Store entry reference based on mode
        if mode_name == "Sign Up":
            self.signup_username = entry
            self.signup_status = ctk.CTkLabel(parent, text="Please enter username and click 3 points.", text_color="gray")
        else:
            self.login_username = entry
            self.login_status = ctk.CTkLabel(parent, text="Please enter username and click 3 points.", text_color="gray")
        
        # Canvas for Image
        canvas = ctk.CTkCanvas(parent, width=600, height=400, cursor="cross", highlightthickness=0)
        canvas.pack(pady=10)
        canvas.create_image(0, 0, image=self.tk_image, anchor="nw")
        
        # Bind Click Event
        canvas.bind("<Button-1>", lambda event, c=canvas, m=mode_name: click_handler(event, c, m))
        
        # Store canvas reference
        if mode_name == "Sign Up":
            self.signup_canvas = canvas
        else:
            self.login_canvas = canvas

        # Buttons
        btn_frame = ctk.CTkFrame(parent, fg_color="transparent")
        btn_frame.pack(pady=5)
        
        ctk.CTkButton(btn_frame, text="Clear/Reset", command=lambda m=mode_name: self.reset_points(m)).pack(side="left", padx=10)
        
        if mode_name == "Sign Up":
            self.signup_status.pack(pady=5)
        else:
            self.login_status.pack(pady=5)

    def reset_points(self, mode):
        self.click_points = []
        if mode == "Sign Up":
            self.signup_canvas.delete("temp_marker")
            self.signup_status.configure(text="Reset. Click 3 points.", text_color="gray")
        else:
            self.login_canvas.delete("temp_marker")
            self.login_status.configure(text="Reset. Click 3 points.", text_color="gray")

    def draw_marker(self, canvas, x, y):
        # Draw small circle
        r = 5
        canvas.create_oval(x-r, y-r, x+r, y+r, outline="yellow", width=2, tag="temp_marker")

    def on_signup_click(self, event, canvas, mode):
        if len(self.click_points) >= 3:
            return # Already got 3 points
            
        x, y = event.x, event.y
        self.click_points.append((x, y))
        self.draw_marker(canvas, x, y)
        
        remaining = 3 - len(self.click_points)
        self.signup_status.configure(text=f"Points recorded: {len(self.click_points)}. {remaining} to go.")
        
        if len(self.click_points) == 3:
            self.perform_signup()

    def perform_signup(self):
        username = self.signup_username.get().strip()
        if not username:
            self.signup_status.configure(text="Error: Username is empty!", text_color="red")
            # Keep points to allow user to just fill name
            return

        points_json = json.dumps(self.click_points)
        
        try:
            conn = sqlite3.connect(DB_FILE)
            cursor = conn.cursor()
            cursor.execute("INSERT INTO users (username, points) VALUES (?, ?)", (username, points_json))
            conn.commit()
            conn.close()
            self.signup_status.configure(text="Registration Successful! You can now Login.", text_color="green")
            self.click_points = [] 
        except sqlite3.IntegrityError:
            self.signup_status.configure(text="Error: Username already exists.", text_color="red")
        except Exception as e:
            self.signup_status.configure(text=f"Error: {e}", text_color="red")
            
    def on_login_click(self, event, canvas, mode):
        if len(self.click_points) >= 3:
            self.click_points = []
            canvas.delete("temp_marker")
            
        x, y = event.x, event.y
        self.click_points.append((x, y))
        self.draw_marker(canvas, x, y)
        
        if len(self.click_points) == 3:
            self.perform_login()

    def perform_login(self):
        username = self.login_username.get().strip()
        if not username:
            self.login_status.configure(text="Error: Username is empty!", text_color="red")
            return

        try:
            conn = sqlite3.connect(DB_FILE)
            cursor = conn.cursor()
            cursor.execute("SELECT points FROM users WHERE username = ?", (username,))
            result = cursor.fetchone()
            conn.close()
            
            if not result:
                self.login_status.configure(text="Error: User not found.", text_color="red")
                return
            
            stored_points = json.loads(result[0])
            
            if self.verify_points(self.click_points, stored_points):
                self.login_status.configure(text="ACCESS GRANTED", text_color="green")
            else:
                self.login_status.configure(text="ACCESS DENIED: Points do not match.", text_color="red")
                
        except Exception as e:
            self.login_status.configure(text=f"Error: {e}", text_color="red")

    def verify_points(self, current_points, stored_points):
        """
        Verifies if the current click points match the stored points 
        within the defined tolerance radius using Euclidean Distance.
        """
        if len(current_points) != 3 or len(stored_points) != 3:
            return False
            
        for i in range(3):
            x1, y1 = current_points[i]
            x2, y2 = stored_points[i]
            
            # Euclidean Distance Formula
            # d = sqrt((x2 - x1)^2 + (y2 - y1)^2)
            distance = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
            
            print(f"Point {i+1}: Distance = {distance:.2f}px (Tolerance: {TOLERANCE_RADIUS}px)")
            
            if distance > TOLERANCE_RADIUS:
                return False
                
        return True

if __name__ == "__main__":
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")
    
    init_db()
    
    app = GraphicalAuthApp()
    app.mainloop()

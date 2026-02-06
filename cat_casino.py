import customtkinter as ctk
import random
import time
import math

# --- GLOBAL SETTINGS ---
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# --- 1. PLINKO (MULTI-BALL & DIVIDER WALLS) ---
class PlinkoGame(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.title("🔴 MULTI-BALL PLINKO")
        self.geometry("600x850")
        
        self.gravity = 0.38
        self.damping = 0.55 
        self.active_balls = [] 

        self.ctrl_frame = ctk.CTkFrame(self)
        self.ctrl_frame.pack(pady=20, padx=20, fill="x")
        self.bet_entry = ctk.CTkEntry(self.ctrl_frame, placeholder_text="Bet")
        self.bet_entry.pack(side="left", padx=10)
        self.drop_btn = ctk.CTkButton(self.ctrl_frame, text="DROP BALL", command=self.start_drop, fg_color="#e74c3c")
        self.drop_btn.pack(side="left", padx=10)

        self.canvas = ctk.CTkCanvas(self, width=500, height=650, bg="#1a1a1a", highlightthickness=0)
        self.canvas.pack(pady=10)
        
        self.multipliers = [10.0, 3.0, 1.5, 0.2, 1.5, 3.0, 10.0]
        self.pegs = []
        self.draw_board()
        self.physics_loop()

    def draw_board(self):
        self.canvas.create_rectangle(0, 0, 10, 650, fill="#2c3e50", outline="")
        self.canvas.create_rectangle(490, 0, 500, 650, fill="#2c3e50", outline="")
        
        rows = 10
        for r in range(rows):
            dots = r + 3
            spacing = 45
            start_x = 250 - (dots - 1) * spacing / 2
            y = 100 + r * 50
            for i in range(dots):
                x = start_x + i * spacing
                self.canvas.create_oval(x-4, y-4, x+4, y+4, fill="#555")
                self.pegs.append((x, y))

        for i, mult in enumerate(self.multipliers):
            x = 65 + i * 62
            color = "#e74c3c" if mult >= 1.5 else "#444"
            self.canvas.create_rectangle(x-28, 600, x+28, 630, fill=color, outline="white")
            self.canvas.create_text(x, 615, text=f"{mult}x", fill="white", font=("Arial", 11, "bold"))
            if i < len(self.multipliers):
                wall_x = x + 31
                self.canvas.create_rectangle(wall_x-2, 540, wall_x+2, 650, fill="#34495e", outline="")

    def start_drop(self):
        try: bet = float(self.bet_entry.get())
        except: return
        if bet > self.parent.balance or bet <= 0: return
        self.parent.update_balance(-bet)
        
        ball_id = self.canvas.create_oval(0, 0, 14, 14, fill="#f1c40f", outline="orange")
        ball_data = {"id": ball_id, "x": 250 + random.uniform(-10, 10), "y": 50, "vx": random.uniform(-1, 1), "vy": 0, "bet": bet}
        self.active_balls.append(ball_data)

    def physics_loop(self):
        balls_to_remove = []
        for ball in self.active_balls:
            ball["vy"] += self.gravity
            ball["x"] += ball["vx"]
            ball["y"] += ball["vy"]

            if ball["x"] <= 17:
                ball["x"], ball["vx"] = 17, ball["vx"] * -self.damping
            elif ball["x"] >= 483:
                ball["x"], ball["vx"] = 483, ball["vx"] * -self.damping

            if ball["y"] > 540:
                for i in range(len(self.multipliers)):
                    wall_x = 65 + i * 62 + 31
                    if abs(ball["x"] - wall_x) < 5:
                        ball["vx"] *= -0.3
                        ball["x"] = wall_x - 6 if ball["x"] < wall_x else wall_x + 6

            for px, py in self.pegs:
                dx, dy = ball["x"] - px, ball["y"] - py
                dist = math.sqrt(dx*dx + dy*dy)
                if dist < 14:
                    nx, ny = dx / dist, dy / dist
                    dot = ball["vx"] * nx + ball["vy"] * ny
                    ball["vx"], ball["vy"] = (ball["vx"] - 2 * dot * nx) * self.damping, (ball["vy"] - 2 * dot * ny) * self.damping
                    ball["x"], ball["y"] = px + nx * 15, py + ny * 15
                    ball["vx"] += random.uniform(-0.5, 0.5)

            self.canvas.coords(ball["id"], ball["x"]-7, ball["y"]-7, ball["x"]+7, ball["y"]+7)
            if ball["y"] > 600:
                idx = max(0, min(len(self.multipliers)-1, int((ball["x"] - 35) / 62)))
                self.parent.update_balance(ball["bet"] * self.multipliers[idx])
                self.canvas.delete(ball["id"])
                balls_to_remove.append(ball)

        for b in balls_to_remove:
            if b in self.active_balls: self.active_balls.remove(b)
        self.after(15, self.physics_loop)

# --- 2. CHICKEN JUMP (DIFFICULTY MODES) ---
class ChickenGame(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.title("🍗 CHICKEN JUMP")
        self.geometry("800x520")
        self.active_game, self.current_step = False, 0
        
        # Difficulty Config
        self.difficulty_map = {
            "EASY": {"risk": 0.07, "mult": 1.10, "color": "#2ecc71"},
            "MEDIUM": {"risk": 0.15, "mult": 1.25, "color": "#f1c40f"},
            "HARD": {"risk": 0.25, "mult": 1.60, "color": "#e74c3c"}
        }

        self.top = ctk.CTkFrame(self)
        self.top.pack(pady=20, padx=20, fill="x")
        
        self.bet_entry = ctk.CTkEntry(self.top, placeholder_text="Bet", width=80)
        self.bet_entry.pack(side="left", padx=10)

        self.diff_select = ctk.CTkComboBox(self.top, values=["EASY", "MEDIUM", "HARD"], width=100)
        self.diff_select.set("MEDIUM")
        self.diff_select.pack(side="left", padx=10)

        self.start_btn = ctk.CTkButton(self.top, text="START", command=self.start_game, fg_color="#f1c40f", text_color="black")
        self.start_btn.pack(side="left", padx=10)

        self.canvas = ctk.CTkCanvas(self, height=150, bg="#2c3e50", highlightthickness=0)
        self.canvas.pack(pady=10, fill="x", padx=40)
        
        self.mult_label = ctk.CTkLabel(self, text="Multiplier: 1.00x", font=("Arial", 24, "bold"))
        self.mult_label.pack(pady=5)

        self.jump_btn = ctk.CTkButton(self, text="JUMP! 🦘", state="disabled", command=self.jump)
        self.jump_btn.pack(pady=5)
        self.cash_btn = ctk.CTkButton(self, text="CASH OUT", state="disabled", command=self.cash_out, fg_color="#2ecc71")
        self.cash_btn.pack(pady=5)
        self.draw_road()

    def draw_road(self):
        self.canvas.delete("all")
        for i in range(9):
            x = 50 + (i * 85)
            c = "#1abc9c" if i <= self.current_step else "#34495e"
            self.canvas.create_oval(x-20, 110, x+20, 140, fill=c, outline="white")
        self.chicken = self.canvas.create_text(50 + (self.current_step * 85), 100, text="🐥", font=("Arial", 30))

    def start_game(self):
        try: bet = float(self.bet_entry.get())
        except: return
        if bet > self.parent.balance or bet <= 0: return
        
        self.diff_settings = self.difficulty_map[self.diff_select.get()]
        self.parent.update_balance(-bet)
        self.bet_amount, self.active_game, self.current_step = bet, True, 0
        self.mult_label.configure(text="Multiplier: 1.00x", text_color=self.diff_settings["color"])
        self.draw_road()
        self.jump_btn.configure(state="normal", fg_color=self.diff_settings["color"])
        self.start_btn.configure(state="disabled")

    def jump(self):
        if not self.active_game: return
        # Risk increases slightly with each step
        current_risk = self.diff_settings["risk"] + (self.current_step * 0.01)
        
        if random.random() < current_risk:
            self.game_over(False)
        else:
            self.current_step += 1
            mult = round(self.diff_settings["mult"] ** self.current_step, 2)
            self.mult_label.configure(text=f"Multiplier: {mult:.2f}x")
            self.draw_road()
            self.cash_btn.configure(state="normal")
            if self.current_step == 8: self.cash_out()

    def cash_out(self):
        mult = round(self.diff_settings["mult"] ** self.current_step, 2)
        self.parent.update_balance(self.bet_amount * mult)
        self.game_over(True)

    def game_over(self, won):
        self.active_game = False
        self.start_btn.configure(state="normal")
        self.jump_btn.configure(state="disabled")
        self.cash_btn.configure(state="disabled")
        if not won: self.canvas.itemconfig(self.chicken, text="💀")

# --- 3. MINES ---
class MinesGame(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.title("💣 MINES")
        self.geometry("500x750")
        self.active_game = False
        self.buttons = []
        ctrl = ctk.CTkFrame(self)
        ctrl.pack(pady=20, padx=20, fill="x")
        self.bet_entry = ctk.CTkEntry(ctrl, placeholder_text="Bet", width=100)
        self.bet_entry.pack(side="left", padx=5)
        self.mine_select = ctk.CTkComboBox(ctrl, values=[str(i) for i in range(1, 24)], width=70)
        self.mine_select.set("3")
        self.mine_select.pack(side="left", padx=5)
        self.start_btn = ctk.CTkButton(ctrl, text="START", command=self.start_game)
        self.start_btn.pack(side="left", padx=5)
        self.mult_label = ctk.CTkLabel(self, text="Multiplier: 1.00x", font=("Arial", 28, "bold"), text_color="#3498db")
        self.mult_label.pack(pady=10)
        self.grid_frame = ctk.CTkFrame(self)
        self.grid_frame.pack(pady=10)
        for i in range(25):
            btn = ctk.CTkButton(self.grid_frame, text="?", width=60, height=60, fg_color="#2c3e50", command=lambda i=i: self.click(i))
            btn.grid(row=i//5, column=i%5, padx=2, pady=2)
            self.buttons.append(btn)
        self.cash_btn = ctk.CTkButton(self, text="CASH OUT", state="disabled", command=self.cash_out, fg_color="#2ecc71")
        self.cash_btn.pack(pady=20)

    def start_game(self):
        try: bet = float(self.bet_entry.get())
        except: return
        if bet > self.parent.balance: return
        self.parent.update_balance(-bet)
        self.bet_amount, self.active_game, self.revealed = bet, True, 0
        self.mult_label.configure(text="Multiplier: 1.00x")
        self.grid_data = ['G']*25
        self.m_count = int(self.mine_select.get())
        for m in random.sample(range(25), self.m_count): self.grid_data[m] = 'M'
        for b in self.buttons: b.configure(text="?", fg_color="#2c3e50", state="normal")
        self.cash_btn.configure(state="normal")

    def click(self, i):
        if not self.active_game: return
        if self.grid_data[i] == 'M': self.game_over(False)
        else:
            self.revealed += 1
            mult = self.calculate_multiplier()
            self.mult_label.configure(text=f"Multiplier: {mult:.2f}x")
            self.buttons[i].configure(text="💎", fg_color="#27ae60", state="disabled")

    def calculate_multiplier(self):
        def nCr(n, r):
            f = math.factorial
            return f(n) // f(r) // f(n-r)
        total_tiles, total_mines = 25, self.m_count
        total_gems = total_tiles - total_mines
        prob = nCr(total_gems, self.revealed) / nCr(total_tiles, self.revealed)
        return round(0.99 / prob, 2)

    def cash_out(self):
        mult = self.calculate_multiplier()
        self.parent.update_balance(self.bet_amount * mult)
        self.game_over(True)

    def game_over(self, won):
        self.active_game = False
        self.cash_btn.configure(state="disabled")
        for i, v in enumerate(self.grid_data):
            if v == 'M': self.buttons[i].configure(text="💣", fg_color="#e74c3c")
            self.buttons[i].configure(state="disabled")

# --- 4. CRASH ---
class CrashGame(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.title("🚀 CRASH")
        self.geometry("400x500")
        self.multiplier, self.running = 1.00, False
        self.label = ctk.CTkLabel(self, text="1.00x", font=("Arial", 60, "bold"))
        self.label.pack(pady=60)
        self.bet_entry = ctk.CTkEntry(self, placeholder_text="Bet")
        self.bet_entry.pack(pady=10)
        self.btn = ctk.CTkButton(self, text="PLACE BET", fg_color="#9b59b6", command=self.handle)
        self.btn.pack(pady=20)

    def handle(self):
        if not self.running: self.start()
        else: self.cash()

    def start(self):
        try: bet = float(self.bet_entry.get())
        except: return
        if bet > self.parent.balance: return 
        self.bet = bet
        self.parent.update_balance(-bet)
        self.multiplier, self.running = 1.00, True
        self.crash_pt = round(99 / (random.uniform(1, 100)), 2)
        self.btn.configure(text="CASH OUT", fg_color="#2ecc71")
        self.tick()

    def tick(self):
        if self.running:
            if self.multiplier >= self.crash_pt: self.end()
            else:
                self.multiplier += 0.01 + (self.multiplier * 0.002)
                self.label.configure(text=f"{self.multiplier:.2f}x")
                self.after(50, self.tick)

    def cash(self):
        self.running = False
        self.parent.update_balance(self.bet * self.multiplier)
        self.btn.configure(text="PLACE BET", fg_color="#9b59b6")

    def end(self):
        self.running = False
        self.label.configure(text="BUST", text_color="#e74c3c")
        self.btn.configure(text="TRY AGAIN", fg_color="#9b59b6")

# --- 5. LIMBO ---
class LimboGame(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.title("⚡ LIMBO")
        self.geometry("400x500")
        self.label = ctk.CTkLabel(self, text="1.00x", font=("Arial", 60, "bold"), text_color="#e67e22")
        self.label.pack(pady=60)
        self.bet_entry = ctk.CTkEntry(self, placeholder_text="Bet Amount")
        self.bet_entry.pack(pady=5)
        self.target_entry = ctk.CTkEntry(self, placeholder_text="Target (e.g. 2.00)")
        self.target_entry.pack(pady=5)
        self.btn = ctk.CTkButton(self, text="BET", fg_color="#e67e22", command=self.play)
        self.btn.pack(pady=20)

    def play(self):
        try:
            bet, target = float(self.bet_entry.get()), float(self.target_entry.get())
        except: return
        if bet > self.parent.balance or bet <= 0: return
        self.parent.update_balance(-bet)
        result = round(99 / (random.uniform(1, 100)), 2)
        self.label.configure(text=f"{result:.2f}x")
        if result >= target:
            self.parent.update_balance(bet * target)
            self.label.configure(text_color="#2ecc71")
        else:
            self.label.configure(text_color="#e74c3c")

# --- 6. MAIN DASHBOARD ---
class CatCasinoApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("🐱 STAKE THE CAT | DASHBOARD")
        self.geometry("1000x600")
        self.balance = 1000.00
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.sidebar = ctk.CTkFrame(self, width=220)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        ctk.CTkLabel(self.sidebar, text="🐱 STAKE THE CAT", font=("Arial", 22, "bold")).pack(pady=30)
        self.balance_label = ctk.CTkLabel(self.sidebar, text=f"BALANCE:\n${self.balance:,.2f}", font=("Arial", 18), text_color="#2ecc71")
        self.balance_label.pack(pady=20)
        self.main = ctk.CTkFrame(self, fg_color="transparent")
        self.main.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.grid_frame = ctk.CTkFrame(self.main, fg_color="transparent")
        self.grid_frame.pack(expand=True)
        games = [("MINES", "#3498db"), ("CRASH", "#9b59b6"), ("PLINKO", "#e74c3c"), ("CHICKEN", "#f1c40f"), ("LIMBO", "#e67e22")]
        for i, (name, color) in enumerate(games):
            btn = ctk.CTkButton(self.grid_frame, text=name, fg_color=color, height=120, width=160, font=("Arial", 16, "bold"), command=lambda n=name: self.launch_game(n))
            btn.grid(row=i//3, column=i%3, padx=15, pady=15)

    def update_balance(self, amount):
        self.balance += amount
        self.balance_label.configure(text=f"BALANCE:\n${self.balance:,.2f}")

    def launch_game(self, name):
        if name == "CRASH": CrashGame(self)
        elif name == "MINES": MinesGame(self)
        elif name == "CHICKEN": ChickenGame(self)
        elif name == "PLINKO": PlinkoGame(self)
        elif name == "LIMBO": LimboGame(self)

if __name__ == "__main__":
    app = CatCasinoApp()
    app.mainloop()
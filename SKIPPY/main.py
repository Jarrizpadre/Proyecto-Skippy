import math
import random
import sys
import threading
import time
import tkinter as tk
import subprocess

# ==========================================
# MOTOR DE VOZ NATIVO DE WINDOWS (POWERSHELL)
# ==========================================
_voice_lock = threading.Lock()

def _reproducir_texto(texto, callback_hablando=None):
    def speak():
        if callback_hablando:
            callback_hablando(True)
        try:
            texto_limpio = texto.replace('"', '').replace("'", "")
            cmd = f'Add-Type -AssemblyName System.Speech; $synth = New-Object System.Speech.Synthesis.SpeechSynthesizer; $synth.Speak("{texto_limpio}");'
            
            if sys.platform == "win32":
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                subprocess.run(
                    ["powershell", "-Command", cmd],
                    startupinfo=startupinfo,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
            else:
                subprocess.run(["powershell", "-Command", cmd])
        except Exception as e:
            print(f"[VOZ ERROR]: {e}")
        finally:
            if callback_hablando:
                callback_hablando(False)

    with _voice_lock:
        speak()

def hablar_skippy(texto, callback_hablando=None):
    hilo = threading.Thread(
        target=_reproducir_texto, args=(texto, callback_hablando), daemon=True
    )
    hilo.start()


# ==========================================
# INTERFAZ PRINCIPAL SKIPPY ROBOT OS
# ==========================================
class NothingSkippyRobotOS:

    def __init__(self, root):
        self.root = root
        self.root.title("SKIPPY v5.0")
        self.root.geometry("1000x880")
        self.root.minsize(880, 720)
        self.root.configure(bg="#050505")

        # Estado interno del sistema
        self.municion_maxima = 12
        self.municion_actual = 12
        self.is_blinking = False
        self.blink_counter = 0
        self.is_speaking = False
        self.anim_tick = 0

        # Expresiones disponibles: 'HAPPY', 'SPEAKING', 'FIRING', 'CRITICAL', 'RELOAD', 'LOVE', 'SURPRISED'
        self.expresion_actual = "HAPPY"
        self.tiempo_expresion_temp = 0

        # Paleta de colores Nothing / Neo-Cyber
        self.C_BG = "#050505"
        self.C_SURFACE = "#0A0A0A"
        self.C_CARD = "#121212"
        self.C_BORDER = "#1E1E1E"
        self.C_WHITE = "#F5F5F5"
        self.C_GRAY_TEXT = "#666666"
        self.C_CYAN = "#00E5FF"
        self.C_GREEN = "#39FF14"
        self.C_RED = "#D71921"
        self.C_PINK = "#FF2A85"

        self._construir_ui()
        self._loop_animacion()

    def _construir_ui(self):
        # 1. Cabecera Nothing OS
        top_bar = tk.Frame(self.root, bg=self.C_BG)
        top_bar.pack(fill="x", padx=40, pady=(20, 0))

        lbl_title = tk.Label(
            top_bar,
<<<<<<< HEAD
            text="SKIPPY",
=======
            text="SKIPPY (R) ROBOT",
>>>>>>> fb4f549cfa87b6ddd7f6fd3738f2ad9028f59d33
            font=("Consolas", 22, "bold"),
            fg=self.C_WHITE,
            bg=self.C_BG,
        )
        lbl_title.pack(side="left")

        lbl_version = tk.Label(
            top_bar,
            text="SYS.VER 5.0 // DISPLAY MATRIX",
            font=("Consolas", 9),
            fg=self.C_GRAY_TEXT,
            bg=self.C_BG,
        )
        lbl_version.pack(side="left", padx=15, pady=(8, 0))

        self.lbl_status_badge = tk.Label(
            top_bar,
            text="● ONLINE",
            font=("Consolas", 11, "bold"),
            fg=self.C_CYAN,
            bg=self.C_BG,
        )
        self.lbl_status_badge.pack(side="right")

        sep_top = tk.Frame(self.root, bg=self.C_BORDER, height=1)
        sep_top.pack(fill="x", padx=40, pady=10)

        # 2. Canvas para el Casco de Robot y la Pantalla Expresiva
        self.canvas_frame = tk.Frame(
            self.root,
            bg=self.C_SURFACE,
            highlightbackground=self.C_BORDER,
            highlightthickness=1,
        )
        self.canvas_frame.pack(fill="both", expand=True, padx=40, pady=5)

        self.canvas = tk.Canvas(
            self.canvas_frame,
            bg=self.C_SURFACE,
            highlightthickness=0,
            cursor="hand2",
        )
        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<Button-1>", self.cmd_click_cara)

        # 3. Widgets de Información Táctica
        cards_frame = tk.Frame(self.root, bg=self.C_BG)
        cards_frame.pack(fill="x", padx=40, pady=10)

        self.card_ammo_val, self.card_ammo_bar = self._crear_widget_ammo(
            cards_frame, "(AMMO) CAPACITY", 0
        )
        self.card_status_val = self._crear_widget_info(
            cards_frame, "(SYSTEM) DIAGNOSTIC", "STANDBY", 1
        )
        self.card_expr_val = self._crear_widget_info(
            cards_frame, "(DISPLAY) MODE", "HAPPY", 2
        )

        cards_frame.columnconfigure(0, weight=1)
        cards_frame.columnconfigure(1, weight=1)
        cards_frame.columnconfigure(2, weight=1)

        # 4. Consola Terminal
        console_frame = tk.Frame(
            self.root,
            bg=self.C_SURFACE,
            highlightbackground=self.C_BORDER,
            highlightthickness=1,
        )
        console_frame.pack(fill="x", padx=40, pady=5)

        self.lbl_console = tk.Label(
            console_frame,
            text="> Skippy listo. Haz clic en la pantalla o usa los botones inferiores.",
            font=("Consolas", 11),
            fg=self.C_WHITE,
            bg=self.C_SURFACE,
            anchor="w",
            padx=15,
            pady=10,
        )
        self.lbl_console.pack(fill="x")

        # 5. Botonera Principal
        btn_frame = tk.Frame(self.root, bg=self.C_BG)
        btn_frame.pack(fill="x", padx=40, pady=(10, 25))

        self._crear_boton(btn_frame, "[1] SALUDAR / AMOR", self.cmd_saludar, 0)
        self._crear_boton(
            btn_frame, "[2] DISPARAR", self.cmd_gastar, 1, red_alert=True
        )
        self._crear_boton(btn_frame, "[3] RECARGAR", self.cmd_recargar, 2)

        for i in range(3):
            btn_frame.columnconfigure(i, weight=1)

    # -----------------------------------------------------------------
    # CONSTRUCTORES DE WIDGETS
    # -----------------------------------------------------------------
    def _crear_widget_info(self, parent, titulo, valor, col):
        card = tk.Frame(
            parent,
            bg=self.C_CARD,
            highlightbackground=self.C_BORDER,
            highlightthickness=1,
        )
        card.grid(row=0, column=col, padx=4, sticky="nsew")

        tk.Label(
            card,
            text=titulo,
            font=("Consolas", 8, "bold"),
            fg=self.C_GRAY_TEXT,
            bg=self.C_CARD,
        ).pack(anchor="w", padx=12, pady=(8, 2))

        lbl_val = tk.Label(
            card,
            text=valor,
            font=("Consolas", 13, "bold"),
            fg=self.C_WHITE,
            bg=self.C_CARD,
        )
        lbl_val.pack(anchor="w", padx=12, pady=(0, 8))

        return lbl_val

    def _crear_widget_ammo(self, parent, titulo, col):
        card = tk.Frame(
            parent,
            bg=self.C_CARD,
            highlightbackground=self.C_BORDER,
            highlightthickness=1,
        )
        card.grid(row=0, column=col, padx=4, sticky="nsew")

        tk.Label(
            card,
            text=titulo,
            font=("Consolas", 8, "bold"),
            fg=self.C_GRAY_TEXT,
            bg=self.C_CARD,
        ).pack(anchor="w", padx=12, pady=(8, 2))

        lbl_val = tk.Label(
            card,
            text="12 / 12",
            font=("Consolas", 13, "bold"),
            fg=self.C_WHITE,
            bg=self.C_CARD,
        )
        lbl_val.pack(anchor="w", padx=12, pady=(0, 2))

        bar_canvas = tk.Canvas(
            card, height=10, bg=self.C_CARD, highlightthickness=0
        )
        bar_canvas.pack(fill="x", padx=12, pady=(0, 8))

        return lbl_val, bar_canvas

    def _actualizar_barra_ammo(self):
        self.card_ammo_bar.delete("all")
        w = self.card_ammo_bar.winfo_width()
        if w < 10:
            w = 180

        total_dots = 12
        dot_w = (w - (total_dots * 2)) / total_dots

        for i in range(total_dots):
            x0 = i * (dot_w + 2)
            x1 = x0 + dot_w
            color = (
                self.C_CYAN if i < self.municion_actual else self.C_BORDER
            )
            if self.municion_actual <= 3 and i < self.municion_actual:
                color = self.C_RED
            self.card_ammo_bar.create_rectangle(
                x0, 2, x1, 8, fill=color, outline=""
            )

    def _crear_boton(self, parent, texto, comando, col, red_alert=False):
        btn = tk.Button(
            parent,
            text=texto,
            command=comando,
            font=("Consolas", 10, "bold"),
            bg=self.C_SURFACE,
            fg=self.C_RED if red_alert else self.C_WHITE,
            activebackground=self.C_WHITE,
            activeforeground=self.C_BG,
            bd=0,
            relief="flat",
            highlightbackground=self.C_BORDER,
            highlightthickness=1,
            cursor="hand2",
            pady=12,
        )
        btn.grid(row=0, column=col, padx=4, sticky="nsew")

        btn.bind(
            "<Enter>",
            lambda e: btn.config(
                bg=self.C_WHITE, fg=self.C_BG, highlightbackground=self.C_WHITE
            ),
        )
        btn.bind(
            "<Leave>",
            lambda e: btn.config(
                bg=self.C_SURFACE,
                fg=self.C_RED if red_alert else self.C_WHITE,
                highlightbackground=self.C_BORDER,
            ),
        )

    # -----------------------------------------------------------------
    # DIBUJO Y ANIMACIÓN DEL ROBOT
    # -----------------------------------------------------------------
    def _dibujar_corazon(self, cx, cy, size, color):
        points = []
        for t in range(0, 360, 10):
            rad = math.radians(t)
            x = 16 * (math.sin(rad) ** 3)
            y = -(
                13 * math.cos(rad)
                - 5 * math.cos(2 * rad)
                - 2 * math.cos(3 * rad)
                - math.cos(4 * rad)
            )
            points.append(cx + x * (size / 16))
            points.append(cy + y * (size / 16))
        self.canvas.create_polygon(points, fill=color, outline="")

    def _dibujar_pantalla_robot(self):
        self.canvas.delete("all")
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()

        if w < 10:
            w = 800
            h = 360

        cx = w / 2
        float_offset = math.sin(self.anim_tick * 0.05) * 4
        cy = (h / 2) + float_offset

        # 1. CASCO / ESTRUCTURA DE ROBOT
        hw, hh = 190, 130

        # Antenas superiores
        for side in (-1, 1):
            ax1 = cx + (side * 90)
            ay1 = cy - hh + 10
            ax2 = cx + (side * 125)
            ay2 = cy - hh - 35
            self.canvas.create_line(
                ax1, ay1, ax2, ay2, fill=self.C_WHITE, width=4
            )
            self.canvas.create_oval(
                ax2 - 8,
                ay2 - 8,
                ax2 + 8,
                ay2 + 8,
                fill=self.C_CYAN,
                outline=self.C_WHITE,
                width=2,
            )

        # Orejeras laterales
        for side in (-1, 1):
            ex = cx + (side * (hw + 10))
            self.canvas.create_oval(
                ex - 22,
                cy - 40,
                ex + 22,
                cy + 40,
                fill="#1A1A1A",
                outline=self.C_BORDER,
                width=2,
            )
            self.canvas.create_line(
                ex, cy - 30, ex, cy + 30, fill=self.C_CYAN, width=3
            )

        # Cuerpo del casco
        self.canvas.create_oval(
            cx - hw,
            cy - hh,
            cx + hw,
            cy + hh,
            fill="#12161A",
            outline=self.C_BORDER,
            width=3,
        )

        # Marco de pantalla
        sw, sh = 150, 95
        self.canvas.create_oval(
            cx - sw,
            cy - sh,
            cx + sw,
            cy + sh,
            fill="#03080C",
            outline=self.C_CYAN,
            width=2,
        )

        # 2. PANTALLA EXPRESIVA DINÁMICA
        expr = "SPEAKING" if self.is_speaking else self.expresion_actual

        if expr == "HAPPY":
            for side in (-1, 1):
                ox = cx + (side * 55)
                oy = cy - 15
                if self.is_blinking:
                    self.canvas.create_line(
                        ox - 18, oy, ox + 18, oy, fill=self.C_CYAN, width=4
                    )
                else:
                    self.canvas.create_oval(
                        ox - 16,
                        oy - 16,
                        ox + 16,
                        oy + 16,
                        fill=self.C_CYAN,
                        outline="",
                    )
                    self.canvas.create_oval(
                        ox - 5,
                        oy - 5,
                        ox + 5,
                        oy + 5,
                        fill=self.C_WHITE,
                        outline="",
                    )

            self.canvas.create_arc(
                cx - 50,
                cy - 20,
                cx + 50,
                cy + 45,
                start=200,
                extent=140,
                style="chord",
                fill=self.C_CYAN,
                outline="",
            )

        elif expr == "SPEAKING":
            bar_count = 13
            spacing = 14
            for i in range(bar_count):
                bx = cx - ((bar_count // 2) * spacing) + (i * spacing)
                h_val = int(
                    abs(
                        math.sin((self.anim_tick * 0.2) + (i * 0.4)) * 50
                        + random.randint(5, 20)
                    )
                )
                self.canvas.create_rectangle(
                    bx - 4,
                    cy - (h_val / 2),
                    bx + 4,
                    cy + (h_val / 2),
                    fill=self.C_GREEN,
                    outline="",
                )

        elif expr == "FIRING":
            for side in (-1, 1):
                ox = cx + (side * 55)
                oy = cy - 15
                self.canvas.create_oval(
                    ox - 14,
                    oy - 14,
                    ox + 14,
                    oy + 14,
                    fill=self.C_RED,
                    outline="",
                )
                self.canvas.create_line(
                    ox - (side * 22),
                    oy - 22,
                    ox + (side * 15),
                    oy - 10,
                    fill=self.C_WHITE,
                    width=4,
                )

            self.canvas.create_rectangle(
                cx - 40, cy + 15, cx + 40, cy + 45, outline=self.C_RED, width=3
            )
            for dx in range(-30, 40, 15):
                self.canvas.create_line(
                    cx + dx, cy + 15, cx + dx, cy + 45, fill=self.C_WHITE, width=2
                )

        elif expr == "CRITICAL":
            tx, ty = cx, cy - 5
            points = [tx, ty - 45, tx - 45, ty + 35, tx + 45, ty + 35]
            self.canvas.create_polygon(points, fill=self.C_RED, outline="")
            self.canvas.create_line(
                tx, ty - 25, tx, ty + 10, fill=self.C_WHITE, width=6
            )
            self.canvas.create_oval(
                tx - 3, ty + 20, tx + 3, ty + 26, fill=self.C_WHITE, outline=""
            )

        elif expr == "RELOAD":
            num_dots = 10
            spin_offset = (self.anim_tick * 0.3) % (2 * math.pi)
            for i in range(num_dots):
                angle = spin_offset + (i * (2 * math.pi / num_dots))
                rx = cx + math.cos(angle) * 35
                ry = cy + math.sin(angle) * 35
                dot_size = 2 + (i * 0.6)
                self.canvas.create_oval(
                    rx - dot_size,
                    ry - dot_size,
                    rx + dot_size,
                    ry + dot_size,
                    fill=self.C_GREEN,
                    outline="",
                )

        elif expr == "LOVE":
            self._dibujar_corazon(cx - 55, cy - 15, 2.2, self.C_PINK)
            self._dibujar_corazon(cx + 55, cy - 15, 2.2, self.C_PINK)
            self.canvas.create_arc(
                cx - 30,
                cy,
                cx,
                cy + 30,
                start=200,
                extent=140,
                style="arc",
                outline=self.C_PINK,
                width=3,
            )
            self.canvas.create_arc(
                cx,
                cy,
                cx + 30,
                cy + 30,
                start=200,
                extent=140,
                style="arc",
                outline=self.C_PINK,
                width=3,
            )

        elif expr == "SURPRISED":
            self.canvas.create_line(
                cx, cy - 40, cx, cy + 10, fill=self.C_CYAN, width=12
            )
            self.canvas.create_oval(
                cx - 6, cy + 25, cx + 6, cy + 37, fill=self.C_CYAN, outline=""
            )

    def _loop_animacion(self):
        self.anim_tick += 1

        if not self.is_blinking and random.randint(1, 40) == 1:
            self.is_blinking = True
            self.blink_counter = 0

        if self.is_blinking:
            self.blink_counter += 1
            if self.blink_counter > 3:
                self.is_blinking = False

        if self.tiempo_expresion_temp > 0:
            self.tiempo_expresion_temp -= 1
            if self.tiempo_expresion_temp == 0:
                self.expresion_actual = (
                    "HAPPY" if self.municion_actual > 3 else "CRITICAL"
                )

        self.card_expr_val.config(text=self.expresion_actual)
        self._actualizar_barra_ammo()
        self._dibujar_pantalla_robot()

        self.root.after(40, self._loop_animacion)

    # -----------------------------------------------------------------
    # ACCIONES Y VOZ
    # -----------------------------------------------------------------
    def set_speaking_state(self, val):
        self.is_speaking = val

    def cmd_click_cara(self, event):
        expresiones = ["HAPPY", "LOVE", "SURPRISED", "RELOAD"]
        idx = (
            expresiones.index(self.expresion_actual)
            if self.expresion_actual in expresiones
            else 0
        )
        self.expresion_actual = expresiones[(idx + 1) % len(expresiones)]
        self.tiempo_expresion_temp = 70

        frases = [
            "Me gusta interactuar contigo.",
            "Cambiando matriz visual.",
            "No me toques la pantalla cibernetico.",
            "Skippy en modo diagnostico visual.",
        ]
        texto = random.choice(frases)
        self.lbl_console.config(text=f"> {texto}")
        hablar_skippy(texto, self.set_speaking_state)

    def cmd_gastar(self):
        if self.municion_actual > 0:
            self.municion_actual -= 1

        self.card_ammo_val.config(text=f"{self.municion_actual} / 12")

        if self.municion_actual == 0:
            self.expresion_actual = "CRITICAL"
            texto = "Recarga gilipollas. Sin municion no hay nada que hacer."
            self.card_status_val.config(text="EMPTY", fg=self.C_RED)
        elif self.municion_actual <= 3:
            self.expresion_actual = "CRITICAL"
            texto = "Illo te quedan pocas balas recarga o muere."
            self.card_status_val.config(text="CRITICAL", fg=self.C_RED)
        else:
            self.expresion_actual = "FIRING"
            self.tiempo_expresion_temp = 50
            texto = "Una bala menos una muerte mas jaja."
            self.card_status_val.config(text="FIRING", fg=self.C_WHITE)

        self.lbl_console.config(text=f"> {texto}")
        hablar_skippy(texto, self.set_speaking_state)

    def cmd_recargar(self):
        self.municion_actual = 12
        self.expresion_actual = "RELOAD"
        self.tiempo_expresion_temp = 80
        self.card_ammo_val.config(text="12 / 12")
        self.card_status_val.config(text="STANDBY", fg=self.C_WHITE)
        texto = "Cargador lleno. Reiniciando simulacion."
        self.lbl_console.config(text=f"> {texto}")
        hablar_skippy(texto, self.set_speaking_state)

    def cmd_saludar(self):
        self.expresion_actual = "LOVE"
        self.tiempo_expresion_temp = 70
        texto = "Hola Franmi. Todo listo para matar."
        self.lbl_console.config(text=f"> {texto}")
        hablar_skippy(texto, self.set_speaking_state)


if __name__ == "__main__":
    root = tk.Tk()
    app = NothingSkippyRobotOS(root)
    root.mainloop()

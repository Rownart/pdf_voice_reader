import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk


class ReaderView:
    def __init__(self, root):
        self.root = root
        self.root.title("Liseuse Vocale PDF")
        self.root.geometry("760x560")
        self.root.configure(padx=15, pady=15)
        self._create_widgets()

    def _create_widgets(self):
        # --- 1. Book selection ---
        file_frame = ttk.LabelFrame(self.root, text="Livre PDF", padding=10)
        file_frame.pack(fill="x", pady=(0, 10))

        self.btn_open = ttk.Button(file_frame, text="📂 Ouvrir un PDF")
        self.btn_open.pack(side="left", padx=(0, 10))

        ttk.Label(file_frame, text="Page départ :").pack(side="left", padx=(0, 5))
        self.spin_start_page = ttk.Spinbox(file_frame, from_=1, to=9999, width=5)
        self.spin_start_page.set(13)
        self.spin_start_page.pack(side="left", padx=(0, 10))

        self.lbl_file = ttk.Label(file_frame, text="Aucun livre chargé", foreground="#555555")
        self.lbl_file.pack(side="left", fill="x", expand=True)

        # --- 2. Voice settings ---
        settings_frame = ttk.LabelFrame(self.root, text="Réglages vocaux", padding=10)
        settings_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(settings_frame, text="Voix :").pack(side="left", padx=(0, 5))
        self.combo_voice = ttk.Combobox(
            settings_frame,
            values=[
                "fr-FR-VivienneMultilingualNeural",
                "fr-FR-RemyMultilingualNeural",
                "fr-FR-DeniseNeural",
                "fr-FR-HenriNeural",
            ],
            width=32,
            state="readonly",
        )
        self.combo_voice.set("fr-FR-VivienneMultilingualNeural")
        self.combo_voice.pack(side="left", padx=(0, 15))

        ttk.Label(settings_frame, text="Vitesse :").pack(side="left", padx=(0, 5))
        self.combo_rate = ttk.Combobox(
            settings_frame,
            values=["-10%", "+0%", "+5%", "+8%", "+12%", "+15%", "+20%"],
            width=7,
            state="readonly",
        )
        self.combo_rate.set("+8%")
        self.combo_rate.pack(side="left")

        # --- 3. Current paragraph display ---
        self.reading_frame = ttk.LabelFrame(self.root, text="Paragraphe en cours", padding=10)
        self.reading_frame.pack(fill="both", expand=True, pady=(0, 10))

        self.text_area = tk.Text(
            self.reading_frame,
            wrap="word",
            font=("Georgia", 12),
            height=12,
            state="disabled",
            bg="#fafafa",
        )
        scrollbar = ttk.Scrollbar(self.reading_frame, command=self.text_area.yview)
        self.text_area.configure(yscrollcommand=scrollbar.set)
        self.text_area.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # --- 4. Playback & navigation controls ---
        controls_frame = ttk.Frame(self.root)
        controls_frame.pack(fill="x", pady=(0, 5))

        self.btn_prev = ttk.Button(controls_frame, text="⏮ Préc.", state="disabled")
        self.btn_prev.pack(side="left", padx=(0, 5))

        self.btn_play = ttk.Button(controls_frame, text="▶ Lire", state="disabled")
        self.btn_play.pack(side="left", padx=(0, 5))

        self.btn_pause = ttk.Button(controls_frame, text="⏸ Pause", state="disabled")
        self.btn_pause.pack(side="left", padx=(0, 5))

        self.btn_stop = ttk.Button(controls_frame, text="⏹ Arrêter", state="disabled")
        self.btn_stop.pack(side="left", padx=(0, 5))

        self.btn_next = ttk.Button(controls_frame, text="⏭ Suiv.", state="disabled")
        self.btn_next.pack(side="left", padx=(0, 15))

        self.lbl_status = ttk.Label(controls_frame, text="Prêt.", foreground="#2b5b84")
        self.lbl_status.pack(side="left", fill="x", expand=True)

    # --- Event bindings ---
    def bind_commands(self, on_open, on_play, on_pause, on_stop, on_prev, on_next):
        self.btn_open.config(command=on_open)
        self.btn_play.config(command=on_play)
        self.btn_pause.config(command=on_pause)
        self.btn_stop.config(command=on_stop)
        self.btn_prev.config(command=on_prev)
        self.btn_next.config(command=on_next)

    # --- Dialogs & Getters ---
    def ask_pdf_file(self):
        return filedialog.askopenfilename(
            title="Choisir un livre PDF",
            filetypes=[("Fichiers PDF", "*.pdf")],
        )

    def ask_password(self):
        return simpledialog.askstring("PDF protégé", "Entrez le mot de passe du PDF :", show="*")

    def get_start_page(self):
        try:
            return int(self.spin_start_page.get())
        except ValueError:
            return 1

    def get_voice(self):
        return self.combo_voice.get()

    def get_rate(self):
        return self.combo_rate.get()

    # --- Visual updates (thread-safe) ---
    def show_book_info(self, filename, paragraph_count):
        self.lbl_file.config(text=f"{filename} ({paragraph_count} paragraphes)")

    def display_paragraph(self, text, page_info):
        def _update():
            self.reading_frame.config(text=page_info)
            self.text_area.config(state="normal")
            self.text_area.delete("1.0", tk.END)
            self.text_area.insert("1.0", text)
            self.text_area.config(state="disabled")

        self.root.after(0, _update)

    def show_error(self, title, message):
        messagebox.showerror(title, message)

    def update_status(self, message):
        self.root.after(0, lambda: self.lbl_status.config(text=message))

    def set_ready_state(self):
        self.root.after(0, lambda: self.btn_play.config(state="normal"))
        self.root.after(0, lambda: self.btn_prev.config(state="normal"))
        self.root.after(0, lambda: self.btn_next.config(state="normal"))
        self.root.after(0, lambda: self.btn_pause.config(state="disabled", text="⏸ Pause"))
        self.root.after(0, lambda: self.btn_stop.config(state="disabled"))

    def set_playing_state(self):
        self.root.after(0, lambda: self.btn_play.config(state="disabled"))
        self.root.after(0, lambda: self.btn_pause.config(state="normal", text="⏸ Pause"))
        self.root.after(0, lambda: self.btn_stop.config(state="normal"))

    def set_paused_state(self, is_paused):
        button_text = "▶ Reprendre" if is_paused else "⏸ Pause"
        self.root.after(0, lambda: self.btn_pause.config(text=button_text))

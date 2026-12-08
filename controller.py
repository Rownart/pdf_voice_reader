import json
import os
import tkinter as tk
from pdf_reader import extract_assembled_paragraphs
from interface import ReaderView
from audio_engine import AudioEngine


class ReaderController:
    def __init__(self, view, engine, save_file="reader_progression.json"):
        self.view = view
        self.engine = engine
        self.save_file = save_file

        self.current_pdf_path = None
        self.current_start_page = 13
        self.paragraphs = []
        self.current_index = 0

        # Connect View -> Controller
        self.view.bind_commands(
            on_open=self.open_book,
            on_play=self.start_playback,
            on_pause=self.toggle_pause,
            on_stop=self.stop_playback,
            on_prev=self.previous_paragraph,
            on_next=self.next_paragraph,
        )

        # Connect Engine -> Controller
        self.engine.on_status = self.view.update_status
        self.engine.on_progress = self.on_playback_progress
        self.engine.on_finish = self.view.set_ready_state

    # --- JSON Progress Persistence ---
    def _load_all_progress(self):
        if not os.path.exists(self.save_file):
            return {}
        try:
            with open(self.save_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    def _save_progress(self):
        if not self.current_pdf_path or not self.paragraphs:
            return

        data = self._load_all_progress()
        book_key = os.path.abspath(self.current_pdf_path)
        item = self.paragraphs[self.current_index]

        data[book_key] = {
            "start_page": self.current_start_page,
            "paragraph_index": self.current_index,
            "last_read_page": item["start_page"],
        }

        try:
            with open(self.save_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
        except Exception:
            pass

    def _get_saved_progress(self, pdf_path):
        data = self._load_all_progress()
        return data.get(os.path.abspath(pdf_path))

    # --- Main Actions ---
    def open_book(self):
        path = self.view.ask_pdf_file()
        if not path:
            return

        if self.engine.is_playing:
            self.engine.stop()

        saved_data = self._get_saved_progress(path)
        if saved_data:
            start_page = saved_data.get("start_page", self.view.get_start_page())
            self.view.spin_start_page.set(start_page)
        else:
            start_page = self.view.get_start_page()

        try:
            self.paragraphs = extract_assembled_paragraphs(
                pdf_path=path,
                start_page=start_page,
            )
        except Exception as e:
            if "encrypted" in str(e).lower() or "password" in str(e).lower():
                password = self.view.ask_password()
                if not password:
                    return
                try:
                    self.paragraphs = extract_assembled_paragraphs(
                        pdf_path=path,
                        password=password,
                        start_page=start_page,
                    )
                except ValueError as password_err:
                    self.view.show_error("Erreur", str(password_err))
                    return
            else:
                self.view.show_error("Erreur de lecture PDF", str(e))
                return

        if not self.paragraphs:
            self.view.show_error(
                "Livre vide", "Aucun texte exploitable trouvé à partir de cette page."
            )
            return

        self.current_pdf_path = path
        self.current_start_page = start_page

        if saved_data:
            saved_index = saved_data.get("paragraph_index", 0)
            self.current_index = min(saved_index, len(self.paragraphs) - 1)
            status_msg = f"Reprise à la page {saved_data.get('last_read_page')}."
        else:
            self.current_index = 0
            status_msg = "Livre prêt à la lecture."

        self.view.show_book_info(os.path.basename(path), len(self.paragraphs))
        self.display_current_index()
        self.view.set_ready_state()
        self.view.update_status(status_msg)
        self._save_progress()

    def display_current_index(self):
        if not self.paragraphs:
            return
        item = self.paragraphs[self.current_index]
        start_p, end_p = item["start_page"], item["end_page"]
        pages_info = f"Page {start_p}" if start_p == end_p else f"Pages {start_p}-{end_p}"
        title = f"Paragraphe {self.current_index + 1}/{len(self.paragraphs)} — {pages_info}"
        self.view.display_paragraph(item["text"], title)

    def on_playback_progress(self, index):
        self.current_index = index
        self.display_current_index()
        self._save_progress()
        self.view.update_status(f"Lecture : paragraphe {index + 1}/{len(self.paragraphs)}")

    def start_playback(self):
        if not self.paragraphs:
            return
        self.view.set_playing_state()
        self.engine.start_book(
            paragraphs=self.paragraphs,
            start_index=self.current_index,
            voice=self.view.get_voice(),
            rate=self.view.get_rate(),
        )

    def toggle_pause(self):
        is_paused = self.engine.toggle_pause()
        if is_paused is not None:
            self.view.set_paused_state(is_paused)

    def stop_playback(self):
        self.engine.stop()
        self._save_progress()

    def previous_paragraph(self):
        if not self.paragraphs or self.current_index <= 0:
            return
        was_playing = self.engine.is_playing
        if was_playing:
            self.engine.stop()
        self.current_index -= 1
        self.display_current_index()
        self._save_progress()
        if was_playing:
            self.start_playback()

    def next_paragraph(self):
        if not self.paragraphs or self.current_index >= len(self.paragraphs) - 1:
            return
        was_playing = self.engine.is_playing
        if was_playing:
            self.engine.stop()
        self.current_index += 1
        self.display_current_index()
        self._save_progress()
        if was_playing:
            self.start_playback()


if __name__ == "__main__":
    root = tk.Tk()
    view = ReaderView(root)
    engine = AudioEngine()
    app = ReaderController(view, engine)
    root.mainloop()

import asyncio
import os
import signal
import subprocess
import threading
import edge_tts


class AudioEngine:
    def __init__(self, on_status=None, on_progress=None, on_finish=None):
        self.is_playing = False
        self.is_paused = False
        self.stop_requested = False
        self.audio_process = None

        self.on_status = on_status
        self.on_progress = on_progress
        self.on_finish = on_finish

    def _notify_status(self, message):
        if self.on_status:
            self.on_status(message)

    def _notify_progress(self, paragraph_index):
        if self.on_progress:
            self.on_progress(paragraph_index)

    def _notify_finish(self):
        if self.on_finish:
            self.on_finish()

    def start_book(self, paragraphs, start_index, voice, rate):
        if self.is_playing:
            return
        self.is_playing = True
        self.is_paused = False
        self.stop_requested = False
        self._notify_status("Préparation de la lecture...")

        threading.Thread(
            target=self._playback_thread,
            args=(paragraphs, start_index, voice, rate),
            daemon=True,
        ).start()

    def toggle_pause(self):
        if not self.is_playing or not self.audio_process:
            return None

        if not self.is_paused:
            os.kill(self.audio_process.pid, signal.SIGSTOP)
            self.is_paused = True
            self._notify_status("En pause.")
        else:
            os.kill(self.audio_process.pid, signal.SIGCONT)
            self.is_paused = False
            self._notify_status("Lecture en cours...")

        return self.is_paused

    def stop(self):
        self.stop_requested = True
        if self.audio_process:
            try:
                if self.is_paused:
                    os.kill(self.audio_process.pid, signal.SIGCONT)
                self.audio_process.terminate()
            except Exception:
                pass
        self._reset_state()

    def _reset_state(self):
        self.is_playing = False
        self.is_paused = False
        self._notify_finish()

    def _playback_thread(self, paragraphs, start_index, voice, rate):
        asyncio.run(self._run_playback(paragraphs, start_index, voice, rate))

    async def _run_playback(self, paragraphs, start_index, voice, rate):
        if start_index < len(paragraphs):
            queue = asyncio.Queue(maxsize=3)
            producer = asyncio.create_task(
                self._download_paragraphs(paragraphs, start_index, queue, voice, rate)
            )
            consumer = asyncio.create_task(self._play_paragraphs(queue))
            await asyncio.gather(producer, consumer)

        if not self.stop_requested:
            self._notify_status("Fin du livre atteinte.")
        else:
            self._notify_status("Lecture arrêtée.")

        self._reset_state()

    async def _download_paragraphs(self, paragraphs, start_index, queue, voice, rate):
        for idx in range(start_index, len(paragraphs)):
            if self.stop_requested:
                break
            text = paragraphs[idx]["text"]
            communicate = edge_tts.Communicate(text, voice, rate=rate, pitch="-2Hz")
            audio_data = bytearray()
            async for chunk in communicate.stream():
                if self.stop_requested:
                    break
                if chunk["type"] == "audio":
                    audio_data.extend(chunk["data"])
            if not self.stop_requested:
                await queue.put((idx, bytes(audio_data)))
        await queue.put(None)

    def _play_sync(self, audio_bytes):
        if self.stop_requested:
            return
        self.audio_process = subprocess.Popen(
            ["mpg123", "-q", "-"],
            stdin=subprocess.PIPE,
        )
        self.audio_process.communicate(input=audio_bytes)
        self.audio_process = None

    async def _play_paragraphs(self, queue):
        while not self.stop_requested:
            item = await queue.get()
            if item is None:
                break
            idx, audio_bytes = item
            self._notify_progress(idx)
            await asyncio.to_thread(self._play_sync, audio_bytes)
            queue.task_done()

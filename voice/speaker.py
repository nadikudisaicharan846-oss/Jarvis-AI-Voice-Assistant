"""
voice/speaker.py — Text-to-speech using pyttsx3 (offline, no API needed)
"""
import asyncio
import edge_tts
import tempfile
import os
from pygame import mixer


class Speaker:
    def __init__(self):
        mixer.init()

    def speak(self, text):
        if not text:
            return

        try:
            asyncio.run(self._speak_async(text))
        except Exception as e:
            print("[Speaker Error]", e)

    async def _speak_async(self, text):
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
        temp_path = temp_file.name
        temp_file.close()

        communicate = edge_tts.Communicate(
            text=text,
            voice="en-US-AriaNeural"
        )

        await communicate.save(temp_path)

        mixer.music.load(temp_path)
        mixer.music.play()

        while mixer.music.get_busy():
            await asyncio.sleep(0.1)

        mixer.music.unload()
        os.remove(temp_path)

    # ── public API ────────────────────────────────────────────────────────────
    # def speak(self, text: str):
    #     if not text:
    #         return

    #     try:
    #         engine = pyttsx3.init()   # create a fresh engine each time
    #         engine.setProperty("rate", Config.VOICE_RATE)
    #         engine.setProperty("volume", Config.VOICE_VOLUME)

    #         print("INSIDE SPEAK:", text)
    #         engine.say(text)
    #         engine.runAndWait()
    #         engine.stop()

    #         print("FINISHED SPEAKING")

    #     except Exception as exc:
    #         print("[Speaker Error]", exc)
    #     try:
    #          engine = pyttsx3.init()

    #          engine.setProperty("rate", Config.VOICE_RATE)
    #          engine.setProperty("volume", Config.VOICE_VOLUME)

    #          voices = engine.getProperty("voices")
    #          if voices:
    #            idx = min(Config.VOICE_INDEX, len(voices) - 1)
    #            engine.setProperty("voice", voices[idx].id)

    #          engine.say(text)
    #          engine.runAndWait()
    #          engine.stop()

    #     except Exception as e:
    #          print(f"TTS ERROR: {e}")

    # def set_rate(self, rate: int):
    #     if self._ready:
    #         self._engine.setProperty("rate", rate)

    # def set_volume(self, vol: float):
    #     if self._ready:
    #         self._engine.setProperty("volume", max(0.0, min(1.0, vol)))

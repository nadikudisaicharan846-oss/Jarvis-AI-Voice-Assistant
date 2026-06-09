import pyttsx3

engine = pyttsx3.init("sapi5")

for voice in engine.getProperty("voices"):
    print("Voice:", voice.name)
    print("ID:", voice.id)
    print("-" * 50)
import speech_recognition as sr

r = sr.Recognizer()

with sr.Microphone() as source:
    print("Adjusting for noise...")
    r.adjust_for_ambient_noise(source, duration=2)

    print("Speak now...")
    audio = r.listen(source, timeout=10)

print("Audio captured!")

try:
    text = r.recognize_google(audio)
    print("You said:", text)

except Exception as e:
    print("ERROR TYPE:", type(e))
    print("ERROR:", repr(e))
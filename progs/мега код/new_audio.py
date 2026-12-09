from faster_whisper import WhisperModel

# Использование large-v3, работа на GPU (если только CPU, укажите device="cpu", compute_type="int8")
model = WhisperModel("large-v3", device="cuda", compute_type="float16")

segments, info = model.transcribe("your_audio.wav", language="ru", beam_size=5)

text = "".join([seg.text for seg in segments])
print(text)
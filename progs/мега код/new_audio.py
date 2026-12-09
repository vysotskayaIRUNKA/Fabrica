from transformers import pipeline
from transformers.pipelines.audio_utils import ffmpeg_microphone_live
import sys

# 1. Загружаем ту же специализированную модель
asr = pipeline("automatic-speech-recognition", model="AudiJRahardja/voice-chess-whisper-base")

# 2. Настраиваем параметры потока
sampling_rate = asr.feature_extractor.sampling_rate
# Длина куска аудио для обработки (5 секунд — оптимально для Whisper)
chunk_length_s = 5
# Как часто проверять новый звук (0.1 сек = 100 мс)
stream_chunk_s = 0.1

# 3. Создаем "живой" поток с микрофона
mic = ffmpeg_microphone_live(
    sampling_rate=sampling_rate,
    chunk_length_s=chunk_length_s,
    stream_chunk_s=stream_chunk_s,
)

print("Говорите... (нажмите Ctrl+C для выхода)")

# 4. Читаем поток и выводим результат
try:
    for item in asr(mic):
        # item["text"] содержит распознанный текст
        # item["partial"] показывает, является ли текст промежуточным (еще не финальным)
        
        # Очищаем строку в консоли и выводим обновленный текст
        sys.stdout.write("\033[K") 
        print(item["text"], end="\r")
        
        # Если текст финальный (пауза в речи), выводим его с новой строки
        if not item["partial"][0]:
            print() 
except KeyboardInterrupt:
    print("\nОстановлено пользователем.")
#!/usr/bin/env python3
"""
Голосовой ввод шахматных ходов: только распознавание и нормализация.
Возвращает строку UCI (e2e4, e7e8q) или O-O/O-O-O.
"""

import json
import re

import numpy as np
import pyaudio
import librosa
import vosk

# ========== Конфигурация ==========
MODEL_PATH = "/home/irunka/mipt/Fabrica/progs/мега код/vosk-model-small-ru-0.22"
VOSK_RATE = 16000

LETTERS = {
    "а": "a", "эй": "a", "би": "b", "б": "b", "бэ": "b",
    "си": "c", "ц": "c", "цэ": "c",
    "ди": "d", "д": "d", "дэ": "d",
    "е": "e", "и": "e",
    "эф": "f", "ф": "f",
    "джи": "g", "г": "g", "ж": "g",
    "эйч": "h", "аш": "h", "х": "h",
}
DIGITS = {
    "один": "1", "два": "2", "три": "3", "четыре": "4",
    "пять": "5", "шесть": "6", "семь": "7", "восемь": "8",
}
PROMO_MAP = {"ферзь": "q", "королева": "q", "ладья": "r", "слон": "b", "конь": "n"}

GRAMMAR_WORDS = [
    "а", "бэ", "цэ", "дэ", "е", "эф", "джи", "аш",
    "эй", "би", "си", "ди", "и", "эйч", "ф",
    "один", "два", "три", "четыре", "пять", "шесть", "семь", "восемь",
    "конь", "слон", "ладья", "ферзь", "король",
    "короткая", "длинная", "рокировка",
    "откуда", "куда",
    "стоп", "выход", "отмена", "повтори",
]


def _extract_squares(text: str) -> list[str]:
    """Достаёт из текста все клетки вида e2."""
    tokens = re.findall(r"[а-яёa-z]+|\d+", text.lower())
    squares = []
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if re.fullmatch(r"[a-h][1-8]", tok):
            squares.append(tok); i += 1; continue
        if tok in LETTERS:
            letter = LETTERS[tok]
            if i + 1 < len(tokens) and tokens[i + 1] in DIGITS:
                squares.append(letter + DIGITS[tokens[i + 1]]); i += 2; continue
            m = re.fullmatch(r"([а-яё]+)(\d)", tok)
            if m and m.group(1) in LETTERS:
                squares.append(LETTERS[m.group(1)] + m.group(2)); i += 1; continue
        m = re.fullmatch(r"([a-h])([1-8])", tok)
        if m:
            squares.append(tok); i += 1; continue
        i += 1
    return squares


def text_to_move(text: str) -> str | None:
    """Возвращает ход UCI / O-O / O-O-O, либо спец-слово, либо None."""
    low = text.lower().strip()
    if "стоп" in low or "выход" in low:
        return "stop"
    if "отмена" in low or "повтори" in low:
        return "cancel"

    flat = low.replace(" ", "")
    if "короткая" in low or "о-о" in flat or "oo" in flat:
        return "O-O"
    if "длинная" in low or "о-о-о" in flat or "ooo" in flat:
        return "O-O-O"

    promo = None
    for word, code in PROMO_MAP.items():
        if word in low:
            promo = code
            break

    squares = _extract_squares(low)
    if len(squares) >= 2:
        move = squares[0] + squares[1]
        if promo:
            move += promo
        return move
    return None


# ========== Аудио ==========

def listen_once(rec, stream, native_rate) -> str | None:
    """Слушает один фрагмент и возвращает нормализованный ход (или спец-слово)."""
    rec.Reset()
    while True:
        data = stream.read(4000, exception_on_overflow=False)
        if native_rate != VOSK_RATE:
            audio_np = np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0
            resampled = librosa.resample(audio_np, orig_sr=native_rate, target_sr=VOSK_RATE)
            data = np.clip(resampled * 32768, -32768, 32767).astype(np.int16).tobytes()
        if not rec.AcceptWaveform(data):
            continue
        result = json.loads(rec.Result())
        text = result.get("text", "").strip()
        if not text:
            continue
        print(f"  Распознано: {text!r}")
        move = text_to_move(text)
        if move:
            return move
        print("  → Не удалось распознать ход, повторите.")


def main():
    model = vosk.Model(MODEL_PATH)
    grammar_json = json.dumps(GRAMMAR_WORDS, ensure_ascii=False)
    rec = vosk.KaldiRecognizer(model, VOSK_RATE, grammar_json)

    p = pyaudio.PyAudio()
    native_rate = int(p.get_default_input_device_info()["defaultSampleRate"])
    print(f"Микрофон: {native_rate} Hz → ресемплинг до {VOSK_RATE} Hz")

    stream = p.open(format=pyaudio.paInt16, channels=1, rate=native_rate,
                    input=True, frames_per_buffer=8000)
    stream.start_stream()

    print("\nГоворите ход. Пример: 'е два е четыре'. Рокировка: 'короткая'/'длинная'.")
    print("Выход: 'стоп'. Отмена: 'отмена'.\n")

    try:
        while True:
            move = listen_once(rec, stream, native_rate)
            if move == "stop":
                print("Выход.")
                break
            if move == "cancel":
                print("  → Отмена.")
                continue
            print(f"  → ХОД: {move}")
            # Здесь ваша логика: передать move в свои скрипты
    except KeyboardInterrupt:
        print("\nПрервано.")
    finally:
        stream.stop_stream(); stream.close(); p.terminate()


# ========== Публичный API для main.py ==========

_listen = None
_close = None

def _init_listen():
    global _listen, _close
    if _listen is not None:
        return
    model = vosk.Model(MODEL_PATH)
    grammar_json = json.dumps(GRAMMAR_WORDS, ensure_ascii=False)
    rec = vosk.KaldiRecognizer(model, VOSK_RATE, grammar_json)

    p = pyaudio.PyAudio()
    native_rate = int(p.get_default_input_device_info()["defaultSampleRate"])
    print(f"Микрофон: {native_rate} Hz → ресемплинг до {VOSK_RATE} Hz")
    stream = p.open(format=pyaudio.paInt16, channels=1, rate=native_rate,
                    input=True, frames_per_buffer=8000)
    stream.start_stream()

    def _listen_impl():
        while True:
            move = listen_once(rec, stream, native_rate)
            if move is not None:
                return move

    def _close_impl():
        stream.stop_stream(); stream.close(); p.terminate()

    _listen = _listen_impl
    _close = _close_impl


def listen() -> str:
    """Блокирующе слушает микрофон и возвращает ход / 'stop' / 'cancel'."""
    _init_listen()
    return _listen()


def close() -> None:
    """Освобождает микрофон. Можно не вызывать — процесс всё равно завершится."""
    if _close is not None:
        _close()

if __name__ == "__main__":
    main()
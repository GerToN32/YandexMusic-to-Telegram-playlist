import os
import re
import shutil
import time
import requests
from yt_dlp import YoutubeDL
#Бота можно сделать через @BotFather
BOT_TOKEN = "Ваш Токен бота/Your bot token"
#Узнать свой ID @userinfobot
USER_ID = "Ваш ID Telegram"
TEMP_DIR = "temp_music"


def download_audio(query):
    if not os.path.exists(TEMP_DIR):
        os.makedirs(TEMP_DIR)

    target_file = os.path.join(TEMP_DIR, "track.mp3")
    if os.path.exists(target_file):
        os.remove(target_file)

    output_template = os.path.join(TEMP_DIR, "track.%(ext)s")

    # Используем стандартный надежный поиск по YouTube
    search_query = f"ytsearch1:{query}"

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "320",
            }
        ],
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
    }

    with YoutubeDL(ydl_opts) as ydl:
        try:
            ydl.download([search_query])
            if os.path.exists(target_file):
                return target_file
            return None
        except Exception as e:
            print(f"   ❌ Ошибка скачивания с YouTube: {e}")
            return None


def send_to_telegram(filepath, track_name):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendAudio"

    # Разделяем "Исполнитель - Название" для красивого отображения в плеере
    if " - " in track_name:
        performer, title = track_name.split(" - ", 1)
    else:
        performer, title = "", track_name

    payload = {
        "chat_id": USER_ID,
        "caption": track_name,
        "performer": performer,
        "title": title,
    }

    try:
        with open(filepath, "rb") as audio:
            files = {"audio": audio}
            response = requests.post(url, data=payload, files=files, timeout=60)
            result = response.json()

            if result.get("ok"):
                return True
            else:
                print(f"   ❌ Ошибка Telegram: {result.get('description')}")
                return False
    except Exception as e:
        print(f"   ❌ Ошибка сети при отправке: {e}")
        return False


def main():
    print("=== ЗАПУСК СКРИПТА ===")

    if not os.path.exists("tracks.txt"):
        print("❌ ОШИБКА: Файл tracks.txt не найден на Рабочем столе!")
        return

    with open("tracks.txt", "r", encoding="utf-8") as f:
        tracks = []
        for line in f:
            cleaned_line = line.strip()
            if cleaned_line:
                # Автоматически убираем нумерацию вида "12. " или "01) "
                cleaned_line = re.sub(r"^[\d\.\)\-\s]+", "", cleaned_line)
                tracks.append(cleaned_line)

    print(f"Прочитано треков из файла: {len(tracks)}")

    if len(tracks) == 0:
        print("❌ ОШИБКА: Файл tracks.txt пустой!")
        return

    for idx, track in enumerate(tracks, 1):
        print(f"\n[{idx}/{len(tracks)}] Скачиваем: {track}...")
        filepath = download_audio(track)

        if filepath and os.path.exists(filepath):
            print("   Отправляем в Telegram...")
            success = send_to_telegram(filepath, track)

            if success:
                print("   Успешно отправлено!")

            if os.path.exists(filepath):
                os.remove(filepath)

            # Небольшая пауза между отправками
            time.sleep(2)
        else:
            print("   ❌ Не удалось скачать файл")

    if os.path.exists(TEMP_DIR):
        shutil.rmtree(TEMP_DIR)

    print("\n🎉 Перенос полностью завершен!")


if __name__ == "__main__":
    main()

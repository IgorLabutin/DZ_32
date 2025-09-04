# Задание 1
# Создайте телеграм-бот, который позволяет переводить
# сообщения пользователя на выбранный язык, используя
# YandexGPT. Выбор языка должен осуществляться при клике на
# кнопку с названиям языка.
# Примерный сценарий
# - (пользователь отправляет /start)
# Привет, кликай по кнопке с названием языка, на которых
# хочешь переводить сообщения
# - (пользователь кликает по кнопке “en”)
# - Понял! Твой язык: en. Пиши сообщение.
# - (пользователь пишет “как дела”)
# - Перевод: “how are you”
# - (пользователь пишет “привет”)
# - Перевод: “hello”
# - …
# Можете реализовать другой сценарий, с использованием инлайн
# кнопок

import telebot
import requests

API_TOKEN = '7665114430:AAEex8ZbaYp64Styt043VQCKiwm52lpVwJQ'
YANDEX_API_KEY = '7665114430:AAEex8ZbaYp64Styt043VQCKiwm52lpVwJQ'
# ENDPOINT = 'https://api.yandex.com/gpt-3.5-turbo/chat/completions'
bot = telebot.TeleBot(API_TOKEN)

# Словарь с поддерживаемыми языками
languages = {
    'en': 'Английский',
    'es': 'Испанский',
    'fr': 'Французский',
    'de': 'Немецкий'
}

# Хранение языка для каждого пользователя
user_languages = {}

def get_gpt_translation(text, target_lang):
    prompt = f"Переведи это на {target_lang}: {text}"
    headers = {
        'Authorization': f'Bearer {YANDEX_API_KEY}',
        'Content-Type': 'application/json',
    }

    data = {
        "model": "gpt-3.5-turbo",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 100
    }

    response = requests.post(headers=headers, json=data)
    if response.status_code == 200:
        return response.json()["choices"][0]["message"]["content"]
    else:
        return "Ошибка при получении перевода."

@bot.message_handler(commands=['start'])
def start(message):
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    buttons = [telebot.types.KeyboardButton(lang) for lang in languages.keys()]
    markup.add(*buttons)
    bot.send_message(message.chat.id, "Привет! Кликайте по кнопке с названием языка, на который хотите переводить сообщения.", reply_markup=markup)

@bot.message_handler(func=lambda message: message.text in languages.keys())
def set_language(message):
    user_languages[message.chat.id] = message.text
    bot.send_message(message.chat.id, f"Понял! Твой язык: {languages[message.text]}. Пиши сообщение.")

@bot.message_handler(func=lambda message: message.chat.id in user_languages)
def translate_message(message):
    target_lang = user_languages[message.chat.id]
    translation = get_gpt_translation(message.text, target_lang)
    bot.send_message(message.chat.id, f"Перевод: \"{translation}\"")

bot.polling()
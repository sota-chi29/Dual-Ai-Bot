import telebot
import requests
from telebot import types
import json
import qrcode
from gtts import gTTS
import os
import random
import string
import wikipedia

TELEGRAM_TOKEN = "your_telegram_token"
bot = telebot.TeleBot(TELEGRAM_TOKEN)
chat_history = []

def ask_ai(prompt):
    MY_GOOGLE_KEY = "your_google_API_key"
    MY_GROQ_KEY = "your_groq_API_key" 

    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={MY_GOOGLE_KEY}"
        
        headers = {'Content-Type': 'application/json'}
        payload = {"contents": [{"parts": [{"text": prompt}]}]}
        
        response = requests.post(url, headers=headers, json=payload)
        
        if response.status_code == 200:
            return response.json()['candidates'][0]['content']['parts'][0]['text']
        else:
            print(f"Google Error: {response.status_code}")
            raise Exception("Google Down")

    except Exception as e:
        print(f" Google Failed ({e}), Switching to Groq...")
        
        try:
            url = "https://api.groq.com/openai/v1/chat/completions"
            
            headers = {
                "Authorization": f"Bearer {MY_GROQ_KEY}", 
                "Content-Type": "application/json"
            }
            
            payload = {
                "messages": [{"role": "user", "content": prompt}],
                "model": "llama-3.3-70b-versatile", 
                "temperature": 0.7
            }
            
            response = requests.post(url, headers=headers, json=payload)
            
            if response.status_code == 200:
                ans = response.json()['choices'][0]['message']['content']
                return ans + "\n\n *(Backup AI)*"
            else:
                return f" Groq Error {response.status_code}: {response.text}"
        except Exception as e2:
            return f" System Failure: {e2}"
        Failure: {e2}
@bot.message_handler(commands=['start'])
def send_welcome(message):
    markup = types.InlineKeyboardMarkup(row_width=2)
    
    btn_chat = types.InlineKeyboardButton("Chat AI ", callback_data='chat_mode')
    btn_qr = types.InlineKeyboardButton("QR Generator ", callback_data='gen_qr')
    btn_voice = types.InlineKeyboardButton("Text to Voice ", callback_data='gen_voice')
    btn_pass = types.InlineKeyboardButton(" Pass Gen", callback_data='gen_pass')
    btn_wiki = types.InlineKeyboardButton(" Wiki Search", callback_data='search_wiki')
    
    markup.add(btn_chat, btn_qr)
    markup.add(btn_voice, btn_pass) 
    markup.add(btn_wiki)

    markup.add(btn_chat, btn_qr, btn_voice)
    
    bot.reply_to(message, "Yo i'm chuchu! Ask whatever you want. (I'll answer shortly) ", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: True)
def handle_query(call):
    if call.data == 'chat_mode':
        bot.send_message(call.message.chat.id, "Mode: AI Chat \n ask anything!")
        
    elif call.data == 'gen_qr':
        msg = bot.send_message(call.message.chat.id, "Send text or link for QR code: ")
        bot.register_next_step_handler(msg, make_qr)

    elif call.data == 'gen_voice':
        msg = bot.send_message(call.message.chat.id, "Write down what you want to say and send it (English): 👇")
        bot.register_next_step_handler(msg, make_voice)
    elif call.data == 'gen_pass':
        password = generate_strong_password()
        bot.send_message(call.message.chat.id, f"this is your password:\n\n`{password}`", parse_mode="Markdown")

    elif call.data == 'search_wiki':
        msg = bot.send_message(call.message.chat.id, "🔍 What topic would you like to search for? Write and send::")
        bot.register_next_step_handler(msg, wiki_searcher)


def make_qr(message):
    try:
        user_text = message.text

        img = qrcode.make(user_text)
        img.save("myqr.png")
        
        with open("myqr.png", "rb") as photo:
            bot.send_photo(message.chat.id, photo, caption="this is your QR! ")
    except Exception as e:
        bot.reply_to(message, "Something went wrong! try again.")

def make_voice(message):
    try:
        user_text = message.text
        tts = gTTS(text=user_text, lang='en') 
        tts.save("voice.mp3")
        
        with open("voice.mp3", "rb") as audio:
            bot.send_audio(message.chat.id, audio, caption=" audio file.")
    except Exception as e:
        bot.reply_to(message, "An error occurred while creating the audio!")

print("Bot is Running... ")

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    bot.send_chat_action(message.chat.id, 'typing')
    
    reply = ask_ai(message.text)
    
    bot.reply_to(message, reply)

def generate_strong_password():
    chars = string.ascii_letters + string.digits + "!@#$%^&*"
    return "".join(random.choice(chars) for _ in range(12))

def wiki_searcher(message):
    try:
        bot.send_chat_action(message.chat.id, 'typing')
        result = wikipedia.summary(message.text, sentences=4)
        bot.reply_to(message, f" **Wikipedia says:**\n\n{result}", parse_mode="Markdown")
    except:
        bot.reply_to(message, "Nothing was found That's the wrong spelling!")

bot.polling()


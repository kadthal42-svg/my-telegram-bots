import os, random, string, asyncio
from flask import Flask, request
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from pymongo import MongoClient

TOKEN = os.getenv("TOKEN")
MONGO_URL = os.getenv("MONGO_URL")
BOT_USERNAME = "Mickyram_bot"

client = MongoClient(MONGO_URL)
db = client["mickyram_db"]
batches_collection = db["batches"]
state_collection = db["batch_state"]

app_flask = Flask(__name__)

def make_id():
    return ''.join(random.choices(string.ascii_letters + string.digits, k=8))

def save_batch(sid, files_list):
    batches_collection.update_one({"_id": sid}, {"$set": {"files": files_list}}, upsert=True)

def get_batch(sid):
    doc = batches_collection.find_one({"_id": sid})
    if doc:
        return doc["files"]
    return None

async def delete_after_5min(context, chat_id, msg_ids):
    await asyncio.sleep(300)
    for mid in msg_ids:
        try:
            await context.bot.delete_message(chat_id=chat_id, message_id=mid)
        except:
            pass
    try:
        await context.bot.send_message(chat_id=chat_id, text="⏰ 5 Mins ayipoyayi! Ee Files Auto Delete ayyayi!")
    except:
        pass

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Hi! Pic / Video pettu!")
        return
    code = context.args[0]
    files = get_batch(code)
    if files:
        await update.message.reply_text("⚠️ Ee Files 5 Min lo Auto Delete avthayi! Ventane Save chesukondi!")
        sent_ids = []
        for f_type, file_id in files:
            if f_type == "photo":
                m = await update.message.reply_photo(photo=file_id)
            else:
                m = await update.message.reply_video(video=file_id)
            sent_ids.append(m.message_id)

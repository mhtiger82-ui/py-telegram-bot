import telebot
import os
import logging
from telebot.types import InlineKeyboardMarkup,InlineKeyboardButton,InputTextMessageContent,InlineQueryResultArticle
from telebot.types import ChatPermissions
from dotenv import load_dotenv

load_dotenv()
API_TOKEN = os.getenv("API_TOKEN")



logger = telebot.logger
telebot.logger.setLevel(logging.INFO)

API_TOKEN = os.environ.get("API_TOKEN")
bot = telebot.TeleBot(API_TOKEN)

#join approve chat
@bot.chat_join_request_handler()
def chat_join_request_handler(request):
    logger.info(request)
    bot.approve_chat_join_request(request.chat.id,request.from_user.id)

@bot.message_handler(content_types=["new_chat_members"])
def handle_new_join(message):
    for m in message.new_chat_members:
        username = m.username or m.first_name
        bot.send_message(message.chat.id, f"welcome to group @{username}")

#pin message
pin_waiting_users = set()
@bot.message_handler(commands=["pin"])
def pin_message_handler(message):
    pin_waiting_users.add(message.from_user.id)
    bot.send_message(message.chat.id, "send me the message for pin")

@bot.message_handler(func=lambda m: m.from_user.id in pin_waiting_users)
def message_pinner(message):
    bot.pin_chat_message(message.chat.id, message.message_id)
    pin_waiting_users.remove(message.from_user.id)

#Silent mode (restrict)
def whois_admin(message):
    chat_id = message.chat.id
    user_id = message.from_user.id

    user_info = bot.get_chat_member(chat_id,user_id)
    logger.info(user_info)
    return user_info.status in ["creator","administrator"]

@bot.message_handler(func=whois_admin,commands=["restrict"])
def handle_restriction(message):
    permissions = ChatPermissions(
        can_send_messages=False,
    )
    bot.set_chat_permissions(message.chat.id, permissions=permissions)
    bot.delete_message(message.chat.id,message.message_id)
    bot.send_message(message.chat.id,"night mode Activated")
    logger.info("apply restriction")


@bot.message_handler(func=whois_admin,commands=["unrestrict"])
def handle_restriction(message):
    permissions = ChatPermissions(
        can_send_messages=True,
    )
    bot.set_chat_permissions(message.chat.id, permissions=permissions)
    bot.delete_message(message.chat.id,message.message_id)
    bot.send_message(message.chat.id,"night mode Deactivated")
    logger.info("applying unrestriction")


#inline
@bot.message_handler(commands=['start'])
def send_welcome(message):
    logger.info("triggered welcome")
    markup = InlineKeyboardMarkup()
    button_mysite = InlineKeyboardButton("google.com", url="https://google.com")
    button_test = InlineKeyboardButton("test", callback_data="test")
    markup.add(button_mysite)
    markup.add(button_test)
    bot.send_message(message.chat.id, """Hi this is a sample for learning telegram bot in python""",reply_markup=markup)

@bot.callback_query_handler(func= lambda call:True)
def reply_call(call):
    # logger.info(call._dict)
    if call.data == "test":
     bot.answer_callback_query(call.id,"clicked on test",show_alert=True)
#/author
@bot.message_handler(commands=['author'])
def send_welcome(message):
    bot.send_message(message.chat.id, """created by m.hemmati""")

    #badwords
bad_word_list = ["bad1","bad2","bad3","bad4"]
warning = {}

def has_bad_word(text):
    if not text: return False
    text = text.lower()
    for bad_word in bad_word_list:
        if bad_word.lower() in text:
            return True
    return False

@bot.message_handler(func=lambda message: message.text and has_bad_word(message.text))
def bad_word_handler(message):
    user_id = str(message.from_user.id)
    if user_id in warning:
        warning[user_id] += 1
    else:
        warning[user_id] = 1

    if warning[user_id] > 4:
        bot.ban_chat_member(message.chat.id, message.from_user.id)
        bot.send_message(message.chat.id, f"🚫 {message.from_user.first_name} banned!")
        del warning[user_id]
    else:
        bot.reply_to(message, f"⚠️ Warning {warning[user_id]}/3 - Don't use bad words!")

#inline
@bot.inline_handler(func=lambda query:True)
def query_handler(query):
    logger.info(query)
    results=[]

    results.append(
        InlineQueryResultArticle(
            id='1',
            title="test website",
            input_message_content=InputTextMessageContent(message_text="https://google.com"),
            url="https://google.com"
        )

    )

    bot.answer_inline_query(query.id,results,cache_time=0)

bot.infinity_polling()





import telebot
from telebot import types
import os

BOT_API_TOKEN = os.getenv("BOT_API_TOKEN")
bot = telebot.TeleBot(BOT_API_TOKEN)

user_states = {}
message_mapping = {}
admins = [1409037612, 6034108708, 5565994167]

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    button1 = types.KeyboardButton("💙 Кто мы?")
    button2 = types.KeyboardButton("❇️ Связаться с администрацией")
    button3 = types.KeyboardButton("✨ Отправить сообщение")
    markup.add(button1, button3)
    markup.add(button2)
    bot.send_message(message.chat.id, "<b><i>💙 Добро пожаловать в бота команды GlowGang</i></b>", reply_markup=markup, parse_mode="HTML")

@bot.message_handler(func=lambda m: m.text == "💙 Кто мы?")
def whoweare(message):
    text = f"<b>✨ Мы — команда инициативных учащихся школы 104</b>\n\n" \
    "🔷 Мы объединяемся для того, чтобы создавать уникальные мероприятия, вдохновлять других учеников на участие и развивать активную школьную жизнь. Наши проекты охватывают как образовательные, так и творческие направления, включая мастер-классы, конкурсы, спортивные события и волонтерские инициативы.\n\n" \
    "🔷 Каждое мероприятие мы планируем с максимальной тщательностью, уделяя внимание деталям, атмосфере и вовлечению всех участников. Мы стремимся создавать события, которые не только развлекают, но и обучают, формируют командный дух и укрепляют связи между учениками разных классов.\n\n" \
    "🔷 Наша команда активно сотрудничает с педагогами, родителями и другими школьными организациями, чтобы каждая инициатива была интересной, безопасной и полезной. Мы верим, что именно через совместную работу и инициативу можно сделать школьную жизнь яркой, насыщенной и вдохновляющей для всех учеников. <i>Присоединяйтесь к нам, чтобы вместе воплощать самые смелые идеи!</i>"
    bot.send_message(message.chat.id, text, parse_mode="HTML")

@bot.message_handler(func=lambda m: m.text == "✨ Отправить сообщение")
def sendmessage(message):
    user_states[message.chat.id] = "writing_message"
    bot.send_message(message.chat.id, "<b><i>❇️ Введите ваше сообщение: </i></b>", parse_mode="HTML")

@bot.message_handler(func=lambda m: m.text == "❇️ Связаться с администрацией")
def calladmin(message):
    user_states[message.chat.id] = "writing_to_admin"
    bot.send_message(message.chat.id, "<b>❗ Напишите сообщение для администрации: </b>", parse_mode="HTML")

@bot.message_handler(func=lambda m: m.chat.id not in admins and user_states.get(m.chat.id) in ["writing_message", "writing_to_admin"])
def handle_user_message(message):
    state = user_states.pop(message.chat.id)
    title = "💬 Новое сообщение" if state == "writing_message" else "⚠️ Обращение для администрации"

    text = f"<b>{title}</b>\n\n<b>от:</b> @{message.from_user.username or message.from_user.first_name}\n\n<b>сообщение:</b> {message.text}"
    bot.send_message(message.chat.id, "<b>✅ Ваше сообщение успешно отправлено!</b>", parse_mode="HTML")

    for admin_id in admins:
        sent_msg = bot.send_message(admin_id, text, parse_mode="HTML")
        message_mapping[sent_msg.message_id] = {
            "user_chat_id": message.chat.id,
            "admin_id": admin_id,
            "text": text
        }


@bot.message_handler(func=lambda m: m.chat.id in admins and m.reply_to_message)
def admin_reply(message):
    original_msg_id = message.reply_to_message.message_id
    mapping = message_mapping.get(original_msg_id)

    if mapping:
        user_chat_id = mapping["user_chat_id"]
        admin_id = mapping["admin_id"]
        original_text = mapping["text"]

        try:
            bot.send_message(user_chat_id, f"💬 <b><i>Ответ от администрации:</i></b>\n\n{message.text}", parse_mode="HTML")
        except Exception as e:
            bot.send_message(message.chat.id, f"❌ Не удалось отправить сообщение пользователю: {e}")

        bot.send_message(message.chat.id, "<b><i>✅ Ответ успешно отправлен!</i></b>", parse_mode="HTML")

        try:
            bot.edit_message_text(
                chat_id=admin_id,
                message_id=original_msg_id,
                text=f"✅ <b><i>На это сообщение уже ответили ✅</i></b>\n\n{original_text}",
                parse_mode="HTML"
            )
        except Exception:
            pass

@bot.message_handler(func=lambda m: True)
def handle_all_messages(message):
    if user_states.get(message.chat.id) in ["writing_message", "writing_to_admin"]:
        return
    bot.send_message(
        message.chat.id,
        "<b><i>⁉️ Я вас не понял.\nДавайте начнём сначала -> /start</i></b>",
        parse_mode="HTML"
    )


if __name__ == "__main__":
    print("Бот запущен...")
    bot.infinity_polling()

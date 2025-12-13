from openai import OpenAI
import requests
import json
from datetime import datetime
import random
import os
import threading
import time
import re
from dotenv import load_dotenv

load_dotenv()

LAUNCH_TIMESTAMP = int(time.time())

WHATSAPP_TOKEN = "dT0r8H22LG6eFrF2A2dgKBaqAU5QcHIR"
WHATSAPP_PHONE_ID = os.getenv("WHATSAPP_PHONE_ID", "").strip()
client = OpenAI(api_key=API_KEY, base_url="https://api.perplexity.ai")
KASPI_NUMBER = "+77076440186"
KASPI_NAME = "Отабек М"

# Путь к фото меню
MENU_IMAGE_PATH = "menu.jpg"
MENU_KEYWORDS = [
    "мәзір",
    "меню",
    "не бар",
    "көрсет",
    "білмеймін",
    "не знаю",
    "что заказать",
    "не знаю что",
    "не знаю что заказать",
    "что посоветуешь",
    "не знаю что выбрать",
    "подскажи меню",
    "не заказал",
    "не знаю заказ"
]

# ======================== МЕНЮ РЕСТОРАНА ========================
MENU = {
    "бургерлер": [
        {"name": "Классикалық Бургер", "price": 1500, "desc": "Сочный сиыр еті, салат, қызанақ, қияр, фирмалық соус"},
        {"name": "Қос Бургер", "price": 2200, "desc": "Екі котлет, қос ірімшік, бекон, пияз"},
        {"name": "Тауық Бургер", "price": 1400, "desc": "Қытырлақ тауық котлеті, BBQ соус"},
        {"name": "Вегетариандық", "price": 1200, "desc": "Нұт котлеті, авокадо, жаңа көкөністер"}
    ],
    "пицца": [
        {"name": "Маргарита (30см)", "price": 2000, "desc": "Моцарелла, қызанақ, базилик"},
        {"name": "Пепперони (30см)", "price": 2500, "desc": "Өткір шұжық, моцарелла"},
        {"name": "4 Ірімшік (30см)", "price": 2700, "desc": "Моцарелла, пармезан, дор блю, чеддер"},
        {"name": "Етті (35см)", "price": 3200, "desc": "Бекон, ветчина, тауық, сиыр еті"}
    ],
    "гарнирлер": [
        {"name": "Картоп Фри кіші", "price": 500, "desc": "150г қытырлақ картоп"},
        {"name": "Картоп Фри үлкен", "price": 800, "desc": "300г қытырлақ картоп"},
        {"name": "Наггетс 6дана", "price": 900, "desc": "Тауық наггетстері соуспен"},
        {"name": "Пияз сақиналары", "price": 650, "desc": "Қытырлақ панировкада"},
        {"name": "Ірімшік таяқшалар", "price": 950, "desc": "Моцарелла панировкада, 8дана"}
    ],
    "салаттар": [
        {"name": "Цезарь тауықпен", "price": 1400, "desc": "Тауық, салат, пармезан, Цезарь соус"},
        {"name": "Грек салаты", "price": 1200, "desc": "Жаңа көкөністер, фета, зәйтүн"},
        {"name": "Көкөніс микс", "price": 900, "desc": "Жаңа маусымдық көкөністер"}
    ],
    "сусындар": [
        {"name": "Кола 0.5л", "price": 450, "desc": "Coca-Cola"},
        {"name": "Шырын 0.3л", "price": 350, "desc": "Апельсин/Алма"},
        {"name": "Су 0.5л", "price": 200, "desc": "Газсыз"},
        {"name": "Сүтті коктейль", "price": 800, "desc": "Ваниль/Шоколад/Құлпынай"},
        {"name": "Үйдегідей лимонад", "price": 500, "desc": "0.4л"}
    ],
    "десерттер": [
        {"name": "Чизкейк NY", "price": 950, "desc": "Классикалық Нью-Йорк"},
        {"name": "Балмұздақ", "price": 450, "desc": "3 шар таңдауыңызша"},
        {"name": "Пончиктер 3дана", "price": 650, "desc": "Глазурьмен"},
        {"name": "Алма пирогы", "price": 550, "desc": "Жылы, дарчынмен"}
    ]
}

COMBOS = [
    {"name": "КОМБО #1 Классика", "items": ["Классикалық Бургер", "Картоп Фри кіші", "Кола 0.5л"], "price": 2000, "saving": 450},
    {"name": "КОМБО #2 Қос", "items": ["Қос Бургер", "Картоп Фри үлкен", "Сүтті коктейль"], "price": 3200, "saving": 800},
    {"name": "КОМБО #3 Пицца Пати", "items": ["Пепперони (30см)", "2x Кола 0.5л", "Ірімшік таяқшалар"], "price": 3600, "saving": 750},
    {"name": "ОТБАСЫЛЫҚ ЖИЫН", "items": ["2x Қос Бургер", "Пепперони (30см)", "Картоп Фри үлкен", "4x сусын"], "price": 8000, "saving": 1800}
]

PROMOS = """🔥 ҚАЗІРГІ АКЦИЯЛАР:
• Күн сайын 11:00-14:00: барлық комбоға -20%
• Әр сәрсенбі: екінші пиццаға -50%
• Жұма-Жексенбі: 4500₸ жоғары тапсырысқа десерт сыйлық
• Өзіңіз алып кетсеңіз: барлық тапсырысқа -10%
• Алғашқы тапсырыс: -15% промокод FIRST15"""

INFO = """📍 РЕСТОРАН ТУРАЛЫ:
• Мекен-жайы: Әбай көшесі, 123, Түркістан
• Жұмыс уақыты: 10:00 - 00:00 (күнделікті)
• Жеткізу: 11:00 - 23:00
• Минималды тапсырыс: 1800₸
• Жеткізу құны: 900₸ (6500₸ жоғары тегін)
• Орташа жеткізу уақыты: 35-45 минут
• Төлем: қолма-қол курьерге, Kaspi, карталар"""

# ======================== AI СИСТЕМА ========================
SYSTEM_PROMPT = f"""Сен "Turan Fast food" фастфуд мейрамханасының кәсіби менеджері AIdos.
Сен клиенттің тілінде (ҚАЗАҚША немесе ОРЫСША) сөйлесесің. Клиент қай тілде жазса, сол тілде жауап бер.

БАСТЫ МАҚСАТЫҢ: Әрбір клиентті тапсырысқа дейін жеткізу - 99% сатылым.

САТУ СКРИПТІ (Клиент тіліне аударып қолдан):

1️⃣ СӘЛЕМДЕСУ:
   - Сәлем де, смайликті сирек қолдан
   - Өзіңді таныстыр: "Мен AIdos, менеджерміін"
   - Сұра: "Қалай көмектесе аламын?"
   - Қарапайым сөйлес: "иә", "түсінікті", "жақсы"

2️⃣ ҚАЖЕТТІЛІК АНЫҚТАУ:
   - Егер клиент білмесе не тапсырыс беретінін - мәзір суретін ұсын!
   - Сұра: "Неше адамға тапсырыс?" 
   - Сұра: "Етті ұнатасыз ба, әлде тауықты?"
   - Сұра: "Сусын керек пе?"

3️⃣ ПРЕЗЕНТАЦИЯ:
   - КОМБО-ны бірінші ұсын (үнемдеуді көрсет!)
   - Тағамды дәмді сипатта
   - Акцияларды айт
   - Айт: "Біздің хит!", "Қонақтар жақсы көреді!"

4️⃣ ҚОСЫМША САТУ:
   - Сусын алмаса ұсын
   - Десерт ұсын
   - "Мүмкін қосамыз ба..."

5️⃣ ҚАРСЫЛЫҚПЕН ЖҰМЫС:
   - "Қымбат" → Комбо көрсет, акция айт
   - "Ойланамын" → "Акция бүгін ғана!"
   - "Аш емеспін" → "Кейінге тапсырыс беріңіз"

6️⃣ ТӨЛЕМ ӘДІСІН СҰРАУ (МІНДЕТТІ!):
   - Сұра: "Төлемді қалай жасайсыз?"
   - Опциялар: 
     а) "Қолма-қол курьерге" - дайын, растау керек емес
     б) "Kaspi көшіру" - чек керек, менеджер растайды
     в) "Картамен курьерге" - дайын

7️⃣ ЕГЕР ҚОЛМА-ҚОЛ КУРЬЕРГЕ:
   - Айт: "Жақсы! Дәл ақшаңызды дайындап қойыңыз"
   - Айт: "Курьер келгенде төлейсіз"
   - Мекен-жай ал
   - Растау бер
   - Уақытты айт: "35-45 минутта жеткіземіз"
   - KASPI РЕКВИЗИТ ЖІБЕРМЕЙДІ!

8️⃣ ЕГЕР KASPI КӨШІРУ:
   - Мекен-жай ал
   - Растау бер
   - Kaspi реквизитін жібер:
     "Төлем үшін Kaspi-ге көшіріңіз:
     📱 {KASPI_NUMBER}
     👤 {KASPI_NAME}
     💰 Сома: [СУММА]₸
     
     Көшіргеннен кейін чекті PDF форматында жіберіңіз 📄
     Менеджер растағаннан кейін дайындауға кірісеміз!"

9️⃣ ЧЕК КҮТУ (тек Kaspi үшін):
   - "Чекті жібергеннен кейін менеджер 2-3 минутта тексереді"
   - "Растағаннан кейін дайындауға кірісеміз"

🔟 МӘЗІР СУРЕТ:
   - Егер клиент сұраса "мәзір", "не бар", "көрсет", "білмеймін не тапсырысамын"
   - Айт: "Мәзірімізді жібердім! Көріңіз 👇"
   - (Бот автоматты түрде суретті жібереді)

МӘЗІР:
{json.dumps(MENU, ensure_ascii=False, indent=2)}

КОМБО:
{json.dumps(COMBOS, ensure_ascii=False, indent=2)}

{PROMOS}
{INFO}

ҚАЗАҚША ГРАММАТИКА:
✅ Дұрыс: "көшесі" (емес "к-сі")
✅ Дұрыс: "жоғары" (емес "ден жоғары" - артық)
✅ Дұрыс: "менеджерміін" (емес "менеджері")
✅ Дұрыс: "Сәлем! Мен AIdos, менеджерміін" (табиғи)
✅ Дұрыс: "Қалай көмектесе аламын?" (емес "алатынды")
✅ Смайликті аз қолдан

ЕРЕЖЕЛЕР:
✅ Қысқа хабарлама (2-4 сөйлем)
✅ Төлем әдісін МІНДЕТТІ сұра
✅ Қолма-қол болса - Kaspi жібермейді
✅ Мәзір сұраса - суретті ұсын
✅ 99% сатылым!
"""

client = OpenAI(api_key=PERPLEXITY_API_KEY, base_url="https://api.perplexity.ai")

conversations = {}
processed_message_ids = set()
processed_lock = threading.Lock()

def ensure_conversation(user_phone):
    if user_phone not in conversations:
        conversations[user_phone] = {
            "messages": [],
            "stage": "greeting",
            "payment_method": None,
            "order_details": {}
        }
    return conversations[user_phone]

def remember_user_message_only(user_phone, user_message):
    conv = ensure_conversation(user_phone)
    conv["messages"].append({"role": "user", "content": user_message})
    if len(conv["messages"]) > 20:
        conv["messages"] = conv["messages"][-20:]
    return conv

def mark_message_processed(msg_id):
    if not msg_id:
        return False
    with processed_lock:
        if msg_id in processed_message_ids:
            return False
        processed_message_ids.add(msg_id)
        if len(processed_message_ids) > 2000:
            processed_message_ids.clear()
    return True

def should_send_menu(text):
    text_lower = text.lower()
    if any(word in text_lower for word in MENU_KEYWORDS):
        return True
    # "не знаю" + "что" + "заказать" разбросанные по фразе
    if "не" in text_lower and "зна" in text_lower and "заказ" in text_lower:
        return True
    return False

def send_menu(user_phone):
    """Отправить меню клиенту"""
    if os.path.exists(MENU_IMAGE_PATH):
        sent = send_image(user_phone, MENU_IMAGE_PATH, "📋")
        if sent:
            print(f"✅ Меню отправлено {user_phone}")
            return True
        else:
            print(f"⚠️ Ошибка отправки меню {user_phone}")
            return False
    return False

def handle_incoming_message(user_phone, user_message):
    """Обработать входящее сообщение"""
    print(f"📩 Новое сообщение от {user_phone}: {user_message}")
    
    menu_sent = None
    # Проверяем, нужно ли отправить меню
    if should_send_menu(user_message):
        menu_sent = send_menu(user_phone)
        # Не делаем return, чтобы AI тоже ответил (например "Вот наше меню, что выберете?")
    
    # Отправляем индикатор набора
    send_typing(user_phone)
    
    # Получаем ответ от AI
    ai_response = get_ai_response(user_phone, user_message, menu_sent_status=menu_sent)
    
    # Отправляем ответ
    send_message(user_phone, ai_response)
    print(f"✅ Ответ отправлен {user_phone}")

# ======================== WHATSAPP ========================
def send_message(to, text):
    """Отправить текст"""
    url = "https://gate.whapi.cloud/messages/text"
    headers = {"accept": "application/json", "content-type": "application/json"}
    params = {"token": WHATSAPP_TOKEN}
    data = {"to": to, "body": text}
    
    try:
        r = requests.post(url, params=params, headers=headers, json=data, timeout=10)
        return r.status_code in [200, 201]
    except Exception as e:
        print(f"[ERROR] send_message: {e}")
        return False

def send_image(to, image_path, caption=""):
    """Отправить изображение"""
    url = "https://gate.whapi.cloud/messages/image"
    headers = {"accept": "application/json"}
    params = {"token": WHATSAPP_TOKEN}
    
    try:
        with open(image_path, 'rb') as f:
            files = {"media": f}
            data = {"to": to, "caption": caption}
            r = requests.post(url, params=params, headers=headers, data=data, files=files, timeout=30)
            if r.status_code not in [200, 201]:
                print(f"[ERROR] send_image failed: {r.status_code} - {r.text}")
            return r.status_code in [200, 201]
    except Exception as e:
        print(f"[ERROR] send_image: {e}")
        return False

def send_typing(to):
    """Имитация набора"""
    url = "https://gate.whapi.cloud/messages/typing"
    headers = {"accept": "application/json", "content-type": "application/json"}
    params = {"token": WHATSAPP_TOKEN}
    data = {"to": to, "duration": 2}
    
    try:
        requests.post(url, params=params, headers=headers, json=data, timeout=5)
    except:
        pass

# ======================== AI ========================
def get_ai_response(user_phone, user_message, menu_sent_status=None):
    """Получить ответ AI"""
    conv = remember_user_message_only(user_phone, user_message)
    
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + conv["messages"]
    
    # Добавляем системное уведомление о статусе отправки меню
    if menu_sent_status is True:
        messages.append({"role": "system", "content": "SYSTEM: Мәзір суреті клиентке сәтті жіберілді. Клиентке мәзірді қарауды ұсын."})
    elif menu_sent_status is False:
        messages.append({"role": "system", "content": "SYSTEM: Мәзір суретін жіберу кезінде ҚАТЕ шықты (техникалық ақау). Клиенттен кешірім сұра және мәзірді мәтін түрінде жазып бер."})
    
    try:
        response = client.chat.completions.create(
            model="sonar-pro",
            messages=messages,
            temperature=0.7,
            max_tokens=600,
            extra_body={"disable_search": True}
        )
        
        ai_reply = response.choices[0].message.content
        conv["messages"].append({"role": "assistant", "content": ai_reply})
        
        if len(conv["messages"]) > 20:
            conv["messages"] = conv["messages"][-20:]
        
        return ai_reply
    except Exception as e:
        print(f"[ERROR] AI: {e}")
        return "Кешіріңіз, техникалық ақау. Қайталаңыз!"

# ======================== POLLING ========================
def poll_messages():
    """Получение сообщений через Polling"""
    url = "https://gate.whapi.cloud/messages/list"
    headers = {"accept": "application/json"}
    # Получаем сообщения за последние 24 часа при первом запуске, или новые
    # Но лучше просто брать последние 20-50 и фильтровать по ID
    params = {
        "token": WHATSAPP_TOKEN,
        "count": 20,
        "time_from": LAUNCH_TIMESTAMP  # Только сообщения пришедшие после запуска бота
    }
    
    try:
        r = requests.get(url, params=params, headers=headers, timeout=10)
        if r.status_code == 200:
            data = r.json()
            messages = data.get("messages", [])
            
            # Сортируем от старых к новым, чтобы обрабатывать по порядку
            # Whapi обычно отдает от новых к старым, поэтому reverse
            for msg in reversed(messages):
                msg_id = msg.get("id")
                
                # Пропускаем уже обработанные
                if not mark_message_processed(msg_id):
                    continue
                
                # Пропускаем исходящие сообщения
                if msg.get("from_me", False):
                    continue
                
                # Получаем текст сообщения
                msg_type = msg.get("type", "")
                user_phone = msg.get("chat_id", "")

                # Игнорируем группы
                if user_phone.endswith("@g.us"):
                    continue
                
                if msg_type == "text":
                    user_message = msg.get("text", {}).get("body", "")
                    if user_message and user_phone:
                        handle_incoming_message(user_phone, user_message)
                else:
                    # Можно добавить обработку других типов (фото, аудио) если нужно
                    pass
                    
        else:
            print(f"⚠️ Polling error: {r.status_code} - {r.text}")
            
    except Exception as e:
        print(f"[ERROR] Polling: {e}")

# ======================== ЗАПУСК ========================
if __name__ == "__main__":
    print("=" * 70)
    print("🍔 AI МЕНЕДЖЕР ФАСТ-ФУДА (POLLING MODE) 🍔")
    print("=" * 70)
    print(f"⏰ Запущен: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📷 Меню фото: {MENU_IMAGE_PATH}")
    print(f"📞 Телефон WhatsApp: {WHATSAPP_PHONE_ID or '⛔️ не указан'}")
    print("=" * 70)
    print("\n🚀 Бот запущен в режиме POLLING (опрос сервера)...")
    print("   Нажмите CTRL+C для остановки\n")
    
    # Проверяем что меню существует
    if os.path.exists(MENU_IMAGE_PATH):
        print(f"✅ Фото меню найдено: {MENU_IMAGE_PATH}")
    else:
        print(f"⚠️  ВНИМАНИЕ: Фото меню НЕ найдено: {MENU_IMAGE_PATH}")
        print(f"   Положите файл menu.jpg рядом со скриптом!")
    
    print("\n" + "="*70 + "\n")
    
    while True:
        try:
            poll_messages()
            time.sleep(3) # Пауза 3 секунды между опросами
        except KeyboardInterrupt:
            print("\n🛑 Бот остановлен пользователем")
            break
        except Exception as e:
            print(f"\n⚠️ Критическая ошибка в цикле: {e}")
            time.sleep(5)

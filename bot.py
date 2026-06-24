import asyncio
import os
import aiohttp
from datetime import datetime, timedelta
from aiogram import Bot, Dispatcher, types, F
from aiogram.types import FSInputFile
from aiogram.filters import CommandStart, Command

API_TOKEN = "8907652281:AAFrlMa5y0ATF0O6y-IedLn7XiNsA59eArM"
CRYPTO_PAY_TOKEN = "557740:AAgfnpkZTLPszaKe9qbvkEsO8mO5l8jpHoB"
SUPPORT_USERNAME = "https://t.me/ehvao"
CRYPTO_API_URL = "https://pay.crypt.bot/api"
ADMIN_ID = 123456789  # Замени на свой Telegram ID

PHONE_PATHS = {
    "welcome": "/storage/emulated/0/ShevaVPN/welcom.jpg",
    "tariff": "/storage/emulated/0/ShevaVPN/tarif.png",
    "profile": "/storage/emulated/0/ShevaVPN/profil.png",
    "support": "/storage/emulated/0/ShevaVPN/profil.png",
    "payment": "/storage/emulated/0/ShevaVPN/oplata.png",
    "success": "/storage/emulated/0/ShevaVPN/yspeh_oplata.png",
    "admin": "/storage/emulated/0/ShevaVPN/admin_panel.png"
}

RAILWAY_PATHS = {
    "welcome": "welcom.jpg",
    "tariff": "tarif.png",
    "profile": "profil.png",
    "support": "profil.png",
    "payment": "oplata.png",
    "success": "yspeh_oplata.png",
    "admin": "admin_panel.png"
}

if os.path.exists("/storage/emulated/0/ShevaVPN/welcom.jpg"):
    PATHS = PHONE_PATHS
else:
    PATHS = RAILWAY_PATHS

def get_photo(name):
    return FSInputFile(PATHS[name])

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

TARIFFS = {
    "7_days": {"name": "7 дней", "price": 3, "days": 7},
    "30_days": {"name": "30 дней", "price": 10, "days": 30},
    "90_days": {"name": "90 дней", "price": 25, "days": 90}
}

users = {}
pending_admin_give = {}

def get_user(user_id):
    if user_id not in users:
        users[user_id] = {
            "subscription": None,
            "expire_date": None,
            "created_at": datetime.now()
        }
    return users[user_id]

def main_keyboard():
    buttons = [
        [types.InlineKeyboardButton(text="Тариф", callback_data="tariff")],
        [types.InlineKeyboardButton(text="Профиль", callback_data="profile")],
        [types.InlineKeyboardButton(text="Поддержка", callback_data="support")]
    ]
    return types.InlineKeyboardMarkup(inline_keyboard=buttons)

def tariff_keyboard():
    buttons = [
        [types.InlineKeyboardButton(text="7 дней - 3$", callback_data="buy_7_days")],
        [types.InlineKeyboardButton(text="30 дней - 10$", callback_data="buy_30_days")],
        [types.InlineKeyboardButton(text="90 дней - 25$", callback_data="buy_90_days")],
        [types.InlineKeyboardButton(text="Назад", callback_data="back_to_main")]
    ]
    return types.InlineKeyboardMarkup(inline_keyboard=buttons)

def back_keyboard():
    buttons = [
        [types.InlineKeyboardButton(text="Назад", callback_data="back_to_main")]
    ]
    return types.InlineKeyboardMarkup(inline_keyboard=buttons)

def support_keyboard():
    buttons = [
        [types.InlineKeyboardButton(text="Написать в поддержку", url=SUPPORT_USERNAME)],
        [types.InlineKeyboardButton(text="Назад", callback_data="back_to_main")]
    ]
    return types.InlineKeyboardMarkup(inline_keyboard=buttons)

def payment_keyboard(pay_url: str, invoice_id: int):
    buttons = [
        [types.InlineKeyboardButton(text="Оплатить", url=pay_url)],
        [types.InlineKeyboardButton(text="Проверить оплату", callback_data=f"check_{invoice_id}")],
        [types.InlineKeyboardButton(text="Назад", callback_data="tariff")]
    ]
    return types.InlineKeyboardMarkup(inline_keyboard=buttons)

def admin_keyboard():
    buttons = [
        [types.InlineKeyboardButton(text="Выдать подписку", callback_data="admin_give_sub")],
        [types.InlineKeyboardButton(text="Статистика бота", callback_data="admin_stats")],
        [types.InlineKeyboardButton(text="Список пользователей", callback_data="admin_users")]
    ]
    return types.InlineKeyboardMarkup(inline_keyboard=buttons)

def admin_sub_keyboard():
    buttons = [
        [types.InlineKeyboardButton(text="7 дней", callback_data="admin_give_7")],
        [types.InlineKeyboardButton(text="30 дней", callback_data="admin_give_30")],
        [types.InlineKeyboardButton(text="90 дней", callback_data="admin_give_90")],
        [types.InlineKeyboardButton(text="Назад", callback_data="back_to_admin")]
    ]
    return types.InlineKeyboardMarkup(inline_keyboard=buttons)

async def create_invoice(amount: float, description: str):
    headers = {"Crypto-Pay-API-Token": CRYPTO_PAY_TOKEN}
    data = {
        "asset": "USDT",
        "amount": str(amount),
        "description": description
    }
    async with aiohttp.ClientSession() as session:
        async with session.get(f"{CRYPTO_API_URL}/createInvoice", headers=headers, params=data) as resp:
            result = await resp.json()
            return result["result"]

async def get_invoice(invoice_id: int):
    headers = {"Crypto-Pay-API-Token": CRYPTO_PAY_TOKEN}
    params = {"invoice_id": invoice_id}
    async with aiohttp.ClientSession() as session:
        async with session.get(f"{CRYPTO_API_URL}/getInvoices", headers=headers, params=params) as resp:
            result = await resp.json()
            return result["result"]["items"][0]

@dp.message(CommandStart())
async def start_command(message: types.Message):
    await message.answer_photo(
        photo=get_photo("welcome"),
        caption="Добро пожаловать в Sheva VPN, выберите услугу:",
        reply_markup=main_keyboard()
    )

@dp.message(Command("admin"))
async def admin_command(message: types.Message):
    if message.from_user.id == ADMIN_ID:
        await message.answer_photo(
            photo=get_photo("admin"),
            caption="Админ-панель Sheva VPN",
            reply_markup=admin_keyboard()
        )

@dp.callback_query(lambda c: c.data == "back_to_admin")
async def back_to_admin(callback: types.CallbackQuery):
    if callback.from_user.id == ADMIN_ID:
        await callback.message.answer_photo(
            photo=get_photo("admin"),
            caption="Админ-панель Sheva VPN",
            reply_markup=admin_keyboard()
        )
    await callback.answer()

@dp.callback_query(lambda c: c.data == "admin_stats")
async def admin_stats(callback: types.CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer()
        return
    
    total_users = len(users)
    active_subs = sum(1 for u in users.values() if u["expire_date"] and u["expire_date"] > datetime.now())
    
    text = (
        f"Статистика бота:\n\n"
        f"Всего пользователей: {total_users}\n"
        f"Активных подписок: {active_subs}"
    )
    await callback.message.answer(text=text)
    await callback.answer()

@dp.callback_query(lambda c: c.data == "admin_users")
async def admin_users_list(callback: types.CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer()
        return
    
    if not users:
        text = "Пользователей пока нет."
    else:
        text = "Список пользователей:\n\n"
        for user_id, data in users.items():
            status = "Активна" if data["expire_date"] and data["expire_date"] > datetime.now() else "Нет подписки"
            expire = data["expire_date"].strftime("%d.%m.%Y") if data["expire_date"] else "Нет"
            text += f"ID: {user_id}\nСтатус: {status}\nИстекает: {expire}\n\n"
    
    await callback.message.answer(text=text)
    await callback.answer()

@dp.callback_query(lambda c: c.data == "admin_give_sub")
async def admin_give_sub(callback: types.CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer()
        return
    
    await callback.message.answer(
        text="Выберите срок подписки:",
        reply_markup=admin_sub_keyboard()
    )
    await callback.answer()

@dp.callback_query(lambda c: c.data.startswith("admin_give_"))
async def admin_give_days(callback: types.CallbackQuery):
    if callback.from_user.id != ADMIN_ID:
        await callback.answer()
        return
    
    days = int(callback.data.replace("admin_give_", ""))
    pending_admin_give[callback.from_user.id] = days
    
    await callback.message.answer(
        text=f"Отправьте ID пользователя кому выдать подписку на {days} дней.\nПросто отправьте число в чат."
    )
    await callback.answer()

@dp.message(F.text.regexp(r"^\d+$"))
async def process_user_id(message: types.Message):
    if message.from_user.id != ADMIN_ID:
        return
    
    if message.from_user.id not in pending_admin_give:
        return
    
    user_id = int(message.text)
    days = pending_admin_give.pop(message.from_user.id)
    
    user = get_user(user_id)
    user["subscription"] = "admin_gift"
    user["expire_date"] = datetime.now() + timedelta(days=days)
    
    await message.answer_photo(
        photo=get_photo("success"),
        caption=f"Подписка на {days} дней успешно выдана пользователю {user_id}.",
        reply_markup=admin_keyboard()
    )

@dp.callback_query(lambda c: c.data == "back_to_main")
async def back_to_main(callback: types.CallbackQuery):
    await callback.message.answer_photo(
        photo=get_photo("welcome"),
        caption="Добро пожаловать в Sheva VPN, выберите услугу:",
        reply_markup=main_keyboard()
    )
    await callback.answer()

@dp.callback_query(lambda c: c.data == "tariff")
async def tariff_callback(callback: types.CallbackQuery):
    await callback.message.answer_photo(
        photo=get_photo("tariff"),
        caption="7 дней - 3$\n30 дней - 10$\n90 дней - 25$\n\nВыберите тариф для оплаты:",
        reply_markup=tariff_keyboard()
    )
    await callback.answer()

@dp.callback_query(lambda c: c.data.startswith("buy_"))
async def buy_tariff(callback: types.CallbackQuery):
    tariff_key = callback.data.replace("buy_", "")
    tariff = TARIFFS[tariff_key]
    
    invoice = await create_invoice(tariff["price"], f"Sheva VPN - {tariff['name']}")
    
    await callback.message.answer_photo(
        photo=get_photo("payment"),
        caption=f"Счет на оплату создан.\n\nТариф: {tariff['name']}\nСумма: {tariff['price']}$\n\nНажмите кнопку Оплатить для перехода к оплате.",
        reply_markup=payment_keyboard(invoice["pay_url"], invoice["invoice_id"])
    )
    await callback.answer()

@dp.callback_query(lambda c: c.data.startswith("check_"))
async def check_payment(callback: types.CallbackQuery):
    invoice_id = int(callback.data.replace("check_", ""))
    
    invoice = await get_invoice(invoice_id)
    
    if invoice["status"] == "paid":
        tariff_key = None
        for key, tariff in TARIFFS.items():
            if tariff["name"] in invoice.get("description", ""):
                tariff_key = key
                break
        
        user = get_user(callback.from_user.id)
        user["subscription"] = "paid"
        if tariff_key:
            user["expire_date"] = datetime.now() + timedelta(days=TARIFFS[tariff_key]["days"])
        else:
            user["expire_date"] = datetime.now() + timedelta(days=30)
        
        await callback.message.answer_photo(
            photo=get_photo("success"),
            caption="Оплата прошла успешно. Ваш тариф активирован.",
            reply_markup=main_keyboard()
        )
    else:
        await callback.message.answer_photo(
            photo=get_photo("payment"),
            caption="Оплата еще не поступила. Попробуйте проверить позже.",
            reply_markup=main_keyboard()
        )
    await callback.answer()

@dp.callback_query(lambda c: c.data == "profile")
async def profile_callback(callback: types.CallbackQuery):
    user = get_user(callback.from_user.id)
    user_id = callback.from_user.id
    username = callback.from_user.username or "Не указан"
    first_name = callback.from_user.first_name or "Не указано"
    
    if user["expire_date"] and user["expire_date"] > datetime.now():
        days_left = (user["expire_date"] - datetime.now()).days
        sub_status = f"Активна\nОсталось дней: {days_left}"
        expire_date = user["expire_date"].strftime("%d.%m.%Y")
    else:
        sub_status = "Нет активной подписки"
        expire_date = "Нет"
    
    created_date = user["created_at"].strftime("%d.%m.%Y")
    
    text = (
        f"Профиль пользователя\n\n"
        f"ID: {user_id}\n"
        f"Имя: {first_name}\n"
        f"Username: @{username}\n"
        f"Дата регистрации: {created_date}\n"
        f"Подписка: {sub_status}\n"
        f"Дата окончания: {expire_date}"
    )
    
    await callback.message.answer_photo(
        photo=get_photo("profile"),
        caption=text,
        reply_markup=back_keyboard()
    )
    await callback.answer()

@dp.callback_query(lambda c: c.data == "support")
async def support_callback(callback: types.CallbackQuery):
    await callback.message.answer_photo(
        photo=get_photo("support"),
        caption="По всем вопросам обращайтесь в чат с поддержкой.",
        reply_markup=support_keyboard()
    )
    await callback.answer()

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
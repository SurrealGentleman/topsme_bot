from aiogram import types, Dispatcher

from app.bot.handlers.training import training_start
from app.bot.services.db import get_user_by_tg_id
from app.db.models.user import UserRole
from app.shared.i18n import get_message
from app.bot.keyboards.keyboards import get_language_keyboard


# async def start_handler(message: types.Message):
#     user = await get_user_by_tg_id(message.chat.id)
#     if not user["value"]:
#         await message.answer(get_message(lang='start', key='SELECT_LANGUAGE'), reply_markup=await get_language_keyboard())
#     else:
#         await message.answer(get_message(lang=user.language, key='registration_already'))

"""Хендлер /start: регистрация нового пользователя или работа с ролью"""
async def start_handler(message: types.Message):
    resp_user = await get_user_by_tg_id(message.chat.id)

    # --- Новый пользователь ---
    if not resp_user["success"]:
        await message.answer(
            get_message(lang='start', key='SELECT_LANGUAGE'),
            reply_markup=await get_language_keyboard()
        )
        return

    # --- Существующий пользователь ---
    if resp_user["value"].role == UserRole.ADMIN:
        await message.answer(get_message(lang=resp_user["value"].language, key="WELCOME_ADMIN")) #админ
    elif resp_user["value"].role == UserRole.TRAINER:
        await message.answer(get_message(lang=resp_user["value"].language, key="WELCOME_TRAINER")) #тренер
    elif resp_user["value"].role == UserRole.CANDIDATE:
        await message.answer(get_message(lang=resp_user["value"].language, key="WELCOME_CANDIDATE")) #кандидат
    elif resp_user["value"].role == UserRole.TRAINEE:
        await training_start(message, resp_user["value"]) #обучающийся
    elif resp_user["value"].role == UserRole.AGENT:
        await lead_start(message, resp_user["value"]) #агент
        # await message.answer(get_message(lang=resp_user["value"].language, key="WELCOME_AGENT")) #агент
    # else:
    #     # На случай неизвестной роли
    #     await message.answer(get_message(lang=user.language, key="WELCOME_DEFAULT"))

def register(dp: Dispatcher):
    dp.register_message_handler(start_handler, commands=['start'])

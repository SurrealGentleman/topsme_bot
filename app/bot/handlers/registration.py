import logging
import traceback

from aiogram import Dispatcher
from aiogram.dispatcher import FSMContext
from aiogram.types import Message
from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.bot_instance import bot
from app.bot.handlers.training import training_start, hello_training
from app.bot.services.api import post_bitrix_request_aio, settings
from app.bot.services.db import registration_user, checking_is_agent
from app.bot.states import Registration
from app.db.database import get_session
from app.db.models.user import User, UserRole
from app.shared.i18n import get_message

logger = logging.getLogger(__name__)

'''процесс регистрации: поиск в битриксе -> 
если ДА: Добавление в БД, Добавление в группу, Отправка сообщения
если НЕТ: Отправка сообщения'''
async def process_email(message: Message, state: FSMContext):
    email = message.text.strip().lower()
    name = message.from_user.full_name
    data = await state.get_data()
    lang = data.get("language")
    telegram_id = message.from_user.id

    # Поиск пользователя
    bitrix_response = await post_bitrix_request_aio(endpoint="user.search", json={
        "FILTER": {
            "EMAIL": email
        }
    })

    user = bitrix_response.get("result", [])

    if user:
        bitrix_id = user[0]["ID"]
        role = user[0]["WORK_POSITION"]

        role_in_db = UserRole.CANDIDATE

        if role == "агент":
            role_in_db = UserRole.AGENT
        elif role == "руководитель отдела продаж":
            role_in_db = UserRole.ROP
        elif role == "администратор":
            role_in_db = UserRole.ADMIN

        # Добавление в БД
        result = await registration_user(telegram_id=int(telegram_id), bitrix_user_id=int(bitrix_id), name=name, email=email, language=lang, role=role_in_db)
        if not result["success"]:
            await bot.send_message(
                chat_id=message.chat.id,
                text=get_message(lang=lang, key='registration_already')
            )
            return

        # Добавление пользователя в группу в Bitrix
        await post_bitrix_request_aio(endpoint="sonet_group.user.add.json", json={
                "GROUP_ID": settings.BITRIX_GROUP_ID,
                "USER_ID": int(bitrix_id),
                "ROLE": "E"  # E = пользователь, A = админ, K = владелец
            })

        # Отправка сообщения об успешной регистрации
        await bot.send_message(
            chat_id=message.chat.id,
            text=get_message(lang=lang, key='registration_completed')
        )
        await state.finish()
    else:
        # Отправка сообщения об отклоненной регистрации
        await bot.send_message(
            chat_id=message.chat.id,
            text=get_message(lang=lang, key='email_not_found')
        )

# async def process_email(message: Message, state: FSMContext):
#     email = message.text.strip().lower()
#     name = message.from_user.full_name
#     data = await state.get_data()
#     lang = data.get("language")
#     telegram_id = message.from_user.id
#
#     # Поиск пользователя в бд
#     user = await checking_is_agent(telegram_id)
#
#     if not user["success"]:
#         bitrix_id = -1
#         # Добавление в БД
#         result = await registration_user(telegram_id=telegram_id, bitrix_user_id=int(bitrix_id), name=name, email=email, language=lang)
#         if not result["success"]:
#             await bot.send_message(
#                 chat_id=message.chat.id,
#                 text=get_message(lang=lang, key='registration_already')
#             )
#             return
#
#         # Отправка сообщения об успешной регистрации
#         await bot.send_message(
#             chat_id=message.chat.id,
#             text=get_message(lang=lang, key='registration_completed_only_db')
#         )
#         # await state.finish()
#
#         #Запуск обучения
#         await hello_training(message, state)
#     else:
#         # Отправка сообщения об том что уже зареган
#         await bot.send_message(
#             chat_id=message.chat.id,
#             text=get_message(lang=lang, key='registration_already')
#         )

def register(dp: Dispatcher):
    dp.register_message_handler(process_email, state=Registration.waiting_for_email)

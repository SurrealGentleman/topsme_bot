from aiogram import types, Dispatcher
from aiogram.dispatcher import FSMContext

from app.bot.services.db import get_user_by_tg_id, start_training, get_progress_training, get_lang_at_agent
from app.bot.services.json import get_theory
from app.bot.states import TrainingState
from app.db.models.user import UserRole
from app.shared.i18n import get_message
from app.bot.keyboards.keyboards import get_language_keyboard, get_ready_training_keyboard

"""Запуск обучения"""
async def hello_training(message: types.Message, state: FSMContext):
    data = await state.get_data()
    lang = await get_lang_at_agent(message.chat.id)
    print("LANG_FROM_DATA", data.get("language"))
    print("LANG_FROM_DB", lang)

    # Приветственное сообщение
    text = get_message(lang=lang["value"], key='hello_training')
    keyboard = await get_ready_training_keyboard(message.chat.id)
    await message.answer(
        text=text,
        reply_markup=keyboard
    )
    return


async def training_start(message: types.Message, state: FSMContext):
    # запись в бд
    await start_training(message.chat.id)
    # вызов ф показать теорию(данные из бд) с кнопкой "ответить"
    await print_theory(message, state)

async def print_theory(message: types.Message, state: FSMContext):
    block_id = await get_progress_training(message.chat.id)
    block = get_theory(block_id)
    print("BLOCK", block)

    # await state.update_data(block_id=block_id, theory_step=1, question_step=1)

    for i in range(1, len(block["theory"])):
        theory = block["theory"][str(i)]
        await message.answer(theory["text"])
        # await message.answer_photo(theory["picture"])


    # first_theory = block["theory"]["1"]
    # await message.answer(first_theory["text"])
    # await message.answer_photo(first_theory["picture"])

    await message.answer(f"Когда будете готовы перейти к вопросам, нажмите кнопку:",
                         reply_markup=types.ReplyKeyboardMarkup(
                             keyboard=[[types.KeyboardButton(text="ГОТОВ К ВОПРОСУ")]],
                             resize_keyboard=True
                         ))

    await state.set_state(TrainingState.theory_step)

# @training_router.message(TrainingState.theory_step, lambda m: m.text == "ГОТОВ К ВОПРОСУ")
# async def training_questions(message: types.Message, state: FSMContext):
#     """Показать первый вопрос"""
#     data = await state.get_data()
#     block = load_training_block(data["block_id"])
#     question = block["questions"][str(data["question_step"])]
#
#     await message.answer(f"Вопрос: {question}")
#     await state.set_state(TrainingState.question_step)
#
#
# @training_router.message(TrainingState.question_step)
# async def handle_answer(message: types.Message, state: FSMContext):
#     """Проверка ответа через нейросеть"""
#     data = await state.get_data()
#     block = load_training_block(data["block_id"])
#     q_id = str(data["question_step"])
#     question = block["questions"][q_id]
#
#     result = await check_answer_with_ai(
#         theory="\n".join([t["text"] for t in block["theory"].values()]),
#         question=question,
#         answer=message.text
#     )
#
#     if result["result"] == "correct":
#         await message.answer("✅ Верно! Переходим дальше...")
#         await save_stat(message.from_user.id, data["block_id"], q_id, message.text, True)
#
#         next_q = data["question_step"] + 1
#         if str(next_q) in block["questions"]:
#             await state.update_data(question_step=next_q)
#             await message.answer(f"Вопрос: {block['questions'][str(next_q)]}")
#         else:
#             await message.answer("🎉 Вы завершили этот блок обучения!")
#             await state.clear()
#
#     else:
#         await message.answer("❌ Ошибка. Вот подсказка из теории:")
#         await message.answer(result["comment"])
#         await save_stat(message.from_user.id, data["block_id"], q_id, message.text, False)
#
#         await message.answer("Попробуйте снова, когда будете готовы:",
#                              reply_markup=types.ReplyKeyboardMarkup(
#                                  keyboard=[[types.KeyboardButton(text="ГОТОВ К ВОПРОСУ")]],
#                                  resize_keyboard=True
#                              ))






def register(dp: Dispatcher):
    # dp.register_message_handler(hello_training)
    dp.register_message_handler(training_start, lambda c: c.data.startswith("ready_training"))

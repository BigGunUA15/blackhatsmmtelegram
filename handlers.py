import logging
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from states import AuthStates

router = Router()

@router.message(Command('start'))
async def start_handler(message: Message, state: FSMContext):
    """Команда /start - начало авторизации"""
    db = message.bot.get('db')

    # Проверяем, авторизован ли уже пользователь
    user = await db.get_user_by_telegram_id(message.from_user.id)
    if user:
        await show_main_menu(message, user)
        return

    await message.answer(
        "👋 Добро пожаловать в BlackHatSMM Bot!\n\n"
        "Для входа введите ваш email, который используете на сайте:"
    )
    await state.set_state(AuthStates.waiting_email)

@router.message(AuthStates.waiting_email)
async def process_email(message: Message, state: FSMContext):
    """Обработка введенного email"""
    email = message.text.strip()

    # Простая валидация email
    if '@' not in email or '.' not in email:
        await message.answer("❌ Неверный формат email. Попробуйте снова:")
        return

    await state.update_data(email=email)
    await message.answer("🔐 Теперь введите ваш пароль:")
    await state.set_state(AuthStates.waiting_password)

@router.message(AuthStates.waiting_password)
async def process_password(message: Message, state: FSMContext):
    """Обработка введенного пароля и авторизация"""
    db = message.bot.get('db')
    data = await state.get_data()
    email = data['email']
    password = message.text.strip()

    # Удаляем сообщение с паролем для безопасности
    try:
        await message.delete()
    except:
        pass

    # Получаем пользователя из БД
    user = await db.get_user_by_email(email)

    if not user:
        await message.answer(
            "❌ Пользователь с таким email не найден.\n"
            "Введите email снова:"
        )
        await state.set_state(AuthStates.waiting_email)
        return

    if not user['enabled']:
        await message.answer(
            "❌ Ваш аккаунт отключен.\n"
            "Обратитесь в поддержку."
        )
        await state.clear()
        return

    # Проверяем пароль
    if not await db.verify_password(password, user['password']):
        await message.answer(
            "❌ Неверный пароль.\n"
            "Введите email снова:"
        )
        await state.set_state(AuthStates.waiting_email)
        return

    # Привязываем Telegram ID
    await db.update_telegram_id(user['id'], message.from_user.id)

    await message.answer("✅ Авторизация прошла успешно!")
    await state.clear()

    # Показываем главное меню
    await show_main_menu(message, user)

async def show_main_menu(message_or_query, user):
    """Показать главное меню"""
    db = message_or_query.bot.get('db')
    client_profile = await db.get_client_profile(user['id'])

    if not client_profile:
        await message_or_query.answer("❌ Профиль клиента не найден.")
        return

    # Получаем количество аккаунтов и VA
    reddit_accounts = await db.get_reddit_accounts(client_profile['client_profile_id'])
    vas = await db.get_client_vas(client_profile['client_profile_id'])

    plan_text = f"({client_profile['plan']})" if client_profile['plan'] else "(без подписки)"

    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(
        text=f"📱 Мои Reddit аккаунты ({len(reddit_accounts)})", 
        callback_data="show_accounts"
    ))
    keyboard.add(InlineKeyboardButton(
        text=f"👥 Мои VA ({len(vas)})", 
        callback_data="show_vas"
    ))
    keyboard.add(InlineKeyboardButton(
        text="🚪 Выйти", 
        callback_data="logout"
    ))
    keyboard.adjust(1)

    text = f"🏠 **Главное меню**\n\n"
    text += f"👤 **Email:** {user['email']}\n"
    text += f"💎 **План:** {plan_text}\n"
    text += f"📊 **Аккаунтов Reddit:** {len(reddit_accounts)}\n"
    text += f"🤖 **VA ассистентов:** {len(vas)}"

    await message_or_query.answer(
        text, 
        parse_mode="Markdown",
        reply_markup=keyboard.as_markup()
    )

@router.callback_query(F.data == "show_accounts")
async def show_reddit_accounts(callback: CallbackQuery):
    """Показать Reddit аккаунты"""
    db = callback.bot.get('db')
    user = await db.get_user_by_telegram_id(callback.from_user.id)

    if not user:
        await callback.answer("❌ Не авторизован!", show_alert=True)
        return

    client_profile = await db.get_client_profile(user['id'])
    accounts = await db.get_reddit_accounts(client_profile['client_profile_id'])

    if not accounts:
        await callback.message.answer("📭 У вас нет Reddit аккаунтов.")
        await callback.answer()
        return

    text = f"📱 **Ваши Reddit аккаунты ({len(accounts)})**\n\n"

    for i, account in enumerate(accounts, 1):
        va_info = f" (управляет: **{account['va_name']}**)" if account['va_name'] else " (без VA)"
        text += f"{i}. **@{account['username']}**{va_info}\n"

    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_menu"))

    await callback.message.edit_text(
        text, 
        parse_mode="Markdown",
        reply_markup=keyboard.as_markup()
    )
    await callback.answer()

@router.callback_query(F.data == "show_vas")
async def show_vas(callback: CallbackQuery):
    """Показать VA ассистентов"""
    db = callback.bot.get('db')
    user = await db.get_user_by_telegram_id(callback.from_user.id)

    if not user:
        await callback.answer("❌ Не авторизован!", show_alert=True)
        return

    client_profile = await db.get_client_profile(user['id'])
    vas = await db.get_client_vas(client_profile['client_profile_id'])

    if not vas:
        await callback.message.answer("👥 У вас нет VA ассистентов.")
        await callback.answer()
        return

    text = f"👥 **Ваши VA ассистенты ({len(vas)})**\n\n"

    keyboard = InlineKeyboardBuilder()

    for i, va in enumerate(vas, 1):
        telegram_status = "📱" if va['telegram_id'] else "📧"
        text += f"{i}. {telegram_status} **{va['full_name']}**\n"
        text += f"   📧 {va['email'] or 'не указан'}\n"
        text += f"   📊 Аккаунтов: {va['managed_accounts']}\n"
        text += f"   📅 С нами с: {va['created_at'].strftime('%d.%m.%Y')}\n"

        if va['note']:
            note_preview = va['note'][:50] + "..." if len(va['note']) > 50 else va['note']
            text += f"   📝 {note_preview}\n"

        text += "\n"

        # Добавляем кнопку для каждого VA
        keyboard.add(InlineKeyboardButton(
            text=f"📊 {va['full_name']}", 
            callback_data=f"va_details_{va['id']}"
        ))

    keyboard.add(InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_menu"))
    keyboard.adjust(1)

    await callback.message.edit_text(
        text, 
        parse_mode="Markdown",
        reply_markup=keyboard.as_markup()
    )
    await callback.answer()

@router.callback_query(F.data.startswith("va_details_"))
async def show_va_details(callback: CallbackQuery):
    """Показать детали конкретного VA"""
    va_id = int(callback.data.split("_")[-1])
    db = callback.bot.get('db')

    # Получаем аккаунты VA
    va_accounts = await db.get_va_reddit_accounts(va_id)

    text = f"📊 **Детали VA**\n\n"

    if va_accounts:
        text += f"📱 **Управляемые аккаунты ({len(va_accounts)})**:\n"
        for i, account in enumerate(va_accounts, 1):
            text += f"{i}. @{account['username']}\n"
    else:
        text += "📭 Нет управляемых аккаунтов\n"

    keyboard = InlineKeyboardBuilder()
    keyboard.add(InlineKeyboardButton(text="⬅️ К списку VA", callback_data="show_vas"))

    await callback.message.edit_text(
        text, 
        parse_mode="Markdown",
        reply_markup=keyboard.as_markup()
    )
    await callback.answer()

@router.callback_query(F.data == "back_to_menu")
async def back_to_menu(callback: CallbackQuery):
    """Вернуться в главное меню"""
    db = callback.bot.get('db')
    user = await db.get_user_by_telegram_id(callback.from_user.id)
    await show_main_menu(callback.message, user)
    await callback.answer()

@router.callback_query(F.data == "logout")
async def logout(callback: CallbackQuery, state: FSMContext):
    """Выход из системы"""
    db = callback.bot.get('db')

    # Удаляем Telegram ID из базы
    await db.pool.execute(
        "UPDATE users SET telegram_id = NULL WHERE telegram_id = $1",
        callback.from_user.id
    )

    await state.clear()
    await callback.message.edit_text(
        "👋 Вы вышли из системы.\n"
        "Для повторного входа используйте /start"
    )
    await callback.answer()

@router.message()
async def unknown_message(message: Message):
    """Обработка неизвестных команд"""
    await message.answer(
        "❓ Неизвестная команда.\n"
        "Используйте /start для начала работы."
    )

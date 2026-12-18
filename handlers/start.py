from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from db import Database
from keyboards import lang_select_kb, main_menu_kb
from texts import t

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, db: Database) -> None:
    await state.clear()
    await db.ensure_user(message.from_user.id)
    await message.answer(
        t("en", "choose_lang"),
        reply_markup=lang_select_kb(),
    )


@router.callback_query(F.data == "lang_menu")
async def open_lang_menu(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text(
        t("en", "choose_lang"),
        reply_markup=lang_select_kb(),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("lang:"))
async def set_language(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    await state.clear()
    lang = callback.data.split(":", 1)[1]
    if lang not in ("en", "ru"):
        lang = "en"
    await db.set_lang(callback.from_user.id, lang)
    await callback.message.edit_text(
        t(lang, "main_menu"),
        reply_markup=main_menu_kb(lang),
    )
    await callback.answer()


@router.callback_query(F.data == "menu")
async def back_to_menu(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    await state.clear()
    lang = await db.get_lang(callback.from_user.id)
    text = t(lang, "main_menu")
    kb = main_menu_kb(lang)

    if callback.message.photo:
        await callback.message.delete()
        await callback.message.answer(text, reply_markup=kb)
    else:
        await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data == "noop")
async def noop_callback(callback: CallbackQuery) -> None:
    await callback.answer()

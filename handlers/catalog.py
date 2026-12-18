import math
from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery

from config import Config
from db import Database, VALID_CATEGORIES
from keyboards import category_kb, edit_menu_kb, item_card_kb
from texts import render_card_text, t

router = Router()


@router.callback_query(F.data.startswith("cat:"))
async def open_category(
    callback: CallbackQuery, state: FSMContext, db: Database, config: Config
) -> None:
    await state.clear()
    _, category, page_str = callback.data.split(":")
    if category not in VALID_CATEGORIES:
        await callback.answer()
        return

    page = max(0, int(page_str))
    user_id = callback.from_user.id
    lang = await db.get_lang(user_id)

    total = await db.count_items(user_id, category)
    total_pages = max(1, math.ceil(total / config.page_size))
    page = min(page, total_pages - 1)
    offset = page * config.page_size

    items = await db.list_items(user_id, category, config.page_size, offset)
    header = t(lang, "cat_header", cat=t(lang, f"cat_{category}"), count=total)
    kb = category_kb(lang, category, items, page, total_pages)

    if callback.message.photo:
        await callback.message.delete()
        await callback.message.answer(header, reply_markup=kb)
    else:
        await callback.message.edit_text(header, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("item:"))
async def open_item_card(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    await state.clear()
    _, item_id_str, page_str = callback.data.split(":")
    item_id = int(item_id_str)
    page = max(0, int(page_str))
    user_id = callback.from_user.id
    lang = await db.get_lang(user_id)

    item = await db.get_item(user_id, item_id)
    if not item:
        await callback.answer(t(lang, "not_found"), show_alert=True)
        return

    caption = render_card_text(item, lang)
    kb = item_card_kb(lang, item["id"], item["category"], page)

    if callback.message.photo:
        await callback.message.edit_caption(caption=caption, reply_markup=kb)
    else:
        await callback.message.delete()
        await callback.message.answer_photo(
            photo=item["photo_file_id"],
            caption=caption,
            reply_markup=kb,
        )
    await callback.answer()


@router.callback_query(F.data.startswith("edit_menu:"))
async def open_edit_menu(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    await state.clear()
    item_id = int(callback.data.split(":", 1)[1])
    user_id = callback.from_user.id
    lang = await db.get_lang(user_id)

    item = await db.get_item(user_id, item_id)
    if not item:
        await callback.answer(t(lang, "not_found"), show_alert=True)
        return

    kb = edit_menu_kb(lang, item["id"], item["category"], page=0)
    if callback.message.photo:
        await callback.message.edit_caption(caption=t(lang, "edit_menu"), reply_markup=kb)
    else:
        await callback.message.edit_text(t(lang, "edit_menu"), reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("del:"))
async def delete_item_handler(
    callback: CallbackQuery, state: FSMContext, db: Database, config: Config
) -> None:
    await state.clear()
    _, item_id_str, category, page_str = callback.data.split(":")
    item_id = int(item_id_str)
    page = max(0, int(page_str))
    user_id = callback.from_user.id
    lang = await db.get_lang(user_id)

    await db.delete_item(user_id, item_id)
    await callback.answer(t(lang, "deleted"))

    total = await db.count_items(user_id, category)
    total_pages = max(1, math.ceil(total / config.page_size))
    page = min(page, total_pages - 1)
    offset = page * config.page_size
    items = await db.list_items(user_id, category, config.page_size, offset)

    header = t(lang, "cat_header", cat=t(lang, f"cat_{category}"), count=total)
    kb = category_kb(lang, category, items, page, total_pages)

    if callback.message.photo:
        await callback.message.delete()
        await callback.message.answer(header, reply_markup=kb)
    else:
        await callback.message.edit_text(header, reply_markup=kb)

import re
from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from db import Database, VALID_CATEGORIES, VALID_STATUSES
from keyboards import cancel_kb, item_card_kb, status_select_kb
from states import AddItem, EditItem
from texts import render_card_text, t

router = Router()


@router.callback_query(F.data.startswith("add:"))
async def start_add_item(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    category = callback.data.split(":", 1)[1]
    if category not in VALID_CATEGORIES:
        await callback.answer()
        return

    lang = await db.get_lang(callback.from_user.id)
    await state.clear()
    await state.set_state(AddItem.title)
    await state.update_data(category=category)

    await callback.message.answer(
        t(lang, "ask_title"),
        reply_markup=cancel_kb(lang),
    )
    await callback.answer()


@router.callback_query(F.data == "cancel_fsm")
async def cancel_fsm(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    data = await state.get_data()
    category = data.get("category")
    await state.clear()
    lang = await db.get_lang(callback.from_user.id)

    await callback.message.edit_text(t(lang, "btn_cancel"))
    if category:
        from keyboards import category_kb
        from config import Config
        import math

        total = await db.count_items(callback.from_user.id, category)
        items = await db.list_items(callback.from_user.id, category, 5, 0)
        total_pages = max(1, math.ceil(total / 5))
        await callback.message.answer(
            t(lang, "cat_header", cat=t(lang, f"cat_{category}"), count=total),
            reply_markup=category_kb(lang, category, items, 0, total_pages),
        )
    await callback.answer()


# --- Add flow: 1. Title ---
@router.message(AddItem.title)
async def add_title(message: Message, state: FSMContext, db: Database) -> None:
    lang = await db.get_lang(message.from_user.id)
    title = (message.text or "").strip()
    if not (1 <= len(title) <= 32):
        await message.answer(t(lang, "err_title"), reply_markup=cancel_kb(lang))
        return

    await state.update_data(title=title)
    await state.set_state(AddItem.photo)
    await message.answer(t(lang, "ask_photo"), reply_markup=cancel_kb(lang))


# --- Add flow: 2. Photo ---
@router.message(AddItem.photo, F.photo)
async def add_photo(message: Message, state: FSMContext, db: Database) -> None:
    lang = await db.get_lang(message.from_user.id)
    photo_file_id = message.photo[-1].file_id

    await state.update_data(photo_file_id=photo_file_id)
    await state.set_state(AddItem.status)
    await message.answer(t(lang, "ask_status"), reply_markup=status_select_kb(lang, mode="add"))


@router.message(AddItem.photo)
async def add_photo_invalid(message: Message, db: Database) -> None:
    lang = await db.get_lang(message.from_user.id)
    await message.answer(t(lang, "err_photo"), reply_markup=cancel_kb(lang))


# --- Add flow: 3. Status ---
@router.callback_query(AddItem.status, F.data.startswith("add_status:"))
async def add_status(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    status = callback.data.split(":", 1)[1]
    if status not in VALID_STATUSES:
        await callback.answer()
        return

    lang = await db.get_lang(callback.from_user.id)
    await state.update_data(status=status)
    await state.set_state(AddItem.season)
    await callback.message.edit_text(t(lang, "ask_season"), reply_markup=cancel_kb(lang))
    await callback.answer()


# --- Add flow: 4. Season (digits only, supports 10+) ---
@router.message(AddItem.season)
async def add_season(message: Message, state: FSMContext, db: Database) -> None:
    lang = await db.get_lang(message.from_user.id)
    raw = (message.text or "").strip()
    if not re.fullmatch(r"\d+", raw):
        await message.answer(t(lang, "err_season"), reply_markup=cancel_kb(lang))
        return

    await state.update_data(season=int(raw))
    await state.set_state(AddItem.info)
    await message.answer(t(lang, "ask_info"), reply_markup=cancel_kb(lang))


# --- Add flow: 5. Info + Save ---
@router.message(AddItem.info)
async def add_info(message: Message, state: FSMContext, db: Database) -> None:
    user_id = message.from_user.id
    lang = await db.get_lang(user_id)
    data = await state.get_data()

    info = (message.text or "").strip()
    item_id = await db.add_item(
        user_id=user_id,
        category=data["category"],
        title=data["title"],
        photo_file_id=data["photo_file_id"],
        status=data["status"],
        season=data["season"],
        info=info,
    )
    await state.clear()

    item = await db.get_item(user_id, item_id)
    await message.answer_photo(
        photo=item["photo_file_id"],
        caption=render_card_text(item, lang),
        reply_markup=item_card_kb(lang, item["id"], item["category"], page=0),
    )


# --- Edit flow ---
@router.callback_query(F.data.startswith("edit_field:"))
async def edit_field_start(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    _, item_id_str, field = callback.data.split(":")
    item_id = int(item_id_str)
    user_id = callback.from_user.id
    lang = await db.get_lang(user_id)

    item = await db.get_item(user_id, item_id)
    if not item:
        await callback.answer(t(lang, "not_found"), show_alert=True)
        return

    await state.clear()
    await state.update_data(edit_item_id=item_id)

    if field == "status":
        kb = status_select_kb(lang, mode="edit", item_id=item_id)
        if callback.message.photo:
            await callback.message.edit_caption(caption=t(lang, "ask_status"), reply_markup=kb)
        else:
            await callback.message.edit_text(t(lang, "ask_status"), reply_markup=kb)
    elif field == "title":
        await state.set_state(EditItem.title)
        await callback.message.answer(t(lang, "ask_title"), reply_markup=cancel_kb(lang))
    elif field == "season":
        await state.set_state(EditItem.season)
        await callback.message.answer(t(lang, "ask_season"), reply_markup=cancel_kb(lang))
    elif field == "info":
        await state.set_state(EditItem.info)
        await callback.message.answer(t(lang, "ask_info"), reply_markup=cancel_kb(lang))

    await callback.answer()


@router.callback_query(F.data.startswith("set_status:"))
async def edit_status_save(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    _, item_id_str, status = callback.data.split(":")
    if status not in VALID_STATUSES:
        await callback.answer()
        return

    item_id = int(item_id_str)
    user_id = callback.from_user.id
    lang = await db.get_lang(user_id)

    await db.update_item_field(user_id, item_id, "status", status)
    await state.clear()

    item = await db.get_item(user_id, item_id)
    if not item:
        await callback.answer(t(lang, "not_found"), show_alert=True)
        return

    caption = render_card_text(item, lang)
    kb = item_card_kb(lang, item["id"], item["category"], page=0)
    if callback.message.photo:
        await callback.message.edit_caption(caption=caption, reply_markup=kb)
    else:
        await callback.message.edit_text(caption, reply_markup=kb)
    await callback.answer()


@router.message(EditItem.title)
async def edit_title_save(message: Message, state: FSMContext, db: Database) -> None:
    user_id = message.from_user.id
    lang = await db.get_lang(user_id)
    title = (message.text or "").strip()
    if not (1 <= len(title) <= 32):
        await message.answer(t(lang, "err_title"), reply_markup=cancel_kb(lang))
        return

    data = await state.get_data()
    item_id = data["edit_item_id"]
    await db.update_item_field(user_id, item_id, "title", title)
    await state.clear()

    item = await db.get_item(user_id, item_id)
    await message.answer_photo(
        photo=item["photo_file_id"],
        caption=render_card_text(item, lang),
        reply_markup=item_card_kb(lang, item["id"], item["category"], page=0),
    )


@router.message(EditItem.season)
async def edit_season_save(message: Message, state: FSMContext, db: Database) -> None:
    user_id = message.from_user.id
    lang = await db.get_lang(user_id)
    raw = (message.text or "").strip()
    if not re.fullmatch(r"\d+", raw):
        await message.answer(t(lang, "err_season"), reply_markup=cancel_kb(lang))
        return

    data = await state.get_data()
    item_id = data["edit_item_id"]
    await db.update_item_field(user_id, item_id, "season", int(raw))
    await state.clear()

    item = await db.get_item(user_id, item_id)
    await message.answer_photo(
        photo=item["photo_file_id"],
        caption=render_card_text(item, lang),
        reply_markup=item_card_kb(lang, item["id"], item["category"], page=0),
    )


@router.message(EditItem.info)
async def edit_info_save(message: Message, state: FSMContext, db: Database) -> None:
    user_id = message.from_user.id
    lang = await db.get_lang(user_id)
    info = (message.text or "").strip()

    data = await state.get_data()
    item_id = data["edit_item_id"]
    await db.update_item_field(user_id, item_id, "info", info)
    await state.clear()

    item = await db.get_item(user_id, item_id)
    await message.answer_photo(
        photo=item["photo_file_id"],
        caption=render_card_text(item, lang),
        reply_markup=item_card_kb(lang, item["id"], item["category"], page=0),
    )

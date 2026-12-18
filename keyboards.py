from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from db import VALID_CATEGORIES
from texts import t


def lang_select_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="EN", callback_data="lang:en"),
                InlineKeyboardButton(text="RU", callback_data="lang:ru"),
            ]
        ]
    )


def main_menu_kb(lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for cat in VALID_CATEGORIES:
        builder.button(
            text=t(lang, f"cat_{cat}"),
            callback_data=f"cat:{cat}:0",
        )
    builder.adjust(2, 2)
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_lang"), callback_data="lang_menu")
    )
    return builder.as_markup()


def category_kb(
    lang: str,
    category: str,
    items: list,
    page: int,
    total_pages: int,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.row(
        InlineKeyboardButton(
            text=t(lang, "btn_add"),
            callback_data=f"add:{category}",
        )
    )

    for item in items:
        builder.row(
            InlineKeyboardButton(
                text=item["title"][:32],
                callback_data=f"item:{item['id']}:{page}",
            )
        )

    if total_pages > 1:
        prev_page = max(0, page - 1)
        next_page = min(total_pages - 1, page + 1)
        builder.row(
            InlineKeyboardButton(
                text="◀️", callback_data=f"cat:{category}:{prev_page}"
            ),
            InlineKeyboardButton(
                text=f"{page + 1}/{total_pages}", callback_data="noop"
            ),
            InlineKeyboardButton(
                text="▶️", callback_data=f"cat:{category}:{next_page}"
            ),
        )

    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_back"), callback_data="menu")
    )
    return builder.as_markup()


def status_select_kb(
    lang: str, mode: str = "add", item_id: int | None = None
) -> InlineKeyboardMarkup:
    prefix = (
        f"set_status:{item_id}"
        if mode == "edit" and item_id is not None
        else "add_status"
    )
    rows = [
        [
            InlineKeyboardButton(
                text=t(lang, "status_planned"), callback_data=f"{prefix}:planned"
            ),
            InlineKeyboardButton(
                text=t(lang, "status_watching"), callback_data=f"{prefix}:watching"
            ),
            InlineKeyboardButton(
                text=t(lang, "status_viewed"), callback_data=f"{prefix}:viewed"
            ),
        ]
    ]
    if mode == "edit" and item_id is not None:
        rows.append(
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_back"), callback_data=f"edit_menu:{item_id}"
                )
            ]
        )
    else:
        rows.append(
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_cancel"), callback_data="cancel_fsm"
                )
            ]
        )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def cancel_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_cancel"), callback_data="cancel_fsm"
                )
            ]
        ]
    )


def item_card_kb(
    lang: str, item_id: int, category: str, page: int = 0
) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_edit"), callback_data=f"edit_menu:{item_id}"
                ),
                InlineKeyboardButton(
                    text=t(lang, "btn_delete"),
                    callback_data=f"del:{item_id}:{category}:{page}",
                ),
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_back"), callback_data=f"cat:{category}:{page}"
                ),
            ],
        ]
    )


def edit_menu_kb(
    lang: str, item_id: int, category: str, page: int = 0
) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_name"),
                    callback_data=f"edit_field:{item_id}:title",
                ),
                InlineKeyboardButton(
                    text=t(lang, "btn_status"),
                    callback_data=f"edit_field:{item_id}:status",
                ),
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_season"),
                    callback_data=f"edit_field:{item_id}:season",
                ),
                InlineKeyboardButton(
                    text=t(lang, "btn_info"),
                    callback_data=f"edit_field:{item_id}:info",
                ),
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_back"), callback_data=f"item:{item_id}:{page}"
                ),
            ],
        ]
    )

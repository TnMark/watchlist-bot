TEXTS: dict[str, dict[str, str]] = {
    "en": {
        "choose_lang": "Choose language / Выберите язык",
        "main_menu": "Personal watchlist. Select a category:",
        "cat_header": "Category: {cat} • Saved: {count}",
        "btn_add": "+ Add",
        "btn_back": "⬅️ Back",
        "btn_edit": "EDIT",
        "btn_delete": "Delete",
        "btn_lang": "EN / RU",
        "btn_name": "NAME",
        "btn_status": "STATUS",
        "btn_season": "SEASON",
        "btn_info": "INFO",
        "status_planned": "Planned",
        "status_watching": "Watching",
        "status_viewed": "Viewed",
        "cat_anime": "ANIME",
        "cat_film": "FILM",
        "cat_multfilm": "MULTFILM",
        "cat_dorama": "DORAMA",
        "ask_title": "Send title (max 32 chars — Telegram button limit; use a short name if needed).",
        "err_title": "Error: 1–32 characters only. Try again.",
        "ask_photo": "Send the poster/cover photo for this title.",
        "err_photo": "Error: send a photo, not text.",
        "ask_status": "Select status:",
        "ask_season": "Send SEASON (digits only, e.g. 1, 2, 10).",
        "err_season": "Error: digits only (no letters or symbols). Try again.",
        "ask_info": "Send INFO / note (saved with #).",
        "edit_menu": "What do you want to edit?",
        "btn_cancel": "Cancel",
        "deleted": "Deleted.",
        "not_found": "Item not found.",
    },
    "ru": {
        "choose_lang": "Choose language / Выберите язык",
        "main_menu": "Личный список. Выбери категорию:",
        "cat_header": "Категория: {cat} • Сохранено: {count}",
        "btn_add": "+ Добавить",
        "btn_back": "⬅️ Назад",
        "btn_edit": "РЕДАКТ.",
        "btn_delete": "Удалить",
        "btn_lang": "EN / RU",
        "btn_name": "НАЗВАНИЕ",
        "btn_status": "СТАТУС",
        "btn_season": "СЕЗОН",
        "btn_info": "ИНФО",
        "status_planned": "В планах",
        "status_watching": "Смотрю",
        "status_viewed": "Просмотрено",
        "cat_anime": "ANIME",
        "cat_film": "FILM",
        "cat_multfilm": "MULTFILM",
        "cat_dorama": "DORAMA",
        "ask_title": "Отправь название (макс. 32 символа — лимит кнопки Telegram; можно сокращённо).",
        "err_title": "Ошибка: только 1–32 символа. Попробуй ещё раз.",
        "ask_photo": "Отправь постер/обложку для этого тайтла (как фото).",
        "err_photo": "Ошибка: отправь именно фото, а не текст.",
        "ask_status": "Выбери статус:",
        "ask_season": "Отправь СЕЗОН (только цифры, например 1, 2, 10).",
        "err_season": "Ошибка: только цифры (без букв и символов). Попробуй ещё раз.",
        "ask_info": "Отправь ИНФО / заметку (сохранится с #).",
        "edit_menu": "Что хочешь изменить?",
        "btn_cancel": "Отмена",
        "deleted": "Удалено.",
        "not_found": "Тайтл не найден.",
    },
}


def t(lang: str, key: str, **kwargs) -> str:
    bucket = TEXTS.get(lang, TEXTS["en"])
    raw = bucket.get(key, TEXTS["en"].get(key, key))
    return raw.format(**kwargs) if kwargs else raw


def render_card_text(item, lang: str) -> str:
    status_label = t(lang, f"status_{item['status']}")
    info = (item["info"] or "").strip()
    info_line = info if info.startswith("#") else f"#{info}" if info else "#"
    return (
        f"- {item['title']}\n"
        f"- STATUS: {status_label}\n"
        f"- SEASON: {item['season']}\n"
        f"- {info_line}"
    )

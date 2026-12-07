import asyncio
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import bot  # noqa: E402
from aiogram.exceptions import TelegramAPIError  # noqa: E402
from aiogram.methods import SendMessage  # noqa: E402

TELEGRAM_LIMIT = 4096


def _text_chunks():
    return [bot.INFO_TEXT, bot.SERVICES_TEXT, bot.SCHEDULE_TEXT, bot.BOOKING_STEP1, bot.BOOKING_STEP2, bot.WELCOME_CAPTION]


def test_split_message_keeps_short_text_whole():
    assert bot.split_message("one\n\ntwo") == ["one\n\ntwo"]


def test_split_message_packs_paragraphs_under_limit():
    text = "\n\n".join(["a" * 100] * 10)
    chunks = bot.split_message(text, limit=250)
    assert all(len(c) <= 250 for c in chunks)
    for block in text.split("\n\n"):
        assert any(block in c for c in chunks)


def test_split_message_breaks_oversized_paragraph_by_lines():
    text = "\n".join(["line" * 20] * 30)  # one paragraph, ~2400 chars, no blank lines
    chunks = bot.split_message(text, limit=500)
    assert all(len(c) <= 500 for c in chunks)
    got = {line for c in chunks for line in c.split("\n")}
    assert got == set(text.split("\n"))


def test_split_message_hard_cuts_single_overlong_line():
    chunks = bot.split_message("x" * 1000, limit=300)
    assert all(len(c) <= 300 for c in chunks)
    assert "".join(chunks) == "x" * 1000


def test_all_static_texts_fit_telegram_limit_after_split():
    for text in _text_chunks():
        for chunk in bot.split_message(text):
            assert len(chunk) <= TELEGRAM_LIMIT


def test_consent_messages_fit_telegram_limit():
    assert bot.CONSENT_MESSAGES
    assert all(len(m) <= TELEGRAM_LIMIT for m in bot.CONSENT_MESSAGES)


def test_every_format_button_has_a_format_label():
    callbacks = [
        btn.callback_data
        for row in bot.format_menu().inline_keyboard
        for btn in row
        if btn.callback_data and btn.callback_data.startswith("fmt:")
    ]
    assert callbacks
    for cb in callbacks:
        assert cb.split(":", 1)[1] in bot.FORMATS


def _message(text, full_name, username=None, user_id=42):
    message = MagicMock()
    message.text = text
    message.from_user.full_name = full_name
    message.from_user.username = username
    message.from_user.id = user_id
    message.answer = AsyncMock()
    return message


def test_booking_escapes_user_input_for_admin():
    message = _message("<script>x</script>", "<b>Eve</b>", username="ev&il")
    state = MagicMock()
    state.get_data = AsyncMock(return_value={"format": bot.FORMATS["consultation"]})
    state.clear = AsyncMock()
    bot_mock = MagicMock()
    bot_mock.send_message = AsyncMock()

    asyncio.run(bot.booking_details(message, state, bot_mock))

    sent_text = bot_mock.send_message.await_args.args[1]
    assert "&lt;b&gt;Eve&lt;/b&gt;" in sent_text
    assert "&lt;script&gt;x&lt;/script&gt;" in sent_text
    assert "@ev&amp;il" in sent_text
    assert "<script>" not in sent_text
    state.clear.assert_awaited_once()


def test_booking_keeps_state_when_admin_delivery_fails():
    message = _message("hello", "Ann")
    state = MagicMock()
    state.get_data = AsyncMock(return_value={})
    state.clear = AsyncMock()
    bot_mock = MagicMock()
    bot_mock.send_message = AsyncMock(side_effect=TelegramAPIError(method=SendMessage(chat_id=1, text="x"), message="boom"))

    asyncio.run(bot.booking_details(message, state, bot_mock))

    state.clear.assert_not_awaited()
    message.answer.assert_awaited_once_with(bot.BOOKING_ERROR)

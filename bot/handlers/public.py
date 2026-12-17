# Users no longer post through the bot: every non-admin message gets a pointer to the app and the site.
from aiogram import Router
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

router = Router()

TEXT = (
    "👋 Здравствуйте!\n\n"
    "Объявления теперь подаются и смотрятся в приложении <b>ТезТап</b> или на сайте kabarman.kg — "
    "быстро и бесплатно."
)
KB = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="📱 Google Play", url="https://play.google.com/store/apps/details?id=kg.kabarman.app")],
    [InlineKeyboardButton(text="🍏 App Store", url="https://apps.apple.com/app/id6825905365")],
    [InlineKeyboardButton(text="🌐 kabarman.kg", url="https://kabarman.kg")],
])


@router.message()
async def any_message(msg: Message):
    await msg.answer(TEXT, reply_markup=KB, disable_web_page_preview=True)


@router.callback_query()
async def any_callback(cb: CallbackQuery):
    await cb.answer()
    await cb.message.answer(TEXT, reply_markup=KB, disable_web_page_preview=True)

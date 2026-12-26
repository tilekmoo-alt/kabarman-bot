# Sign in to the ТезТап app. The app opens t.me/<bot>?start=login_<id>, the person shares their number,
# the bot sends a code, the code is typed in the app. The rest is in kabarman-web, backend/src/routes/auth.js
import hashlib
import re
import secrets

from aiogram import Router, F
from aiogram.filters import CommandObject, CommandStart
from aiogram.types import KeyboardButton, Message, ReplyKeyboardMarkup, ReplyKeyboardRemove

from db.queries import find_login_request, open_login_request, save_login_code

router = Router()
router.message.filter(F.chat.type == "private")

SHARE_KB = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="📱 Поделиться номером", request_contact=True)]],
    resize_keyboard=True, one_time_keyboard=True,
)


def canonical_phone(phone: str) -> str:
    """Full number, digits only. The same rule as canonicalPhone in kabarman-web."""
    digits = re.sub(r"^00", "", re.sub(r"\D", "", phone or ""))
    if re.fullmatch(r"0\d{9}", digits):
        return "996" + digits[1:]
    if re.fullmatch(r"\d{9}", digits):
        return "996" + digits
    if re.fullmatch(r"8\d{10}", digits):
        return "7" + digits[1:]
    return digits


@router.message(CommandStart(deep_link=True, magic=F.args.regexp(r"^login_[\w-]{10,50}$")))
async def login_start(msg: Message, command: CommandObject):
    if not await open_login_request(command.args.removeprefix("login_"), msg.from_user.id):
        await msg.answer("Ссылка для входа устарела. Вернитесь в приложение ТезТап и нажмите «Telegram» ещё раз.")
        return
    await msg.answer(
        "Вход в приложение <b>ТезТап</b>\n\n"
        "Нажмите кнопку <b>«Поделиться номером»</b> внизу, и я пришлю код для входа.\n\n"
        "Если вы не входили в ТезТап, ничего не нажимайте.",
        reply_markup=SHARE_KB,
    )


async def has_login_request(msg: Message):
    request_id = await find_login_request(msg.from_user.id)
    return {"request_id": request_id} if request_id else False


@router.message(F.contact, has_login_request)
async def login_contact(msg: Message, request_id: str):
    # A forwarded contact card can hold anyone's number, only the person's own one is accepted
    if msg.contact.user_id != msg.from_user.id:
        await msg.answer("Нужен именно ваш номер. Нажмите кнопку «Поделиться номером» внизу.", reply_markup=SHARE_KB)
        return
    code = f"{secrets.randbelow(1_000_000):06d}"
    code_hash = hashlib.sha256(f"{request_id}:{code}".encode()).hexdigest()
    await save_login_code(request_id, canonical_phone(msg.contact.phone_number), msg.from_user.full_name, code_hash)
    await msg.answer(
        f"Ваш код: <code>{code}</code>\n\n"
        "Введите его в приложении ТезТап. Код действует 10 минут.\n"
        "Никому его не сообщайте, даже сотрудникам ТезТап.",
        reply_markup=ReplyKeyboardRemove(),
    )

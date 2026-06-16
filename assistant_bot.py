"""
로컬 Ollama(Gemma 4) + 텔레그램 개인비서 봇
- Mac / Windows 공통으로 동작합니다.
- 토큰은 환경변수 TELEGRAM_TOKEN 으로 넣는 것을 권장합니다(코드에 직접 박지 않기).

[준비]
  pip install python-telegram-bot ollama

[실행 전 토큰 설정]
  Mac / Linux / Git Bash:   export TELEGRAM_TOKEN="봇토큰"
  Windows PowerShell:       $env:TELEGRAM_TOKEN="봇토큰"

[실행]
  python assistant_bot.py        (Windows / venv 활성화된 Mac)
  python3 assistant_bot.py       (Mac에서 python이 3.9를 가리킬 때)
"""

import asyncio
import logging
import os

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    ContextTypes,
    CommandHandler,
    MessageHandler,
    filters,
)
from ollama import AsyncClient

# ── 설정 ─────────────────────────────────────────────
# 환경변수가 있으면 그 값을, 없으면 아래 기본값을 사용합니다.
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "여기에_봇_토큰_붙여넣기")
MODEL = os.environ.get("OLLAMA_MODEL", "gemma4:e2b-it-qat")
OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434")

SYSTEM_PROMPT = (
    "너는 사용자의 한국어 개인 비서야. "
    "답변은 간결하고 정확하게, 친근한 말투로 해."
)

MAX_TURNS = 10          # 기억할 대화 턴 수(질문+답변 쌍)
REQUEST_TIMEOUT = 300   # 모델 응답 대기 최대 초
RETRIES = 2             # 일시적 오류(EOF/콜드스타트) 대비 추가 재시도 횟수
# ─────────────────────────────────────────────────────

logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
log = logging.getLogger("assistant-bot")

ollama = AsyncClient(host=OLLAMA_HOST, timeout=REQUEST_TIMEOUT)
histories = {}  # chat_id -> 메시지 기록


def _new_history():
    return [{"role": "system", "content": SYSTEM_PROMPT}]


async def ask_model(messages):
    """Ollama에 요청. 일시적 오류는 몇 번 재시도한다."""
    last_err = None
    for attempt in range(1, RETRIES + 2):
        try:
            resp = await ollama.chat(model=MODEL, messages=messages)
            return resp["message"]["content"]
        except Exception as e:  # noqa: BLE001
            last_err = e
            log.warning("모델 요청 실패 (시도 %d): %s", attempt, e)
            await asyncio.sleep(1.5 * attempt)
    raise last_err


async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    histories[update.effective_chat.id] = _new_history()
    await update.message.reply_text(
        "안녕하세요! 무엇을 도와드릴까요?\n"
        "/reset 으로 대화를 초기화할 수 있어요."
    )


async def reset(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    histories[update.effective_chat.id] = _new_history()
    await update.message.reply_text("대화를 초기화했어요.")


async def chat(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_text = update.message.text

    msgs = histories.setdefault(chat_id, _new_history())
    msgs.append({"role": "user", "content": user_text})

    await ctx.bot.send_chat_action(chat_id=chat_id, action="typing")

    try:
        answer = await ask_model(msgs)
    except Exception as e:  # noqa: BLE001
        log.error("최종 실패: %s", e)
        msgs.pop()  # 실패한 user 메시지는 기록에서 빼서 다음에 영향 안 주게
        await update.message.reply_text(
            "⚠️ 답변 생성에 실패했어요. "
            "Ollama가 켜져 있는지 확인하고 다시 보내주세요."
        )
        return

    msgs.append({"role": "assistant", "content": answer})

    # 기록이 너무 길어지면 오래된 것을 잘라낸다(system 프롬프트는 유지).
    limit = 1 + MAX_TURNS * 2
    if len(msgs) > limit:
        histories[chat_id] = [msgs[0]] + msgs[-(MAX_TURNS * 2):]

    # 텔레그램 한 메시지 길이 제한(4096자) 대비 분할 전송.
    for i in range(0, len(answer), 4000):
        await update.message.reply_text(answer[i : i + 4000])


async def on_error(update, ctx: ContextTypes.DEFAULT_TYPE):
    log.error("처리되지 않은 예외", exc_info=ctx.error)


def main():
    if "여기에" in TELEGRAM_TOKEN:
        raise SystemExit(
            "토큰이 설정되지 않았습니다. 환경변수 TELEGRAM_TOKEN 을 설정하거나 "
            "코드 상단의 TELEGRAM_TOKEN 값을 채워주세요."
        )

    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("reset", reset))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
    app.add_error_handler(on_error)

    log.info("봇 시작 (모델=%s) — Ctrl+C 로 종료", MODEL)
    app.run_polling()


if __name__ == "__main__":
    main()

# gemma-bot

로컬 **Ollama(Gemma 4)** + 텔레그램 개인비서 봇. Mac / Windows / Linux 공통.

## 1. 봇 코드 내려받기 (wget)

```bash
wget https://raw.githubusercontent.com/bellu02kr05-jong/gemma-bot/main/assistant_bot.py
```

PowerShell(윈도우)에서는:

```powershell
curl.exe -L -o assistant_bot.py https://raw.githubusercontent.com/bellu02kr05-jong/gemma-bot/main/assistant_bot.py
```

## 2. 준비물 설치

```bash
pip install python-telegram-bot ollama
```

Ollama(로컬 AI 엔진)가 깔려 있어야 합니다 → https://ollama.com/download
설치 후 모델 한 번 받기:

```bash
ollama pull gemma4:e2b-it-qat
```

## 3. 봇 토큰 설정

텔레그램 **@BotFather** 에서 `/newbot` 으로 만든 토큰을 환경변수로 넣습니다.

- Mac / Linux / Git Bash: `export TELEGRAM_TOKEN="봇토큰"`
- Windows PowerShell: `$env:TELEGRAM_TOKEN="봇토큰"`

## 4. 실행

```bash
python assistant_bot.py     # 윈도우 / venv 활성화된 Mac
python3 assistant_bot.py    # Mac에서 python이 3.9를 가리킬 때
```

텔레그램에서 내 봇에 `/start` → 아무거나 질문하면 AI가 답합니다. `/reset` 으로 대화 초기화.

## 환경변수

| 변수 | 기본값 | 설명 |
|---|---|---|
| `TELEGRAM_TOKEN` | (필수) | BotFather 봇 토큰 |
| `OLLAMA_MODEL` | `gemma4:e2b-it-qat` | 사용할 모델 태그 |
| `OLLAMA_HOST` | `http://127.0.0.1:11434` | Ollama 주소 |

> 참고: 그래픽카드 없으면 가벼운 `e2b` 모델 권장. NVIDIA GPU 있으면 `OLLAMA_MODEL=gemma4:e4b-it-qat` 로 더 똑똑하게.

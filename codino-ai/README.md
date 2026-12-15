# Codino AI API

بک‌اند مستقل دستیار آموزشی **Codino**؛ یک سرویس کوچک و تمیز که به هر مدل سازگار با OpenAI وصل می‌شود و پاسخ فارسی، مرحله‌به‌مرحله و امن برای دانشجوها می‌دهد.

این سرویس از بک‌اند اصلی Codino (Flask) جدا است و فقط مسئولیت هوش مصنوعی را دارد. کلید مدل هرگز داخل سایت یا مرورگر قرار نمی‌گیرد.

## چرا جدا؟

- **امنیت:** کلید API فقط روی سرور است.
- **استقلال:** می‌توانی مدل را عوض کنی بدون اینکه به سایت دست بزنی.
- **استقرار آسان:** یک Dockerfile و تنظیمات آماده برای Render / Railway / Fly / VPS.
- **قابل توسعه:** لایه‌ی Provider جدا است؛ افزودن مدل یا سرویس جدید یعنی یک کلاس جدید.

## امکانات

- سازگار با هر سرویس **OpenAI-compatible** (OpenAI، OpenRouter، Groq، Together، Ollama، vLLM و…)
- چهار حالت پاسخ: `chat`، `hint` (راهنمایی بدون لو دادن جواب)، `review` (مرور کد) و `debug`
- پرامپت فارسی مخصوص آموزش برنامه‌نویسی و عروسک راهنمای Codino
- محدودیت نرخ درخواست، محدودیت طول پیام و محافظت اختیاری با توکن
- CORS قابل تنظیم برای سایت استاتیک، GitHub Pages یا اجرای محلی
- مستندات خودکار OpenAPI روی `/docs`
- تست‌های خودکار و GitHub Actions

## ساختار

```
codino-ai/
  app/
    main.py                    ساخت اپ FastAPI و روت‌ها
    config.py                  تنظیمات از متغیرهای محیطی
    prompts.py                 پرامپت فارسی و حالت‌های پاسخ
    schemas.py                 مدل‌های ورودی/خروجی
    rate_limit.py              محدودیت نرخ در حافظه
    providers/
      base.py                  قرارداد Provider
      openai_compatible.py     اتصال به مدل‌های سازگار با OpenAI
  examples/
    chat-demo.html             صفحه‌ی آزمایش سریع
    ai-client.js               کلاینت سبک برای اتصال سایت Codino
  tests/                       تست‌های API، Provider و محدودیت نرخ
  .github/workflows/ci.yml     اجرای خودکار تست‌ها در GitHub
  .env.example
  run.bat                      اجرای سریع روی ویندوز
  Dockerfile
  render.yaml
  LICENSE
```

## اجرای محلی

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

فایل `.env` را باز کن و مقدارها را بگذار:

```env
CODINO_AI_BASE_URL=https://api.openai.com/v1
CODINO_AI_API_KEY=sk-...
CODINO_AI_MODEL=gpt-4o-mini
```

بعد اجرا کن:

```powershell
uvicorn app.main:app --reload --port 8000
```

- سلامت سرویس: <http://127.0.0.1:8000/health>
- مستندات تعاملی: <http://127.0.0.1:8000/docs>
- صفحه‌ی آزمایش: `examples/chat-demo.html` را باز کن.

روی ویندوز می‌توانی فقط `run.bat` را اجرا کنی؛ محیط مجازی می‌سازد، وابستگی‌ها را نصب می‌کند و سرور را بالا می‌آورد.

روی لینوکس/مک:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

## تنظیمات

| متغیر | پیش‌فرض | توضیح |
|---|---|---|
| `CODINO_AI_BASE_URL` | `https://api.openai.com/v1` | آدرس سرویس سازگار با OpenAI |
| `CODINO_AI_API_KEY` | خالی | کلید سرویس؛ خالی یعنی AI خاموش |
| `CODINO_AI_MODEL` | خالی | نام مدل؛ خالی یعنی AI خاموش |
| `CODINO_AI_TIMEOUT` | `60` | مهلت درخواست به مدل (ثانیه) |
| `CODINO_AI_MAX_TOKENS` | `800` | سقف توکن پاسخ |
| `CODINO_AI_TEMPERATURE` | `0.4` | خلاقیت پاسخ |
| `CODINO_CORS_ORIGINS` | `http://127.0.0.1:5000,http://localhost:5000,null` | مبدأهای مجاز؛ با کاما جدا شوند |
| `CODINO_CLIENT_TOKEN` | خالی | اگر پر شود، هدر `X-Codino-Token` الزامی است |
| `CODINO_RATE_LIMIT_REQUESTS` | `30` | تعداد درخواست مجاز در هر پنجره |
| `CODINO_RATE_LIMIT_WINDOW` | `60` | طول پنجره به ثانیه |
| `CODINO_TRUST_PROXY` | `false` | استفاده از `X-Forwarded-For` برای IP کاربر (پشت Render/Railway/Nginx) |
| `CODINO_LOG_LEVEL` | `INFO` | سطح لاگ |

> `null` در CORS برای باز کردن سایت از روی `file://` لازم است. اگر نسخه‌ی سایت روی GitHub Pages است، دامنه‌ی آن را هم اضافه کن؛ مثلاً `https://username.github.io`.

### سرویس‌های دیگر

- **OpenRouter:** `CODINO_AI_BASE_URL=https://openrouter.ai/api/v1` و مدل مثل `openai/gpt-4o-mini`
- **Groq:** `CODINO_AI_BASE_URL=https://api.groq.com/openai/v1`
- **Ollama (محلی):** `CODINO_AI_BASE_URL=http://127.0.0.1:11434/v1` و `CODINO_AI_API_KEY=ollama`
- **vLLM / LM Studio:** آدرس محلی خودشان را بگذار.

## API

### `GET /health`

```json
{
  "status": "ok",
  "ai_enabled": true,
  "provider": "openai-compatible",
  "model": "gpt-4o-mini"
}
```

### `POST /v1/chat`

```json
{
  "messages": [
    { "role": "user", "content": "این کد چرا جواب نمی‌دهد؟" }
  ],
  "mode": "debug",
  "context": {
    "page": "problem",
    "problem_title": "جمع سه عدد",
    "chapter_title": "ورودی و خروجی",
    "problem_statement": "سه عدد بگیر و مجموعشان را چاپ کن.",
    "language": "python",
    "code": "a = input()\nprint(a + b)",
    "verdict": "NameError: name 'b' is not defined"
  }
}
```

پاسخ:

```json
{
  "reply": "سلام! متغیر b قبل از استفاده تعریف نشده است...",
  "model": "gpt-4o-mini",
  "mode": "debug",
  "usage": { "prompt_tokens": 180, "completion_tokens": 120, "total_tokens": 300 }
}
```

نمونه‌ی curl:

```bash
curl -X POST http://127.0.0.1:8000/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"تفاوت حلقه for و while چیست؟"}],"mode":"chat"}'
```

اگر `CODINO_CLIENT_TOKEN` تنظیم شده باشد:

```bash
-H "X-Codino-Token: your-token"
```

### حالت‌ها

- `chat` — گفت‌وگوی آزاد درباره‌ی برنامه‌نویسی
- `hint` — فقط راهنمایی، بدون راه‌حل کامل
- `review` — مرور کد و ایرادها
- `debug` — تحلیل خطا و مسیر رفع آن

## اتصال به سایت Codino

کلید را هرگز در فرانت‌اند نگذار. فقط آدرس سرویس را در سایت قرار بده. نمونه‌ی آماده در `examples/ai-client.js` است:

```js
import { createAiClient } from "./ai-client.js";

const ai = createAiClient({ baseUrl: "https://your-service.onrender.com" });

try {
  const reply = await ai.chat(
    [{ role: "user", content: "این کد چرا جواب نمی‌دهد؟" }],
    {
      mode: "debug",
      context: { page: "problem", language: "python", code: "a = input()\nprint(a + b)" },
    },
  );
  console.log(reply);
} catch (error) {
  // error.code یکی از کدهای ai_disabled / ai_timeout / ai_busy / rate_limited / network_error ...
  console.warn(error.message);
}
```

برای نسخه‌ی بدون سرور (پوشه‌ی `Codino`)، این درخواست فقط وقتی کار می‌کند که سرویس AI روی یک دامنه/پورت در دسترس باشد و مبدأ سایت در `CODINO_CORS_ORIGINS` مجاز شده باشد. اگر سرویس در دسترس نباشد، پیام مؤدبانه نشان بده؛ رابط را خراب نکن.

## گذاشتن روی GitHub

محتوای پوشه‌ی `codino-ai` ریشه‌ی یک مخزن مستقل است. فایل `.env` هرگز commit نمی‌شود (در `.gitignore` هست) و کلید فقط در تنظیمات سرویس میزبان وارد می‌شود:

```bash
cd codino-ai
git init -b main
git add .
git commit -m "feat: standalone Codino AI backend"
git remote add origin https://github.com/<username>/codino-ai.git
git push -u origin main
```

بعد از push، در GitHub وارد **Settings → Pages** شو و اگر می‌خواهی سایت استاتیک Codino را هم روی Pages بگذاری، پوشه‌ی `Codino` را در یک مخزن دیگر (یا شاخه‌ی `gh-pages`) قرار بده. یادت باشد دامنه‌ی Pages را به `CODINO_CORS_ORIGINS` اضافه کنی؛ مثلاً `https://<username>.github.io`.

## استقرار

### Docker

```bash
docker build -t codino-ai .
docker run --rm -p 8000:8000 --env-file .env codino-ai
```

### Render

1. مخزن را به GitHub push کن.
2. در Render یک **Web Service** از نوع Docker بساز.
3. متغیرهای `CODINO_AI_API_KEY`، `CODINO_AI_MODEL`، `CODINO_AI_BASE_URL` و `CODINO_CORS_ORIGINS` را وارد کن. در `render.yaml` مقدار `CODINO_TRUST_PROXY=true` هم تنظیم شده تا محدودیت نرخ بر اساس IP واقعی کاربر اعمال شود.
4. فایل `render.yaml` هم برای همین کار آماده است.

### Railway / Fly.io / VPS

Dockerfile را استفاده کن و پورت `8000` را expose کن. برای Fly:

```bash
fly launch
fly secrets set CODINO_AI_API_KEY=... CODINO_AI_MODEL=... CODINO_CORS_ORIGINS=...
fly deploy
```

> GitHub Pages فقط فایل‌های استاتیک را سرو می‌کند و نمی‌تواند این بک‌اند پایتونی را اجرا کند. سایت را روی GitHub Pages بگذار و AI را روی Render/Railway/Fly.

## امنیت

- کلید فقط در متغیر محیطی نگه داشته می‌شود و در پاسخ‌ها یا لاگ‌ها چاپ نمی‌شود.
- محدودیت نرخ پیش‌فرض ۳۰ درخواست در دقیقه برای هر کلاینت است. این محدودیت در حافظه است و برای چند پروسه/سرور باید به Redis/SQLite منتقل شود.
- با `CODINO_CLIENT_TOKEN` می‌توانی درخواست‌ها را به کلاینت خودت محدود کنی، اما این توکن در فرانت‌اند استاتیک قابل پنهان‌شدن نیست؛ برای محافظت جدی از احراز هویت واقعی استفاده کن.
- متن کاربر و کد او به‌عنوان «داده» به مدل داده می‌شود، نه دستور؛ با این حال خروجی مدل باید همیشه بازبینی شود.
- برای محیط عمومی، مبدأهای CORS را محدود و سقف مصرف سرویس مدل را تنظیم کن.

## تست

```bash
pip install -r requirements-dev.txt
ruff check app tests
pytest
```

## مجوز

MIT © 2026 نرگس عیدانی

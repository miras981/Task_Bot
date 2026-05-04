# 🤖 JARVIS — Telegram AI Ассистент

> Қазақша сөйлейтін жеке AI-көмекші | Google Calendar + OpenRouter

---

## 📋 Мүмкіндіктер

| Функция | Сипаттама |
|---------|-----------|
| 📅 Бүгінгі кесте | Google Calendar-дан бүгінгі іс-шаралар |
| 🗓️ Апталық кесте | 7 күнге жоспар + AI талдауы |
| 🧠 AI кеңес | OpenRouter арқылы кез-келген сұрақ |
| ✅ Жоспарлау | Кестеңізге негізделген ұсыныстар |
| 📊 Жиынтық | Өткен/алдағы аптаны талдау |
| 💬 Бос сөйлесу | Кез-келген хабарға AI жауабы |

---

## 🚀 Орнату (5 қадам)

### Қадам 1: Файлдарды дайындау

```bash
# Папканы жасау
mkdir jarvis_bot && cd jarvis_bot

# Python тәуелділіктерін орнату
pip install -r requirements.txt
```

### Қадам 2: Telegram Bot жасау

1. Telegram-да **@BotFather**-ға өтіңіз
2. `/newbot` жіберіңіз
3. Ботқа ат беріңіз: `JARVIS`
4. Username: `MyJarvisBot` (бірегей болуы керек)
5. **Токенді** көшіріп алыңыз — `1234567890:ABCdef...`

### Қадам 3: OpenRouter тіркелу (ТЕГІН)

1. **https://openrouter.ai/** сайтына өтіңіз
2. **Sign Up** — тегін тіркелу
3. **Settings → API Keys → Create Key**
4. Кілтті көшіріп алыңыз — `sk-or-v1-...`

> 💡 OpenRouter тегін квоталары:
> - Mistral 7B: тегін, жылдам
> - LLaMA 3.1 8B: тегін, жақсы
> - Gemma 2 9B: тегін, Google

### Қадам 4: Google Calendar API қосу

#### 4а. Google Cloud Console

1. **https://console.cloud.google.com/** өтіңіз
2. **New Project** → атын беріңіз
3. **APIs & Services → Enable APIs**
4. **Google Calendar API** іздеп, **Enable** басыңыз

#### 4б. OAuth Credentials жасау

1. **APIs & Services → Credentials**
2. **Create Credentials → OAuth Client ID**
3. Application type: **Desktop App**
4. **Download JSON** → `credentials.json` деп сақтаңыз
5. Файлды бот папкасына қойыңыз

#### 4в. OAuth Consent Screen

1. **OAuth consent screen** → **External**
2. App name: `JARVIS`
3. **Test users** → өзіңіздің email-ді қосыңыз

### Қадам 5: .env файлын толтыру

```bash
# .env.example-ді көшіру
cp .env.example .env

# Редактормен ашу
nano .env   # немесе notepad .env (Windows)
```

`.env` файлын толтырыңыз:

```env
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrSTUvwxYZ
OPENROUTER_API_KEY=sk-or-v1-xxxxxxxxxxxxxxxx
AI_MODEL=mistralai/mistral-7b-instruct:free
```

---

## ▶️ Іске қосу

```bash
python bot.py
```

**Бірінші іске қосқанда:**
- Браузер ашылады → Google аккаунтыңызбен кіріңіз
- Рұқсат беріңіз → `token.pickle` жасалады
- Кейінгі жолы браузер ашылмайды

---

## 📱 Пәрмендер

```
/start   — Сәлемдесу + мәзір
/today   — Бүгінгі кесте
/week    — Апталық кесте
/ask     — AI-ға сұрақ: /ask Бүгін не істеуім керек?
/plan    — Жоспарлауға ұсыныс
/summary — Аптаның жиынтығы
/help    — Пәрмендер тізімі
```

**Немесе:** кез-келген хабар жіберіңіз — JARVIS жауап береді!

---

## 📁 Файлдар құрылымы

```
jarvis_bot/
├── bot.py              ← Негізгі бот файлы
├── calendar_service.py ← Google Calendar
├── ai_service.py       ← OpenRouter AI
├── requirements.txt    ← Python тәуелділіктері
├── .env                ← Сіздің кілттеріңіз (жасырын!)
├── .env.example        ← Үлгі
├── credentials.json    ← Google OAuth (сіз жүктейсіз)
└── token.pickle        ← Авто-жасалады (жоймаңыз)
```

---

## 🔒 Қауіпсіздік

⚠️ **Маңызды:**
- `.env` файлын GitHub-қа жүктемеңіз
- `credentials.json` және `token.pickle` жеке файлдар
- `.gitignore`-ге қосыңыз:

```gitignore
.env
credentials.json
token.pickle
jarvis.log
```

---

## ❓ Жиі кездесетін қателер

| Қате | Шешім |
|------|-------|
| `TELEGRAM_BOT_TOKEN жоқ` | `.env` файлын тексеріңіз |
| `credentials.json табылмады` | Google Cloud-тан жүктеңіз |
| `Rate limit exceeded` | Бот автоматты басқа модельге өтеді |
| `token.pickle` қате | Файлды жойып, қайта іске қосыңыз |

---

## 💡 Кеңестер

- **Бесплатный лимит:** OpenRouter тегін модельдерінде күніне ~100-200 сұрақ
- **Жылдам жауап:** `mistral-7b` моделі ең жылдам
- **Жақсы жауап:** `llama-3.1-8b` сапалы жауап береді
- **Серверде іске қосу:** `nohup python bot.py &` немесе systemd service

---

*JARVIS — Сіздің ақылды көмекшіңіз 🤖*

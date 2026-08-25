# EX_WhatsApp_Chat
# 💜 EX_WhatsApp_Chat Talk — Setup Guide

## File Structure

```
Chat_doblu/
├── app.py              ← Main Streamlit UI + Router
├── auth.py             ← Firebase Authentication (Pyrebase4)
├── firebase.py         ← Firestore CRUD helpers (Admin SDK)
├── parser.py           ← WhatsApp chat parser + personality extractor
├── chatbot.py          ← Gemini AI bot engine
├── styles.css          ← Full custom dark gradient CSS
├── requirements.txt    ← Python dependencies
├── .env                ← Your secrets
└── serviceAccountKey.json  ← Firebase Admin SDK key (you add this)
```

---

## Step 1 — Install Dependencies

```powershell
cd "d:\Saransh\Project\Vibe code\New folder\Chat_doblu"
pip install -r requirements.txt
```

---

## Step 2 — Get Your Gemini API Key

1. Visit https://aistudio.google.com/app/apikey
2. Click **Create API Key** → Copy it

---

## Step 3 — Firebase Setup

### A) Create a Firebase Project
1. Go to https://console.firebase.google.com
2. **Add project** → name it → Create
3. **Build → Authentication → Get Started** → Enable **Email/Password**
4. **Build → Firestore Database → Create database** → Start in test mode

### B) Get the Web Config (for Pyrebase client auth)
1. **Project Settings** (gear icon) → **General**
2. Scroll to **Your apps** → click `</>` → Add Web app
3. Copy the `firebaseConfig` values

### C) Get the Service Account Key (Admin SDK)
1. **Project Settings → Service accounts**
2. Click **Generate new private key** → Download JSON
3. Rename to `serviceAccountKey.json`
4. Place it in the `Chat_doblu/` folder

---

## Step 4 — Configure `.env`

Copy `.env.example` to `.env` and fill in your values:

```env
GEMINI_API_KEY=AIzaSy...your_key_here

FIREBASE_API_KEY=AIzaSy...
FIREBASE_AUTH_DOMAIN=your-project.firebaseapp.com
FIREBASE_DATABASE_URL=https://your-project-default-rtdb.firebaseio.com
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_STORAGE_BUCKET=your-project.appspot.com
FIREBASE_MESSAGING_SENDER_ID=123456789
FIREBASE_APP_ID=1:123456789:web:abc123

FIREBASE_SERVICE_ACCOUNT_PATH=serviceAccountKey.json
```

---

## Step 5 — Run the App

```powershell
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

---

## How to Export a WhatsApp Chat

1. Open the chat → ⋮ → **More** → **Export chat** → **Without Media**
2. Send the `.txt` file to yourself
3. Upload it in the app's **Create Bot** page

---

## Firestore Security Rules (Production)

```javascript
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    match /users/{userId}/{document=**} {
      allow read, write: if request.auth != null && request.auth.uid == userId;
    }
  }
}
```

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `serviceAccountKey.json not found` | Download from Firebase → Project Settings → Service accounts |
| `GEMINI_API_KEY not set` | Add key to `.env` file |
| `INVALID_LOGIN_CREDENTIALS` | Enable Email/Password auth in Firebase Console |
| Chat not parsing | Make sure the `.txt` is a WhatsApp export |
| Quota exceeded | Gemini free tier hit — wait or upgrade |

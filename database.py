import os
import firebase_admin
from firebase_admin import credentials, firestore
from dotenv import load_dotenv

load_dotenv()

# Initialize Firebase Admin
def init_firebase():
    if not firebase_admin._apps:
        cred_path = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON_PATH")
        if cred_path and os.path.exists(cred_path):
            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred)
        else:
            print("Warning: Firebase Service Account path not found or invalid.")

init_firebase()

def get_db():
    if not firebase_admin._apps:
        return None
    return firestore.client()

def create_bot(user_id, bot_name, context_text):
    db = get_db()
    if not db: return None
    
    # Firestore doc size limit is 1MB, so we'll truncate context_text if it's too large
    # ~500k characters is safe
    max_chars = 500000
    if len(context_text) > max_chars:
        context_text = context_text[-max_chars:]

    bot_ref = db.collection('users').document(user_id).collection('bots').document()
    bot_ref.set({
        'bot_name': bot_name,
        'context_text': context_text,
        'created_at': firestore.SERVER_TIMESTAMP
    })
    return bot_ref.id

def get_bots(user_id):
    db = get_db()
    if not db: return []
    
    bots = db.collection('users').document(user_id).collection('bots').get()
    return [{"id": bot.id, **bot.to_dict()} for bot in bots]

def get_bot(user_id, bot_id):
    db = get_db()
    if not db: return None
    
    bot = db.collection('users').document(user_id).collection('bots').document(bot_id).get()
    if bot.exists:
        return {"id": bot.id, **bot.to_dict()}
    return None

def update_bot_name(user_id, bot_id, new_name):
    db = get_db()
    if not db: return
    db.collection('users').document(user_id).collection('bots').document(bot_id).update({'bot_name': new_name})

def delete_bot(user_id, bot_id):
    db = get_db()
    if not db: return
    # Delete bot doc
    db.collection('users').document(user_id).collection('bots').document(bot_id).delete()
    # Delete chat history subcollection
    history = db.collection('users').document(user_id).collection('bots').document(bot_id).collection('history').get()
    for doc in history:
        doc.reference.delete()

def save_message(user_id, bot_id, role, content):
    db = get_db()
    if not db: return
    db.collection('users').document(user_id).collection('bots').document(bot_id).collection('history').add({
        'role': role,
        'content': content,
        'timestamp': firestore.SERVER_TIMESTAMP
    })

def get_chat_history(user_id, bot_id):
    db = get_db()
    if not db: return []
    
    history = db.collection('users').document(user_id).collection('bots').document(bot_id).collection('history').order_by('timestamp').get()
    return [msg.to_dict() for msg in history]

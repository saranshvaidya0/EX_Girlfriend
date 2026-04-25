import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

def generate_bot_response(bot_name, context_text, chat_history, user_message):
    if not GEMINI_API_KEY:
        return "Error: Gemini API Key is missing. Please check your .env file."

    # Prepare the system prompt / context
    system_instruction = f"""
You are acting as a digital double of '{bot_name}'. 
Your task is to mimic their personality, tone, vocabulary, and conversational style as closely as possible.
Below is an excerpt of their past chat history to give you context on how they speak.

--- PAST CHAT CONTEXT ---
{context_text}
--- END OF CONTEXT ---

When responding to the user, DO NOT break character. Do not mention that you are an AI. 
Respond naturally as '{bot_name}' would in a chat conversation.
"""

    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Convert our DB chat history to Gemini's format
        formatted_history = []
        for msg in chat_history:
            role = "user" if msg['role'] == "user" else "model"
            formatted_history.append({"role": role, "parts": [msg['content']]})
        
        # Add the system instruction as the very first context, or we can just prepend it to the first message or use model kwargs
        # The easiest way with genai is to pass system instruction in GenerativeModel directly (available in newer SDKs)
        try:
            model = genai.GenerativeModel(
                'gemini-2.5-flash',
                system_instruction=system_instruction
            )
        except TypeError:
            # Fallback if system_instruction is not supported in the SDK version
            if not formatted_history:
                formatted_history.append({"role": "user", "parts": [system_instruction + "\n\nHello!"]})
                formatted_history.append({"role": "model", "parts": ["Hey!"]})

        chat = model.start_chat(history=formatted_history)
        response = chat.send_message(user_message)
        return response.text
    except Exception as e:
        return f"Error generating response: {str(e)}"

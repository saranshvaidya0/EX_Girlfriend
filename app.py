import streamlit as st
import os
import json
from auth import sign_in_with_email_and_password, sign_up_with_email_and_password
from database import create_bot, get_bots, get_bot, update_bot_name, delete_bot, save_message, get_chat_history
from bot_manager import generate_bot_response
import io

st.set_page_config(page_title="AI Friend Cloner", page_icon="🤖", layout="wide")

if 'user' not in st.session_state:
    st.session_state['user'] = None

def login_signup_page():
    st.title("AI Friend Cloner 🤖")
    st.write("Create digital doubles of your friends from chat exports!")

    tab1, tab2 = st.tabs(["Login", "Sign Up"])
    
    with tab1:
        st.subheader("Login")
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_pass")
        if st.button("Login"):
            success, result = sign_in_with_email_and_password(email, password)
            if success:
                st.session_state['user'] = result
                st.success("Logged in successfully!")
                st.rerun()
            else:
                st.error(f"Login failed: {result}")
                
    with tab2:
        st.subheader("Sign Up")
        new_email = st.text_input("Email", key="signup_email")
        new_password = st.text_input("Password", type="password", key="signup_pass")
        if st.button("Sign Up"):
            success, result = sign_up_with_email_and_password(new_email, new_password)
            if success:
                st.session_state['user'] = result
                st.success("Signed up successfully! You can now log in.")
            else:
                st.error(f"Sign up failed: {result}")

def main_app():
    user_id = st.session_state['user']['localId']
    
    st.sidebar.title("Navigation")
    page = st.sidebar.radio("Go to", ["My Bots", "Chat"])
    
    if st.sidebar.button("Logout"):
        st.session_state['user'] = None
        st.rerun()

    if page == "My Bots":
        st.title("My Digital Doubles")
        
        # Create a new bot
        st.subheader("Create a New Bot")
        bot_name = st.text_input("Bot Name (e.g. John Doe)")
        chat_file = st.file_uploader("Upload WhatsApp Chat Export (.txt)", type=['txt'])
        
        if st.button("Create Bot"):
            if bot_name and chat_file:
                # Read file content
                try:
                    content = chat_file.read().decode('utf-8')
                except UnicodeDecodeError:
                    content = chat_file.read().decode('latin-1', errors='ignore')
                
                try:
                    with st.spinner("Creating your digital double..."):
                        create_bot(user_id, bot_name, content)
                    st.success(f"Bot '{bot_name}' created successfully!")
                    st.rerun()
                except Exception as e:
                    if "Cloud Firestore API has not been used" in str(e) or "PermissionDenied" in str(e):
                        st.error(
                            "**Action Required**: You need to enable Firestore for your Firebase project.\n\n"
                            "Click this link to enable it: [Enable Cloud Firestore API](https://console.developers.google.com/apis/api/firestore.googleapis.com/overview?project=exgrilfriend-d4e32)\n\n"
                            "Once enabled, please wait 2-3 minutes before trying again."
                        )
                    else:
                        st.error(f"Error creating bot: {str(e)}")
            else:
                st.warning("Please provide both a name and a chat export file.")
                
        # List existing bots
        st.subheader("Your Bots")
        bots = []
        try:
            bots = get_bots(user_id)
        except Exception as e:
            if "Cloud Firestore API has not been used" in str(e) or "PermissionDenied" in str(e):
                st.error(
                    "**Action Required**: You need to enable Firestore for your Firebase project.\n\n"
                    "Click this link to enable it: [Enable Cloud Firestore API](https://console.developers.google.com/apis/api/firestore.googleapis.com/overview?project=exgrilfriend-d4e32)\n\n"
                    "Once enabled, please wait 2-3 minutes before trying again."
                )
            else:
                st.error(f"Error loading bots: {str(e)}")
        if not bots:
            st.info("You haven't created any bots yet.")
        else:
            for bot in bots:
                with st.expander(f"🤖 {bot.get('bot_name', 'Unnamed Bot')}"):
                    new_name = st.text_input("Rename bot", value=bot.get('bot_name', ''), key=f"rename_{bot['id']}")
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button("Save Name", key=f"save_{bot['id']}"):
                            update_bot_name(user_id, bot['id'], new_name)
                            st.success("Name updated!")
                            st.rerun()
                    with col2:
                        if st.button("Delete Bot", key=f"del_{bot['id']}"):
                            delete_bot(user_id, bot['id'])
                            st.success("Bot deleted!")
                            st.rerun()

    elif page == "Chat":
        st.title("Chat with your Doubles")
        bots = []
        try:
            bots = get_bots(user_id)
        except Exception as e:
            if "Cloud Firestore API has not been used" in str(e) or "PermissionDenied" in str(e):
                st.error(
                    "**Action Required**: You need to enable Firestore for your Firebase project.\n\n"
                    "Click this link to enable it: [Enable Cloud Firestore API](https://console.developers.google.com/apis/api/firestore.googleapis.com/overview?project=exgrilfriend-d4e32)\n\n"
                    "Once enabled, please wait 2-3 minutes before trying again."
                )
                return
            else:
                st.error(f"Error loading bots: {str(e)}")
                return
        
        if not bots:
            st.warning("Please create a bot first in the 'My Bots' tab.")
            return
            
        bot_options = {bot['id']: bot.get('bot_name', 'Unnamed Bot') for bot in bots}
        selected_bot_id = st.selectbox("Select a bot to chat with", options=list(bot_options.keys()), format_func=lambda x: bot_options[x])
        
        if selected_bot_id:
            bot_info = get_bot(user_id, selected_bot_id)
            chat_history = get_chat_history(user_id, selected_bot_id)
            
            # Display download button
            if chat_history:
                chat_text = ""
                for msg in chat_history:
                    chat_text += f"{msg['role'].capitalize()}: {msg['content']}\n\n"
                
                st.download_button(
                    label="Download Chat History",
                    data=chat_text,
                    file_name=f"{bot_info.get('bot_name')}_chat_history.txt",
                    mime="text/plain"
                )
            
            # Display Chat
            st.markdown("---")
            for msg in chat_history:
                with st.chat_message(msg['role']):
                    st.write(msg['content'])
                    
            # Chat input
            user_input = st.chat_input(f"Message {bot_info.get('bot_name')}...")
            if user_input:
                # Show user message
                with st.chat_message("user"):
                    st.write(user_input)
                # Save user message
                save_message(user_id, selected_bot_id, "user", user_input)
                
                # Get bot response
                with st.chat_message("assistant"):
                    with st.spinner("Thinking..."):
                        response = generate_bot_response(
                            bot_name=bot_info.get('bot_name'),
                            context_text=bot_info.get('context_text', ''),
                            chat_history=chat_history,
                            user_message=user_input
                        )
                        st.write(response)
                # Save bot message
                save_message(user_id, selected_bot_id, "assistant", response)
                
                st.rerun()

if __name__ == "__main__":
    if st.session_state['user'] is None:
        login_signup_page()
    else:
        main_app()

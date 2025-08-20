import streamlit as st
import pywhatkit
from email.message import EmailMessage
import smtplib
from twilio.rest import Client
import tweepy

# --- Enhanced CSS styling for UI/UX consistency ---
st.markdown("""
<style>
/* Enhanced styling that works with main app themes */
body, .stApp {
    background-color: transparent;
}

/* Improve text visibility throughout the app */
.stMarkdown, .stText, .stWrite, p, div, span, label {
    color: inherit;
}

/* Make form inputs more visible and theme-aware */
.stTextInput > div > div > input, .stTextArea > div > div > textarea {
    background: linear-gradient(135deg, #FFFFFF 0%, #F8F9FA 100%) !important;
    color: #2C3E50 !important;
    border: 2px solid #3498DB !important;
    border-radius: 8px !important;
    box-shadow: 0 2px 10px rgba(52,152,219,0.2);
}

/* Make selectboxes more visible */
.stSelectbox > div > div > div {
    background: linear-gradient(135deg, #FFFFFF 0%, #F8F9FA 100%) !important;
    color: #2C3E50 !important;
    border-radius: 8px !important;
}

/* Make headers more visible */
h1, h2, h3, h4, h5, h6 {
    color: inherit;
}

/* Improve button visibility with enhanced styling */
.stButton > button {
    background: linear-gradient(135deg, #3498DB 0%, #2980B9 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    padding: 0.5rem 1.2rem !important;
    transition: all 0.3s ease-in-out;
    box-shadow: 0 4px 15px rgba(52,152,219,0.3);
}

.stButton > button:hover {
    background: linear-gradient(135deg, #2980B9 0%, #1F5F8B 100%) !important;
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(52,152,219,0.4);
}

/* Enhanced form styling */
.stForm {
    background: rgba(255,255,255,0.05);
    padding: 1.5rem;
    border-radius: 12px;
    border: 1px solid rgba(52,152,219,0.3);
    margin: 1rem 0;
}

/* Success and error messages */
.stSuccess, .stError {
    border-radius: 8px;
    padding: 1rem;
    margin: 1rem 0;
    border-left: 4px solid;
}

.stSuccess {
    border-left-color: #27AE60;
    background: rgba(39,174,96,0.1);
}

.stError {
    border-left-color: #E74C3C;
    background: rgba(231,76,60,0.1);
}
</style>
""", unsafe_allow_html=True)

def python_automation_section(sub_choice=None):
    st.header(" Python Automation")

    if sub_choice == "Send WhatsApp Message":
        with st.form("send_whatsapp_form"):
            st.subheader("Send WhatsApp Message")
            phone = st.text_input("Enter phone number with country code (e.g. +919876543210)")
            message = st.text_area("Enter your message")
            hour = st.number_input("Hour (24h format)", min_value=0, max_value=23)
            minute = st.number_input("Minute", min_value=0, max_value=59)
            submitted = st.form_submit_button("Send Message")
            if submitted:
                try:
                    pywhatkit.sendwhatmsg(phone, message, int(hour), int(minute))
                    st.success("WhatsApp message scheduled successfully!")
                except Exception as e:
                    st.error(f"Error: {e}")

    elif sub_choice == "Send Email":
        with st.form("send_email_form"):
            st.subheader("Send Email")
            sender = st.text_input("Sender Email")
            password = st.text_input("Email Password", type="password")
            receiver = st.text_input("Receiver Email")
            subject = st.text_input("Subject")
            body = st.text_area("Email Body")
            submitted = st.form_submit_button("Send Email")
            if submitted:
                try:
                    msg = EmailMessage()
                    msg.set_content(body)
                    msg['Subject'] = subject
                    msg['From'] = sender
                    msg['To'] = receiver
                    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
                        smtp.login(sender, password)
                        smtp.send_message(msg)
                    st.success("Email sent successfully!")
                except Exception as e:
                    st.error(f"Error: {e}")

    elif sub_choice == "Send SMS":
        with st.form("send_sms_form"):
            st.subheader("Send SMS (Text Message)")
            st.warning("Requires Twilio account and credentials")
            account_sid = st.text_input("Twilio Account SID")
            auth_token = st.text_input("Auth Token", type="password")
            from_number = st.text_input("Twilio Phone Number (e.g., +12025550123)")
            to_number = st.text_input("Recipient Number (e.g., +919876543210)")
            message = st.text_area("Message")
            submitted = st.form_submit_button("Send SMS")
            if submitted:
                try:
                    client = Client(account_sid, auth_token)
                    client.messages.create(body=message, from_=from_number, to=to_number)
                    st.success("SMS sent successfully!")
                except Exception as e:
                    st.error(f"Error: {e}")

    elif sub_choice == "Make a Call":
        with st.form("make_call_form"):
            st.subheader("Make a Phone Call (Twilio)")
            st.warning("Requires Twilio account and verified phone number")
            account_sid = st.text_input("Twilio Account SID")
            auth_token = st.text_input("Auth Token", type="password")
            from_number = st.text_input("Twilio Number")
            to_number = st.text_input("Your Number")
            call_url = st.text_input("TwiML URL", value="http://demo.twilio.com/docs/voice.xml")
            submitted = st.form_submit_button("Call Now")
            if submitted:
                try:
                    client = Client(account_sid, auth_token)
                    client.calls.create(url=call_url, to=to_number, from_=from_number)
                    st.success("Call initiated successfully!")
                except Exception as e:
                    st.error(f"Error: {e}")

    elif sub_choice == "Post on LinkedIn":
        with st.form("linkedin_form"):
            st.subheader("LinkedIn Posting (Manual)")
            st.info("LinkedIn API requires approval. For now, copy-paste content manually.")
            post = st.text_area("Post Content")
            submitted = st.form_submit_button("Generate Preview")
            if submitted:
                st.success("Here's your post:")
                st.write(post)

    elif sub_choice == "Post on X (Twitter)":
        with st.form("twitter_form"):
            st.subheader("Tweet Something")
            tweet = st.text_area("Compose your tweet")
            st.warning("Requires Twitter API credentials")
            api_key = st.text_input("API Key")
            api_secret = st.text_input("API Secret", type="password")
            access_token = st.text_input("Access Token")
            access_secret = st.text_input("Access Token Secret", type="password")
            submitted = st.form_submit_button("Post Tweet")
            if submitted:
                try:
                    auth = tweepy.OAuthHandler(api_key, api_secret)
                    auth.set_access_token(access_token, access_secret)
                    api = tweepy.API(auth)
                    api.update_status(tweet)
                    st.success("Tweet posted!")
                except Exception as e:
                    st.error(f"Error: {e}")

    elif sub_choice == "Post on Facebook":
        with st.form("facebook_form"):
            st.subheader("Facebook Post")
            st.warning("Facebook API requires Graph API token and app review.")
            post = st.text_area("What’s on your mind?")
            submitted = st.form_submit_button("Preview")
            if submitted:
                st.success("Preview:")
                st.write(post)

    elif sub_choice == "Post on Instagram":
        with st.form("instagram_form"):
            st.subheader("Instagram Post (Manual/Third-Party Tool Recommended)")
            st.warning("Instagram posting via API is restricted. Use tools like Instabot or Meta Graph API.")
            caption = st.text_area("Write your caption")
            submitted = st.form_submit_button("Preview")
            if submitted:
                st.info("Caption Preview:")
                st.write(caption)

    elif sub_choice == "Send WhatsApp Image":
        with st.form("send_whatsapp_img"):
            st.subheader("Send WhatsApp Image")
            phone = st.text_input("Phone Number (with country code)")
            image_path = st.text_input("Image Path (e.g., C:/path/to/image.jpg)")
            caption = st.text_input("Caption")
            time_hour = st.number_input("Hour", min_value=0, max_value=23)
            time_minute = st.number_input("Minute", min_value=0, max_value=59)
            submitted = st.form_submit_button("Send Image")
            if submitted:
                try:
                    pywhatkit.sendwhats_image(phone, image_path, caption, time_hour, time_minute)
                    st.success("Image sent successfully via WhatsApp!")
                except Exception as e:
                    st.error(f"Error: {e}")

    elif sub_choice == "Web Scraping":
        with st.form("web_scraping_form"):
            st.subheader("Web Scraping")
            url = st.text_input("Enter URL to scrape")
            submitted = st.form_submit_button("Scrape Website")
            if submitted:
                try:
                    import requests
                    from bs4 import BeautifulSoup
                    response = requests.get(url)
                    soup = BeautifulSoup(response.content, 'html.parser')
                    st.success("Website scraped successfully!")
                    st.write("Title:", soup.title.string if soup.title else "No title found")
                    st.write("First 500 characters:", soup.get_text()[:500] + "...")
                except Exception as e:
                    st.error(f"Error: {e}")

    elif sub_choice == "Take Screenshot":
        with st.form("screenshot_form"):
            st.subheader("Take Screenshot")
            st.info("This feature requires additional setup. Use tools like pyautogui or selenium.")
            st.write("For now, you can use:")
            st.code("pip install pyautogui\npyautogui.screenshot('screenshot.png')")

    elif sub_choice == "System Monitor":
        with st.form("system_monitor_form"):
            st.subheader("System Monitoring")
            if st.form_submit_button("Get System Info"):
                try:
                    import psutil
                    st.success("System Information:")
                    st.write(f"CPU Usage: {psutil.cpu_percent()}%")
                    st.write(f"Memory Usage: {psutil.virtual_memory().percent}%")
                    st.write(f"Disk Usage: {psutil.disk_usage('/').percent}%")
                except Exception as e:
                    st.error(f"Error: {e}")

    else:
        st.error(f"Unknown Python Task: {sub_choice}")
        st.info("Available tasks: Send WhatsApp msg, Send E-mail, Send Text msg, Make a Phone call, Post on LinkedIn, Post on Twitter, Post on Facebook, Post on Instagram, Send WhatsApp image, Web Scraping, Screenshot, System Monitor")

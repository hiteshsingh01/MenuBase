import streamlit as st
import requests
import streamlit.components.v1 as components

# --- Clean CSS styling for UI/UX consistency ---
st.markdown("""
<style>
/* Clean styling without background images */
body, .stApp {
    background-color: transparent;
}

/* Improve text visibility throughout the app */
.stMarkdown, .stText, .stWrite, p, div, span, label {
    color: inherit;
}

/* Make form inputs more visible */
.stTextInput > div > div > input, .stTextArea > div > div > textarea {
    background-color: rgba(255,255,255,0.9) !important;
    color: #000000 !important;
    border: 2px solid #3498db !important;
}

/* Make selectboxes more visible */
.stSelectbox > div > div > div {
    background-color: rgba(255,255,255,0.9) !important;
    color: #000000 !important;
}

/* Make headers more visible */
h1, h2, h3, h4, h5, h6 {
    color: inherit;
}

/* Improve button visibility */
.stButton > button {
    background-color: #3498db !important;
    color: #ffffff !important;
    border: 2px solid #2980b9 !important;
    font-weight: bold !important;
}

.stButton > button:hover {
    background-color: #2980b9 !important;
    border-color: #1f5f8b !important;
}
</style>
""", unsafe_allow_html=True)

def javascript_tasks_section(task):
    st.header("JavaScript-Based Automation Tasks")

    if task == "Capture Photo":
        st.subheader("Capture Photo from Webcam")
        components.html("""
        <video id="video" width="300" height="200" autoplay></video><br>
        <button onclick="takePhoto()">Take Photo</button><br><br>
        <canvas id="canvas" width="300" height="200"></canvas>
        <script>
        var video = document.getElementById('video');
        navigator.mediaDevices.getUserMedia({ video: true }).then(function(stream) {
            video.srcObject = stream;
        });
        function takePhoto() {
            var canvas = document.getElementById('canvas');
            var context = canvas.getContext('2d');
            context.drawImage(video, 0, 0, 300, 200);
        }
        </script>
        """, height=400)

    elif task == "Send Email via JS":
        st.subheader("Send Email Using EmailJS")
        st.info("Requires EmailJS credentials. Not supported natively in Streamlit.")
        components.html("""
        <script src="https://cdn.jsdelivr.net/npm/emailjs-com@2/dist/email.min.js"></script>
        <button onclick="sendEmail()">Send Email</button>
        <script>
        function sendEmail() {
            emailjs.init("YOUR_USER_ID");
            emailjs.send("YOUR_SERVICE_ID", "YOUR_TEMPLATE_ID", {
                to_name: "User",
                from_name: "Website",
                message: "Hello from JavaScript"
            }).then(function(response) {
                alert("Email sent!");
            }, function(error) {
                alert("Failed: " + JSON.stringify(error));
            });
        }
        </script>
        """, height=150)

    elif task == "Send Captured Photo via Email":
        st.subheader("Send Captured Photo via Email")
        st.warning("This feature requires custom backend + EmailJS + file upload (not supported in-browser alone).")

    elif task == "Record Video & Email":
        st.subheader("Record Video from Webcam")
        components.html("""
        <video id="recVid" autoplay muted></video><br>
        <button onclick="startRecording()">Start</button>
        <button onclick="stopRecording()">Stop</button>
        <script>
        let mediaRecorder, stream, chunks = [];
        async function startRecording() {
            stream = await navigator.mediaDevices.getUserMedia({ video: true });
            document.getElementById('recVid').srcObject = stream;
            mediaRecorder = new MediaRecorder(stream);
            mediaRecorder.ondataavailable = e => chunks.push(e.data);
            mediaRecorder.onstop = () => {
                let blob = new Blob(chunks, { type: 'video/webm' });
                alert("Recording done. Send video via backend.");
            };
            mediaRecorder.start();
        }
        function stopRecording() {
            mediaRecorder.stop();
            stream.getTracks().forEach(track => track.stop());
        }
        </script>
        """, height=350)

    elif task == "Send WhatsApp Message":
        st.subheader("Send WhatsApp Message")
        components.html("""
        <input type="text" id="w_phone" placeholder="+91XXXXXXXXXX">
        <input type="text" id="w_msg" placeholder="Your message"><br><br>
        <button onclick="sendWAMsg()">Send via WhatsApp</button>
        <script>
        function sendWAMsg() {
            let phone = document.getElementById('w_phone').value;
            let msg = document.getElementById('w_msg').value;
            let url = `https://wa.me/${phone}?text=${encodeURIComponent(msg)}`;
            window.open(url, "_blank");
        }
        </script>
        """, height=150)

    elif task == "Send SMS via JS":
        st.subheader("Send SMS via JS")
        st.warning("Requires a backend API like Twilio or FastAPI. Use fetch() in JavaScript to call server.")

    elif task == "Show Current Location":
        st.subheader("Your Geo Location")
        components.html("""
        <button onclick="getLocation()">Get My Location</button>
        <p id="geo"></p>
        <script>
        function getLocation() {
            navigator.geolocation.getCurrentPosition(position => {
                let msg = "Latitude: " + position.coords.latitude + ", Longitude: " + position.coords.longitude;
                document.getElementById("geo").innerText = msg;
            });
        }
        </script>
        """, height=200)

    elif task == "Google Maps Live View":
        st.subheader("Google Maps (India)")
        components.html("""
        <iframe src="https://www.google.com/maps?q=India&output=embed" width="100%" height="300"></iframe>
        """, height=300)

    elif task == "Route Navigation":
        st.subheader("Route to Jaipur from Current Location")
        components.html("""
        <iframe
        src="https://www.google.com/maps/dir/?api=1&origin=Current+Location&destination=Jaipur"
        width="100%" height="300"></iframe>
        """, height=300)

    elif task == "Nearby Grocery Stores":
        st.subheader("Grocery Stores Near Me")
        try:
            ip_info = requests.get("https://ipinfo.io").json()
            loc = ip_info.get("loc")  # Format: "latitude,longitude"
            if loc:
                latitude, longitude = loc.split(",")
                map_url = f"https://www.google.com/maps/search/grocery+stores/@{latitude},{longitude},15z"
                components.html(f"""
                <iframe src="{map_url}" width="100%" height="300"></iframe>
                """, height=300)
            else:
                st.error("Could not fetch location.")
        except Exception as e:
            st.error(f"Failed to load map: {e}")

    elif task == "Fetch Last Gmail Email":
        st.subheader("Fetch Gmail Info")
        st.warning("Gmail API requires OAuth2 scopes and backend support.")

    elif task == "Post to Social Media":
        st.subheader("Post to Social Media")
        st.markdown("""
        - [Post a Tweet](https://twitter.com/intent/tweet?text=Hello%20World)  
        - [Post to Facebook](https://facebook.com)  
        - [Post to Instagram](https://instagram.com)
        """)

    elif task == "Track Most Viewed Products":
        st.subheader("Track Most Viewed Products")
        st.info("This can be done using cookies or localStorage via frontend JS. Streamlit cannot handle it directly.")

    elif task == "Get IP & Location":
        st.subheader("Your IP & Location Info")
        if st.button("Get My IP"):
            try:
                ip_data = requests.get("https://ipinfo.io").json()
                ip = ip_data.get("ip", "Unknown")
                loc = f"{ip_data.get('city', '')}, {ip_data.get('region', '')}, {ip_data.get('country', '')}"
                st.success(f"IP Address: {ip}\nLocation: {loc}")
            except:
                st.error("Unable to fetch IP information. Try again later.")

    else:
        st.error(f"Unknown JavaScript Task: {task}")
        st.info("Available tasks: Take Photo, Send Email via JS, Send Captured Photo via Email, Record Video and Send via Email, Send WhatsApp Message, Send SMS via JS, Show Current Location, Google Maps Live View, Route Navigation, Nearby Grocery Stores, Fetch Last Gmail Email Info, Post to Social Media, Track Most Viewed Products, Get IP and Location")

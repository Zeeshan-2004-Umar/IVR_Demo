 -> Plivo IVR Demo – Forward Deployed Engineer Assignment

This project is a **multi-level IVR (Interactive Voice Response) system** built using **Plivo’s Voice API** and **Python (Flask)**.  
It demonstrates outbound calling, DTMF input handling, branching IVR logic, audio playback, and call forwarding.

The goal of this assignment is to showcase basic voice interaction, multi-level IVR flow handling, and Plivo API integration.

---

 -> Features

- Outbound call initiation using Plivo Voice API  
- Public webhook handling via ngrok  
- Level 1 IVR – Language selection (English / Spanish)  
- Level 2 IVR:
  - Play a pre-recorded audio message
  - Forward call to a live associate (placeholder number)  
- DTMF input handling  
- Graceful handling of invalid or no input  
- Secure credential management using environment variables  

---

-> 🧱 Tech Stack

- **Backend:** Python, Flask  
- **Telephony:** Plivo Voice API  
- **IVR Logic:** Plivo XML  
- **Tunneling:** ngrok  
- **Environment Variables:** python-dotenv  


-> Project Structure:
IVR_Demo/
├── app.py
├── requirements.txt
├── .gitignore
├── README.md


---

## 🔐 Required Plivo Credentials

You need a **Plivo account** with the following:

- **Auth ID**
- **Auth Token**
- At least one **Plivo phone number** or **verified caller ID**

⚠️ Credentials must **not** be committed to GitHub.

Create a `.env` file in the project root:

```env
PLIVO_AUTH_ID=your_plivo_auth_id
PLIVO_AUTH_TOKEN=your_plivo_auth_token


⚙️ Setup Instructions

Clone the repository:

git clone https://github.com/Zeeshan-2004-Umar/IVR_Demo.git


Navigate to the project directory:

cd IVR_Demo


Create and activate a virtual environment:

python -m venv venv


Windows

venv\Scripts\activate


Install dependencies:

pip install -r requirements.txt

🌍 Exposing Webhooks

Plivo requires publicly accessible URLs for IVR webhooks.

Use ngrok to expose the local server:

ngrok http 5000


Copy the HTTPS forwarding URL and update it in app.py:

BASE_URL = "https://xxxx.ngrok-free.dev"

▶️ Steps to Run and Test

Start the Flask server:

python app.py


Open browser:

http://localhost:5000


Enter a phone number with country code:

+919876543210


Answer the call and navigate the IVR:

Press 1 → English

Press 2 → Spanish

Press 1 → Play audio message

Press 2 → Connect to agent

-> Logging and Debugging

The application logs:
Call UUIDs
IVR transitions
Incoming webhook data
Hangup events
Logs are printed in the terminal to help with debugging and demo purposes.

-> Notes

IVR logic is implemented using Plivo XML primitives for maximum compatibility.
Agent number used in the demo is a placeholder.
Designed to be stable on Plivo trial accounts.
Credentials are securely managed via environment variables.

-> Author

Mohammed Zeeshan Umar
Forward Deployed Engineer Candidate
GitHub: https://github.com/Zeeshan-2004-Umar
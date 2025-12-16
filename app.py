from flask import Flask, request, render_template_string, Response
import plivo
from plivo import plivoxml
import os
from dotenv import load_dotenv
import logging

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

load_dotenv()

app = Flask(__name__)

AUTH_ID = os.getenv("PLIVO_AUTH_ID")
AUTH_TOKEN = os.getenv("PLIVO_AUTH_TOKEN")

client = plivo.RestClient(AUTH_ID, AUTH_TOKEN)

BASE_URL = "https://logan-nonvisible-tricklingly.ngrok-free.dev"

# Store language selection
language_store = {}

# Simple HTML template
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Plivo IVR Demo</title>
    <style>
        body { font-family: Arial; max-width: 600px; margin: 50px auto; padding: 20px; }
        input, button { padding: 10px; margin: 10px 0; font-size: 16px; }
        button { background: #007bff; color: white; border: none; cursor: pointer; }
        button:hover { background: #0056b3; }
        .result { margin-top: 20px; padding: 10px; background: #e7f3ff; }
    </style>
</head>
<body>
    <h1>Plivo IVR Demo</h1>
    <form action="/call" method="post">
        <label>Phone Number (with country code):</label><br>
        <input type="text" name="phone" placeholder="+919876543210" required><br>
        <button type="submit">Make Call</button>
    </form>
    {% if result %}
    <div class="result">{{ result }}</div>
    {% endif %}
</body>
</html>
"""

# ---------------- FRONTEND ----------------
@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)

# ---------------- TRIGGER CALL ----------------
@app.route("/call", methods=["POST"])
def make_call():
    to_number = request.form["phone"]
    if not to_number.startswith("+"):
        to_number = "+91" + to_number

    try:
        call = client.calls.create(
            from_="+918031274121",
            to_=to_number,
            answer_url=f"{BASE_URL}/ivr/level1",
            answer_method="POST",
            hangup_url=f"{BASE_URL}/ivr/hangup",
            hangup_method="POST"
        )
        result = f"✓ Call triggered! UUID: {call.request_uuid}"
        logger.info(f"Call initiated: {call.request_uuid}")
        return render_template_string(HTML_TEMPLATE, result=result)
    except Exception as e:
        logger.error(f"Call failed: {str(e)}")
        return render_template_string(HTML_TEMPLATE, result=f"✗ Error: {str(e)}")

# ---------------- LEVEL 1 ----------------
@app.route("/ivr/level1", methods=["GET", "POST"])
def ivr_level1():
    logger.info("=== LEVEL 1 CALLED ===")
    logger.info(f"Request method: {request.method}")
    logger.info(f"Request data: {request.form.to_dict()}")
    
    response = plivoxml.ResponseElement()
    
    # Welcome message
    response.add(plivoxml.SpeakElement("Welcome to Inspire Works."))
    
    # Get language selection with prompt INSIDE GetDigits
    get_digits = plivoxml.GetDigitsElement(
        action=f"{BASE_URL}/ivr/level2",
        method="POST",
        timeout="10",
        num_digits="1",
        retries="1"
    )
    get_digits.add(plivoxml.SpeakElement("Press 1 for English. Press 2 for Spanish."))
    response.add(get_digits)
    
    # Fallback if no input
    response.add(plivoxml.SpeakElement("We did not receive your selection. Goodbye."))
    response.add(plivoxml.HangupElement())
    
    xml_str = response.to_string()
    logger.info(f"Level 1 XML Response:\n{xml_str}")
    
    return Response(xml_str, mimetype='text/xml')

# ---------------- LEVEL 2 ----------------
@app.route("/ivr/level2", methods=["GET", "POST"])
def ivr_level2():
    logger.info("=== LEVEL 2 CALLED ===")
    logger.info(f"Request data: {request.form.to_dict()}")
    
    digit = request.form.get("Digits", "")
    call_uuid = request.form.get("CallUUID", "unknown")
    
    response = plivoxml.ResponseElement()

    # Validate and store language choice
    if digit == "1":
        language = "English"
        language_store[call_uuid] = "en"
        response.add(plivoxml.SpeakElement("You selected English."))
    elif digit == "2":
        language = "Spanish"
        language_store[call_uuid] = "es"
        response.add(plivoxml.SpeakElement("Seleccionaste Español."))
    else:
        response.add(plivoxml.SpeakElement("Invalid selection. Please try again."))
        response.add(plivoxml.RedirectElement(f"{BASE_URL}/ivr/level1"))
        xml_str = response.to_string()
        logger.info(f"Level 2 Redirect XML:\n{xml_str}")
        return Response(xml_str, mimetype='text/xml')

    # Present menu options with Speak INSIDE GetDigits
    get_digits = plivoxml.GetDigitsElement(
        action=f"{BASE_URL}/ivr/action",
        method="POST",
        timeout="10",
        num_digits="1",
        retries="1"
    )
    
    if language == "English":
        get_digits.add(plivoxml.SpeakElement("Press 1 to hear a message. Press 2 to talk to an agent."))
    else:
        get_digits.add(plivoxml.SpeakElement("Presiona 1 para escuchar un mensaje. Presiona 2 para hablar con un agente."))
    
    response.add(get_digits)
    
    # Fallback
    response.add(plivoxml.SpeakElement("No input received. Goodbye."))
    response.add(plivoxml.HangupElement())
    
    xml_str = response.to_string()
    logger.info(f"Level 2 XML Response:\n{xml_str}")
    
    return Response(xml_str, mimetype='text/xml')

# ---------------- FINAL ACTION ----------------
@app.route("/ivr/action", methods=["GET", "POST"])
def ivr_action():
    logger.info("=== ACTION CALLED ===")
    logger.info(f"Request data: {request.form.to_dict()}")
    
    digit = request.form.get("Digits", "")
    call_uuid = request.form.get("CallUUID", "unknown")
    language = language_store.get(call_uuid, "en")
    
    response = plivoxml.ResponseElement()

    if digit == "1":
        # Play audio message
        if language == "es":
            response.add(plivoxml.SpeakElement("Reproduciendo mensaje."))
        else:
            response.add(plivoxml.SpeakElement("Playing message."))
        
        response.add(plivoxml.PlayElement("https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3"))
        response.add(plivoxml.SpeakElement("Thank you for calling. Goodbye."))
        response.add(plivoxml.HangupElement())
        
    elif digit == "2":
        # Connect to agent
        if language == "es":
            response.add(plivoxml.SpeakElement("Conectando con un agente. Por favor espere."))
        else:
            response.add(plivoxml.SpeakElement("Connecting you to an agent. Please wait."))
        
        # Replace with actual agent number
        dial = plivoxml.DialElement()
        dial.add(plivoxml.NumberElement("+919902443540"))
        response.add(dial)
        
        response.add(plivoxml.SpeakElement("The agent is not available. Goodbye."))
        response.add(plivoxml.HangupElement())
        
    else:
        # Invalid input
        if language == "es":
            response.add(plivoxml.SpeakElement("Entrada no válida. Adiós."))
        else:
            response.add(plivoxml.SpeakElement("Invalid input. Goodbye."))
        response.add(plivoxml.HangupElement())
    
    xml_str = response.to_string()
    logger.info(f"Action XML Response:\n{xml_str}")
    
    return Response(xml_str, mimetype='text/xml')

# ---------------- HANGUP HANDLER ----------------
@app.route("/ivr/hangup", methods=["GET", "POST"])
def hangup_handler():
    logger.info("=== HANGUP CALLED ===")
    logger.info(f"Request data: {request.form.to_dict()}")
    
    call_uuid = request.form.get("CallUUID", "unknown")
    hangup_cause = request.form.get("HangupCause", "unknown")
    
    logger.info(f"Call {call_uuid} ended. Cause: {hangup_cause}")
    
    # Clean up any stored data
    if call_uuid in language_store:
        del language_store[call_uuid]
    
    return "OK", 200

# ---------------- HEALTH CHECK ----------------
@app.route("/health")
def health():
    return {"status": "ok", "base_url": BASE_URL}, 200

# ---------------- RUN ----------------
if __name__ == "__main__":
    print(f"\n{'='*60}")
    print(f"🚀 Plivo IVR Server Starting")
    print(f"{'='*60}")
    print(f"📍 Base URL: {BASE_URL}")
    print(f"🔗 Frontend: http://localhost:5000")
    print(f"💚 Health Check: {BASE_URL}/health")
    print(f"{'='*60}\n")
    
    # IMPORTANT: Set host to 0.0.0.0 for ngrok to work
    app.run(host='0.0.0.0', port=5000, debug=True)
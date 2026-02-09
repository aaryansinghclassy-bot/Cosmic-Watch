

from flask import Blueprint, request, jsonify
from config import GEMINI_API_KEY
import google.genai as genai

chatbot_bp = Blueprint("chatbot", __name__)

client = genai.Client(api_key=GEMINI_API_KEY)

@chatbot_bp.route("/community-chat")
def community_chat():
	return "<h2>Community Chat</h2><form id='chatForm'><input id='msg' placeholder='Type your message'><button type='button' onclick='sendMsg()'>Send</button></form><div id='chatBox'></div><script>async function sendMsg(){let msg=document.getElementById('msg').value;let res=await fetch('/chatbot/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:msg})});let data=await res.json();document.getElementById('chatBox').innerHTML+='<div><b>You:</b> '+msg+'</div><div><b>AI:</b> '+data.reply+'</div>';}</script>"

@chatbot_bp.route("/chat", methods=["POST"])
def chat():
	try:
		data = request.get_json()
		user_message = data.get("message")
		response = client.models.generate_content(
			model="gemini-2.0-flash",
			contents=user_message
		)
		return jsonify({"reply": response.text})
	except Exception as e:
		print("GEMINI ERROR 👉", e)
		return jsonify({"reply": f"API error: {str(e)}"}), 500

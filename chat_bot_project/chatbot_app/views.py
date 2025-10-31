#views.py

from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from .models import ChatSession, ChatMessage
from .llm_utils import query_ollama_with_history
from .whatsapp_utils import send_whatsapp_message
import json

@csrf_exempt
def whatsapp_webhook(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body.decode("utf-8"))

            messages = data.get("entry", [])[0].get("changes", [])[0].get("value", {}).get("messages", [])
            if not messages:
                return JsonResponse({"status": "no_messages"})

            for msg in messages:
                from_number = msg["from"]
                user_message = msg.get("text", {}).get("body", "")
                if not user_message:
                    continue  # skip non-text messages

                session, _ = ChatSession.objects.get_or_create(session_id=from_number)
                ChatMessage.objects.create(session=session, sender="user", message=user_message)

                history = [{"role": m.sender, "content": m.message} for m in session.messages.order_by("timestamp")]

                bot_response = query_ollama_with_history("llama3:latest", history)

                ChatMessage.objects.create(session=session, sender="bot", message=bot_response)
                send_whatsapp_message(from_number, bot_response)

            return JsonResponse({"status": "success"})

        except Exception as e:
            print("Webhook Error:", e)
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"info": "Send POST request here."})



#whatsapp_utils.py

import requests
import json

WHATSAPP_TOKEN = "EAAvqXAq2IpoBP1fwvksNrYoB1uRwxDZCDSrmBBxd2ixyux5yajg0u5sVXOSyTvbrgvCdHHCSDQE1lDDqU84Aex38zFRJgE2GShF3uGZABaI8ZCGG0ZAnMZBA2FFauMAxV9fSx9MHUqDZAZCbVwodGPWa9nLFXffwVxrBKRTenc2LiZBP0WLVvRhR99kYT4yNsDemVZBTJttjnaZAe724Gno5MqZAPV8mklkecThnbWnqsP0Y392OOAmXLKQZAIUlSRWGYsZCx4grTJpQF5Duue3LtA74f"
PHONE_NUMBER_ID = "726503743889103" 

def send_whatsapp_message(to_number: str, message: str):
    url = f"https://graph.facebook.com/v17.0/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": to_number,
        "type": "text",
        "text": {"body": message}
    }

    response = requests.post(url, headers=headers, json=payload)
    print("WhatsApp API response:", response.status_code, response.text)  # <-- debug line
    return response.json()


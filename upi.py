from flask import Flask, request, jsonify
import httpx
import random
import time
import os
import json
from fake_useragent import UserAgent
from random_address import real_random_address

app = Flask(__name__)

# Load login combos from JSON file
with open('login_combos.json', 'r') as f:
    LOGIN_COMBOS = json.load(f)

# List of available payTypeIDs
PAYTYPE_IDS = [
    10680, 10458, 10976, 10199, 10682,
    10559, 10837, 10656, 10744, 10311, 10832
]

# Dictionary of payTypeID/random/signature combos
PAY_COMBOS = {
    10458: {"random": "827c6cfc8b9b421d9405577feb4c5e1a", "signature": "7E67FF43B600E8B42BAA402F71E5DB73"},
    10976: {"random": "f266517835c644be9e246f60a45b5f91", "signature": "FF07C88F9102991895D53AB237426F53"},
    10199: {"random": "d454db5e1b6e4b88bcfb907302e65abf", "signature": "B7D3ED526349142B823F14F09BE3364C"},
    10682: {"random": "936b7b82ef3b4d2cbec9c23d4f4eff2e", "signature": "5D237123D35DD0CE0EB8347D0540F56C"},
    10559: {"random": "7a5141eb514c48a4817e478b0f40d7fe", "signature": "230DD07C935ED229B6B295B58F0006F8"},
    10837: {"random": "54e76939ec644573bf5215b0c8dec60a", "signature": "01AF94133B060BC29B35FEFF572D5EF8"},
    10656: {"random": "436a957b8dce4ed383bf467411b1ced0", "signature": "34ACF5D02A237DDB2B6936711FB803A6"},
    10744: {"random": "9e0c65cbfbde4edbbe8ffd414d95928b", "signature": "00ADA7914D34D98B951F1F0A56E1BF4A"},
    10311: {"random": "8e53147e29114a5cb9840f906cfca4c9", "signature": "0B432EC9422437ECAD385456D899A84E"},
}

async def create_payment_method(amount, session):
    try:
        # Randomly select a login combo
        login_combo_key, login_combo = random.choice(list(LOGIN_COMBOS.items()))
        phone = login_combo["phone"]
        password = login_combo["password"]
        login_random = login_combo["random"]
        login_signature = login_combo["signature"]

        first_names = ["Aarav", "Vivaan", "Aditya", "Krishna", "Mohit", "Saanvi", "Ananya", "Ishita",
                       "Aryan", "Rohan", "Kabir", "Neha", "Diya", "Riya", "Aisha", "Zara", "Reyansh", "Yuvraj",
                       "Rahul", "Priya", "Sneha", "Arjun", "Meera", "Dev", "Tara", "Anaya", "Nikhil", "Kunal",
                       "Alex", "John", "Michael", "Sarah", "Emily", "Sophia", "David", "Emma"]
        last_names = ["Sharma", "Verma", "Kumar", "Singh", "Patel", "Gupta", "Mehta", "Joshi", "Reddy",
                      "Mishra", "Nair", "Pillai", "Bhat", "Khan", "Ansari", "Smith", "Brown", "Johnson",
                      "Williams", "Davis", "Miller", "Wilson"]
        first_name = random.choice(first_names)
        last_name = random.choice(last_names)
        random_number = random.randint(1000, 99999)
        username = f"{first_name}{last_name}{random_number}".lower()
        email = f"{username}@gmail.com"

        def generate_mobile_number():
            return str(random.choice([6, 7, 8, 9])) + ''.join(random.choices("0123456789", k=9))

        mobile = generate_mobile_number()
        addr = real_random_address()
        street = addr.get('address1', '123 Main St')
        city = addr.get('city', 'Anytown')
        state = addr.get('state', 'CA')
        zip_code = addr.get('postalCode', '12345')

        headers = {
            'accept': 'application/json, text/plain, */*',
            'accept-language': 'en-US,en;q=0.9',
            'ar-origin': 'https://damanclub.xyz',
            'ar-real-ip': '',
            'authorization': '',
            'content-type': 'application/json;charset=UTF-8',
            'origin': 'https://damanclub.xyz',
            'priority': 'u=1, i',
            'referer': 'https://damanclub.xyz/',
            'sec-ch-ua': '"Google Chrome";v="141", "Not?A_Brand";v="8", "Chromium";v="141"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'cross-site',
            'user-agent': UserAgent().random,

        }

        json_data = {
            'username': phone,
            'pwd': password,
            'phonetype': 0,
            'logintype': 'mobile',
            'packId': '',
            'deviceId': '9d9d96963584db3a52893c232a459e03',
            'language': 0,
            'random': login_random,
            'signature': login_signature,
            'timestamp': int(time.time()),
        }

        response = await session.post('https://api.damanapiopawer.com/api/webapi/Login', headers=headers, json=json_data)
        print("Login Response Status:", response.status_code)
        print("Login Response Content:", response.text)

        res_json = response.json()
        if not res_json or 'data' not in res_json:
            return {"error": "Invalid login response"}

        data = res_json['data']
        bearer = f"{data['tokenHeader']}{data['token']}"
        headers['authorization'] = bearer

        # Randomly select payTypeID/random/signature combo
        payTypeId, pay_combo = random.choice(list(PAY_COMBOS.items()))

        json_data = {
            'payTypeId': payTypeId,
            'bankCode': '',
            'urlInfo': 'https://damanclub.xyz,status/rechargeStatus',
            'amount': amount,
            'pixelId': '',
            'vendorId': 1,
            'fbcId': '',
            'fbc': '',
            'fbp': '',
            'adId': '',
            'deviceType': 0,
            'language': 0,
            'random': pay_combo['random'],
            'signature': pay_combo['signature'],
            'timestamp': int(time.time()),
        }

        print(f"[*] Using payTypeId: {payTypeId} | random: {pay_combo['random']} | signature: {pay_combo['signature']}")
        print(f"[*] Using login combo: {login_combo_key} | phone: {phone} | password: {password}")

        response = await session.post('https://api.damanapiopawer.com/api/webapi/ThirdPay', headers=headers, json=json_data)
        print("ThirdPay Response Status:", response.status_code)
        print("ThirdPay Response Content:", response.text)

        res_json = response.json()
        if not res_json or 'data' not in res_json:
            return {"error": "Invalid ThirdPay response"}

        payment_url = res_json['data']['redirectUrl']
        return payment_url

    except Exception as e:
        return {"error": str(e)}

@app.route('/gen_upi', methods=['GET'])
async def gen_upi():
    amount = request.args.get('amount', type=int)
    if not amount:
        return jsonify({"error": "Amount is required"}), 400

    async with httpx.AsyncClient(timeout=40) as session:
        result = await create_payment_method(amount, session)
        if isinstance(result, dict) and "error" in result:
            return jsonify(result), 400
        return jsonify({"payment_url": result})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)


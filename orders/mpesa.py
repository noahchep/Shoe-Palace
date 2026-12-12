import base64

import requests
from django.conf import settings
from django.utils import timezone


def _base_url():
    if settings.MPESA_ENV == 'production':
        return 'https://api.safaricom.co.ke'
    return 'https://sandbox.safaricom.co.ke'


def get_access_token():
    r = requests.get(
        f'{_base_url()}/oauth/v1/generate',
        params={'grant_type': 'client_credentials'},
        auth=(settings.MPESA_CONSUMER_KEY, settings.MPESA_CONSUMER_SECRET),
        timeout=20,
    )
    r.raise_for_status()
    return r.json()['access_token']


def stk_push(phone, amount, reference, description):
    timestamp = timezone.localtime().strftime('%Y%m%d%H%M%S')

    # Use the Store Number (Shortcode) for the password
    password = base64.b64encode(
        f'{settings.MPESA_SHORTCODE}{settings.MPESA_PASSKEY}{timestamp}'.encode()
    ).decode()

    payload = {
        'BusinessShortCode': settings.MPESA_SHORTCODE,  # Store Number (1527375)
        'Password': password,
        'Timestamp': timestamp,
        'TransactionType': 'CustomerBuyGoodsOnline',
        'Amount': int(amount),
        'PartyA': phone,
        'PartyB': settings.MPESA_TILL_NUMBER,  # Till Number (1996324)
        'PhoneNumber': phone,
        'CallBackURL': settings.MPESA_CALLBACK_URL,
        'AccountReference': reference[:12],
        'TransactionDesc': description[:13],
    }
    # ... rest of the code

    # 3. Added ngrok header to skip warning page
    r = requests.post(
        f'{_base_url()}/mpesa/stkpush/v1/processrequest',
        json=payload,
        headers={
            'Authorization': f'Bearer {get_access_token()}',
            'ngrok-skip-browser-warning': 'true'
        },
        timeout=30,
    )

    print("STK STATUS:", r.status_code)
    print("STK RESPONSE:", r.text)
    try:
        return r.json()
    except ValueError:
        return {'errorMessage': f'Unexpected response from M-Pesa (HTTP {r.status_code})'}
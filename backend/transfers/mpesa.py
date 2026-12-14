

import base64
import json
from datetime import datetime
from decimal import Decimal, InvalidOperation
from zoneinfo import ZoneInfo
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

from django.conf import settings


def get_mpesa_access_token():
    """Generate an OAuth access token from Safaricom Daraja."""

    consumer_key = settings.MPESA_CONSUMER_KEY
    consumer_secret = settings.MPESA_CONSUMER_SECRET

    if not consumer_key or not consumer_secret:
        raise ValueError(
            "M-Pesa Consumer Key or Consumer Secret is missing."
        )

    credentials = f"{consumer_key}:{consumer_secret}"
    encoded_credentials = base64.b64encode(
        credentials.encode("utf-8")
    ).decode("utf-8")

    url = (
        f"{settings.MPESA_BASE_URL}"
        "/oauth/v1/generate?grant_type=client_credentials"
    )

    request = Request(
        url,
        headers={
            "Authorization": f"Basic {encoded_credentials}",
            "Accept": "application/json",
        },
        method="GET",
    )

    try:
        with urlopen(request, timeout=30) as response:
            data = json.loads(response.read().decode("utf-8"))

    except HTTPError as error:
        raise RuntimeError(
            f"Daraja authentication failed with HTTP status {error.code}."
        ) from None

    except URLError:
        raise RuntimeError(
            "Could not connect to Safaricom Daraja."
        ) from None

    access_token = data.get("access_token")

    if not access_token:
        raise ValueError("Daraja did not return an access token.")

    return access_token


def format_mpesa_phone(phone_number):
    """Convert a Kenyan mobile number to 254XXXXXXXXX format."""

    phone = (
        str(phone_number)
        .strip()
        .replace(" ", "")
        .replace("-", "")
    )

    if phone.startswith("+"):
        phone = phone[1:]

    if phone.startswith("0"):
        phone = "254" + phone[1:]
    elif phone.startswith(("7", "1")):
        phone = "254" + phone

    if (
        len(phone) != 12
        or not phone.isdigit()
        or not phone.startswith(("2547", "2541"))
    ):
        raise ValueError(
            "Enter a valid Kenyan M-Pesa mobile number."
        )

    return phone


def generate_mpesa_password(shortcode, passkey, timestamp):
    """Generate the Daraja password."""

    password_string = shortcode + passkey + timestamp

    return base64.b64encode(
        password_string.encode("utf-8")
    ).decode("utf-8")


def validate_mpesa_amount(amount):
    """Accept positive whole-number KES amounts only."""

    try:
        amount = Decimal(str(amount))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Enter a valid payment amount.") from None

    if not amount.is_finite() or amount <= 0:
        raise ValueError(
            "Payment amount must be greater than zero."
        )

    if amount != amount.to_integral_value():
        raise ValueError(
            "M-Pesa transport payments must be whole-number KES amounts."
        )

    return int(amount)


def get_mpesa_timestamp():
    """Generate a timestamp using the Nairobi timezone."""

    return datetime.now(
        ZoneInfo("Africa/Nairobi")
    ).strftime("%Y%m%d%H%M%S")


def initiate_stk_push(phone_number, amount, account_reference):
    """Send an M-Pesa STK Push request."""

    if not settings.MPESA_PASSKEY or not settings.MPESA_BUSINESS_SHORTCODE:
        raise ValueError("M-Pesa shortcode or passkey is missing.")

    if not settings.MPESA_CALLBACK_URL:
        raise ValueError("M-Pesa callback URL is not configured.")

    amount = validate_mpesa_amount(amount)
    phone = format_mpesa_phone(phone_number)

    shortcode = str(settings.MPESA_BUSINESS_SHORTCODE)
    timestamp = get_mpesa_timestamp()

    password = generate_mpesa_password(
        shortcode,
        settings.MPESA_PASSKEY,
        timestamp
    )

    payload = {
        "BusinessShortCode": shortcode,
        "Password": password,
        "Timestamp": timestamp,
        "TransactionType": "CustomerPayBillOnline",
        "Amount": amount,
        "PartyA": phone,
        "PartyB": shortcode,
        "PhoneNumber": phone,
        "CallBackURL": settings.MPESA_CALLBACK_URL,
        "AccountReference": str(account_reference)[:12],
        "TransactionDesc": "MediBridge Transport",
    }

    access_token = get_mpesa_access_token()

    url = (
        f"{settings.MPESA_BASE_URL}"
        "/mpesa/stkpush/v1/processrequest"
    )

    request = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))

    except HTTPError as error:
        raise RuntimeError(
            f"Daraja STK Push failed with HTTP status {error.code}."
        ) from None

    except URLError:
        raise RuntimeError(
            "Could not connect to Safaricom Daraja."
        ) from None


def query_stk_push(checkout_request_id):
    """Query the status of an M-Pesa STK Push transaction."""

    if not settings.MPESA_PASSKEY or not settings.MPESA_BUSINESS_SHORTCODE:
        raise ValueError("M-Pesa shortcode or passkey is missing.")

    if not checkout_request_id:
        raise ValueError("Checkout Request ID is required.")

    shortcode = str(settings.MPESA_BUSINESS_SHORTCODE)
    timestamp = get_mpesa_timestamp()

    password = generate_mpesa_password(
        shortcode,
        settings.MPESA_PASSKEY,
        timestamp
    )

    payload = {
        "BusinessShortCode": shortcode,
        "Password": password,
        "Timestamp": timestamp,
        "CheckoutRequestID": checkout_request_id,
    }

    access_token = get_mpesa_access_token()

    url = (
        f"{settings.MPESA_BASE_URL}"
        "/mpesa/stkpushquery/v1/query"
    )

    request = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))

    except HTTPError as error:
        raise RuntimeError(
            f"Daraja STK Query failed with HTTP status {error.code}."
        ) from None

    except URLError:
        raise RuntimeError(
            "Could not connect to Safaricom Daraja."
        ) from None

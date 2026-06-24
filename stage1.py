import requests
from datetime import datetime
import heapq

# =========================
# CONFIG
# =========================
AUTH_URL = "http://4.224.186.213/evaluation-service/auth"
NOTIFICATIONS_URL = "http://4.224.186.213/evaluation-service/notifications"
TOP_N = 10

AUTH_PAYLOAD = {
    "email": "thiruvishnu55@gmail.com",
    "name": "vishnu",
    "rollNo": "810423205186",
    "accessCode": "QWJuFf",
    "clientID": "56533244-78c4-42f8-a69e-bd4aeaa3bd4c",
    "clientSecret": "qfRvGCRdFpAWtMYA"
}

TYPE_WEIGHT = {
    "placement": 3,
    "result": 2,
    "event": 1
}

# =========================
# HELPERS
# =========================
def parse_datetime(date_str):
    """
    Converts '2026-06-23 09:46:51' into datetime object
    """
    try:
        return datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
    except:
        return datetime(1970, 1, 1)


def get_type_weight(notification_type):
    return TYPE_WEIGHT.get(str(notification_type).lower(), 0)


def get_recency_score(timestamp_str):
    dt = parse_datetime(timestamp_str)
    return int(dt.timestamp())


def calculate_priority(notification):
    ntype = notification.get("Type", "")
    timestamp = notification.get("Timestamp", "")

    weight = get_type_weight(ntype)
    recency = get_recency_score(timestamp)

    # type importance + recency
    score = weight * 10**12 + recency
    return score


# =========================
# AUTH + API
# =========================
def get_access_token():
    return "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJNYXBDbGFpbXMiOnsiYXVkIjoiaHR0cDovLzIwLjI0NC41Ni4xNDQvZXZhbHVhdGlvbi1zZXJ2aWNlIiwiZW1haWwiOiJ0aGlydXZpc2hudTU1QGdtYWlsLmNvbSIsImV4cCI6MTc4MjI4MTg4MCwiaWF0IjoxNzgyMjgwOTgwLCJpc3MiOiJBZmZvcmQgTWVkaWNhbCBUZWNobm9sb2dpZXMgUHJpdmF0ZSBMaW1pdGVkIiwianRpIjoiOGNjOWM4MzQtMjE1YS00MWI4LTk1ZjEtNGZhMWQ1Y2FkZmU0IiwibG9jYWxlIjoiZW4tSU4iLCJuYW1lIjoidmlzaG51Iiwic3ViIjoiZjY1MzMyNDQtNzhjNC00MmY4LWE2OWUtYmQ0YWVhYTNiZDRjIn0sImVtYWlsIjoidGhpcnV2aXNobnU1NUBnbWFpbC5jb20iLCJuYW1lIjoidmlzaG51Iiwicm9sbE5vIjoiODEwNDIzMjA1MTg2IiwiYWNjZXNzQ29kZSI6IlFXSnVGZiIsImNsaWVudElEIjoiZjY1MzMyNDQtNzhjNC00MmY4LWE2OWUtYmQ0YWVhYTNiZDRjIiwiY2xpZW50U2VjcmV0IjoicWZSdkdDUmRGcEFXdE1ZQSJ9.vpKhtCcv-opCAbzcMR1wTvNh0H0TBNAPXtpDv91W_LE"
def fetch_notifications(token):
    headers = {
        "Authorization": f"Bearer {token}"
    }

    response = requests.get(NOTIFICATIONS_URL, headers=headers)
    response.raise_for_status()
    data = response.json()

    if isinstance(data, dict) and "notifications" in data:
        return data["notifications"]

    return []


# =========================
# TOP N LOGIC
# =========================
def get_top_notifications(notifications, top_n=10):
    heap = []

    for notification in notifications:
        score = calculate_priority(notification)
        item = (score, notification)

        if len(heap) < top_n:
            heapq.heappush(heap, item)
        else:
            if score > heap[0][0]:
                heapq.heapreplace(heap, item)

    top_notifications = sorted(heap, key=lambda x: x[0], reverse=True)
    return [item[1] for item in top_notifications]


def print_top_notifications(top_notifications):
    print("\n===== TOP PRIORITY NOTIFICATIONS =====\n")

    if not top_notifications:
        print("No notifications found.")
        return

    for idx, n in enumerate(top_notifications, start=1):
        nid = n.get("ID", "N/A")
        ntype = n.get("Type", "N/A")
        message = n.get("Message", "No message")
        timestamp = n.get("Timestamp", "N/A")

        print(f"{idx}. ID        : {nid}")
        print(f"   Type      : {ntype}")
        print(f"   Message   : {message}")
        print(f"   Timestamp : {timestamp}")
        print(f"   Score     : {calculate_priority(n)}")
        print("-" * 60)


def main():
    try:
        print("Getting access token...")
        token = get_access_token()

        if not token:
            print("Failed to get access token.")
            return

        print("Fetching notifications...")
        notifications = fetch_notifications(token)

        print(f"Total notifications fetched: {len(notifications)}")

        top_notifications = get_top_notifications(notifications, TOP_N)
        print_top_notifications(top_notifications)

    except requests.exceptions.RequestException as e:
        print("API Error:", e)
    except Exception as e:
        print("Unexpected Error:", e)


if __name__ == "__main__":
    main()
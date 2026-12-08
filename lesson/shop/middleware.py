import time
from datetime import datetime
from pathlib import Path

# Log faylining yo'li (lesson/requests.log)
LOG_FILE = Path(__file__).resolve().parent.parent / 'requests.log'

class RequestTimeMiddleware:
    """
    Custom Middleware:
    1. Terminalga chiqaradi (print)
    2. requests.log fayliga yozib saqlab boradi
    3. Brauzer Response sarlavhasiga (X-Execution-Time-Ms) qo'shadi
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start_time = time.time()

        # So'rovni bajarish
        response = self.get_response(request)

        # Vaqtni hisoblash
        duration = time.time() - start_time
        duration_ms = duration * 1000

        # Vaqt formati
        now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_line = f"[{now_str}] {request.method} {request.path} -> {response.status_code} ({duration_ms:.2f} ms)"

        # 1-USUL: Terminalga chiqarish
        print(f"⏱️ {log_line}")

        # 2-USUL: requests.log fayliga doimiy saqlab borish
        try:
            with open(LOG_FILE, 'a', encoding='utf-8') as f:
                f.write(log_line + '\n')
        except Exception:
            pass

        # 3-USUL: Brauzer F12 (Network) da ko'rinishi uchun HTTP Headerga qo'shish
        response['X-Execution-Time-Ms'] = f"{duration_ms:.2f}"

        return response

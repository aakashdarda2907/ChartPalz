from django.utils import timezone
from django.conf import settings
from django.shortcuts import render
from datetime import timedelta
from .models import BlockedIP

class BotBlockerMiddleware:
    MAX_REQUESTS_PER_MINUTE = 100
    COOLDOWN_MINUTES = 15
    BAD_UA_KEYWORDS = [
        "facebookexternalhit", "facebot", "twitterbot", "discordbot", 
        "whatsapp", "crawler", "scraper", "preview",
    ]

    def __init__(self, get_response):
        self.get_response = get_response
        self.manual_blocked_ips = set(getattr(settings, "BLOCKED_IPS", []))

    def __call__(self, request):
        path = request.path

        if path.startswith("/static/") or path.startswith("/media/") or path.startswith("/admin/"):
            return self.get_response(request)

        ip = self.get_client_ip(request)
        ua = (request.META.get("HTTP_USER_AGENT") or "").lower()

        if not ip:
            return self.get_response(request)

        now = timezone.now()

        if ip in self.manual_blocked_ips:
            return render(request, "too_many_attempts.html", status=403)

        block, _ = BlockedIP.objects.get_or_create(ip=ip)

        if block.permanently_blocked:
            return render(request, "too_many_attempts.html", status=403)

        if block.blocked_until and block.blocked_until > now:
            return render(request, "too_many_attempts.html", status=429)

        current_window = now.replace(second=0, microsecond=0)

        if block.window_start != current_window:
            block.window_start = current_window
            block.request_count = 1
        else:
            block.request_count += 1

        block.last_seen = now

        if block.request_count > self.MAX_REQUESTS_PER_MINUTE:
            block.blocked_until = now + timedelta(minutes=self.COOLDOWN_MINUTES)
            block.save()
            return render(request, "too_many_attempts.html", status=429)

        if any(bad in ua for bad in self.BAD_UA_KEYWORDS):
            block.permanently_blocked = True
            block.save()
            return render(request, "too_many_attempts.html", status=403)

        block.save()
        return self.get_response(request)

    @staticmethod
    def get_client_ip(request):
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            return x_forwarded_for.split(",")[0].strip()
        return request.META.get("REMOTE_ADDR")
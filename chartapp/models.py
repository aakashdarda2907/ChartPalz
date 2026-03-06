from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    # Links this profile to the default Django User
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    
    # Preferences and customizations
    watermark_name = models.CharField(max_length=100, blank=True, null=True, help_text="Custom name to appear on chart exports.")
    ui_theme = models.CharField(max_length=20, default='light') 

    def __str__(self):
        return f"{self.user.username}'s Profile"

class Chart(models.Model):
    # Links the chart to a specific user. If user is deleted, their charts are deleted.
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    
    # Chart Details
    title = models.CharField(max_length=200, default="Untitled Chart")
    
    # THIS is where the magic happens. We store the raw steps, NOT the image.
    algorithm_text = models.TextField() 
    
    # Storing customizations specific to this chart
    node_color = models.CharField(max_length=50, default="#c8e6c9") # Default green from your HTML
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} by {self.user.username}"

from django.db import models
from django.contrib.auth.models import User

# ... (Keep your existing UserProfile and Chart models here) ...

class BlockedIP(models.Model):
    ip = models.GenericIPAddressField(unique=True)

    # Permanent ban (ONLY for obvious bots / manual bans)
    permanently_blocked = models.BooleanField(default=False)

    # Temporary rate-limit cooldown
    blocked_until = models.DateTimeField(null=True, blank=True)

    # Per-minute rate limiting
    window_start = models.DateTimeField(null=True, blank=True)
    request_count = models.PositiveIntegerField(default=0)

    # Debug / visibility
    first_seen = models.DateTimeField(auto_now_add=True)
    last_seen = models.DateTimeField(auto_now=True)

    def __str__(self):
        if self.permanently_blocked:
            status = "PERMANENTLY BLOCKED"
        elif self.blocked_until:
            status = f"TEMP BLOCKED until {self.blocked_until}"
        else:
            status = "ACTIVE"
        return f"{self.ip} ({status})"
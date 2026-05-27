from django.db import models
from django.contrib.auth.models import User


class WifiNetwork(models.Model):
    ssid = models.CharField(max_length=255, unique=True)
    signal = models.PositiveIntegerField(help_text="Signal strength in percentage")
    security = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.ssid


class Feedback(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='feedbacks')
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback from {self.user.username} at {self.submitted_at:%Y-%m-%d %H:%M:%S}"


class UserSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sessions')
    login_time = models.DateTimeField(auto_now_add=True)
    logout_time = models.DateTimeField(null=True, blank=True)
    wifi_strength = models.CharField(max_length=50, null=True, blank=True, help_text="Wi-Fi strength at time of login")

    def __str__(self):
        return f"Session for {self.user.username} at {self.login_time:%Y-%m-%d %H:%M:%S}"

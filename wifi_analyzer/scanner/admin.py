from django.contrib import admin
from .models import WifiNetwork, Feedback


@admin.register(WifiNetwork)
class WifiNetworkAdmin(admin.ModelAdmin):
    list_display = ('ssid', 'signal_strength', 'security')
    list_filter = ('security',)
    search_fields = ('ssid',)

    def signal_strength(self, obj):
        # Display signal as a percentage
        return f"{obj.signal}%"
    signal_strength.short_description = "Signal Strength"


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('user', 'submitted_at', 'message_preview')
    search_fields = ('user__username', 'message')
    readonly_fields = ('submitted_at',)

    def message_preview(self, obj):
        # Show first 50 characters of the feedback message
        preview = obj.message[:50]
        if len(obj.message) > 50:
            preview += '...'
        return preview
    message_preview.short_description = "Feedback Message Preview"

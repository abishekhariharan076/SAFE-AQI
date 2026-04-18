package com.airquality.alert.model;

/**
 * Notification channel types.
 */
public enum NotificationChannel {
    EMAIL("Email", "email"),
    PUSH("Push Notification", "push"),
    TELEGRAM("Telegram", "telegram"),
    SMS("SMS", "sms");

    private final String displayName;
    private final String code;

    NotificationChannel(String displayName, String code) {
        this.displayName = displayName;
        this.code = code;
    }

    public String getDisplayName() {
        return displayName;
    }

    public String getCode() {
        return code;
    }
}

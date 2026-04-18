package com.airquality.alert.service;

import com.airquality.alert.model.Alert;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

/**
 * Push notification service.
 *
 * In production, integrate with Firebase Cloud Messaging (FCM)
 * or Apple Push Notification Service (APNS).
 */
@Service
public class PushNotificationService {

    private static final Logger logger = LoggerFactory.getLogger(PushNotificationService.class);

    /**
     * Send push notification for an alert.
     */
    public boolean sendPushNotification(Alert alert) {
        logger.info("[PUSH] Sending push notification for alert: {} (AQI: {})",
                alert.getLocationName(), alert.getAqiValue());

        try {
            // In production, send to FCM/APNS
            // For now, log the notification that would be sent

            String title = buildNotificationTitle(alert);
            String body = buildNotificationBody(alert);

            logger.info("[PUSH] Title: {}", title);
            logger.info("[PUSH] Body: {}", body);
            logger.info("[PUSH] Data: {{ locationId: {}, aqi: {}, level: {} }}",
                    alert.getLocationId(), alert.getAqiValue(), alert.getAlertLevel());

            // Example FCM integration:
            // fcmClient.send(buildFcmMessage(alert));

            return true;
        } catch (Exception e) {
            logger.error("Failed to send push notification: {}", e.getMessage());
            return false;
        }
    }

    /**
     * Send push notification to specific device tokens.
     */
    public boolean sendPushNotification(Alert alert, java.util.List<String> deviceTokens) {
        logger.info("[PUSH] Sending to {} devices for alert {}", deviceTokens.size(), alert.getId());

        for (String token : deviceTokens) {
            try {
                // fcmClient.sendToDevice(token, buildFcmMessage(alert));
                logger.info("[PUSH] Sent to device: {}", maskToken(token));
            } catch (Exception e) {
                logger.error("Failed to send to device {}: {}", token, e.getMessage());
            }
        }

        return true;
    }

    /**
     * Build notification title.
     */
    private String buildNotificationTitle(Alert alert) {
        return switch (alert.getAlertLevel()) {
            case NORMAL -> "Air Quality Update";
            case ADVISORY -> "Air Quality Advisory";
            case WARNING -> "⚠️ Air Quality Warning";
            case CRITICAL -> "🔴 Air Quality Alert";
            case EMERGENCY -> "🚨 EMERGENCY ALERT";
            case HAZARDOUS -> "☣️ HAZARDOUS AIR QUALITY";
        };
    }

    /**
     * Build notification body.
     */
    private String buildNotificationBody(Alert alert) {
        return String.format(
                "%s: AQI %d - %s. %s",
                alert.getLocationName(),
                alert.getAqiValue(),
                alert.getAlertLevel().getDisplayName(),
                getBriefAction(alert)
        );
    }

    private String getBriefAction(Alert alert) {
        return switch (alert.getAlertLevel()) {
            case NORMAL, ADVISORY -> "No action required.";
            case WARNING -> "Limit outdoor activities if sensitive.";
            case CRITICAL -> "Avoid outdoor exertion.";
            case EMERGENCY, HAZARDOUS -> "Stay indoors immediately!";
        };
    }

    /**
     * Mask device token for logging.
     */
    private String maskToken(String token) {
        if (token == null || token.length() < 8) return "***";
        return token.substring(0, 4) + "..." + token.substring(token.length() - 4);
    }
}

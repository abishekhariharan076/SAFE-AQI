package com.airquality.alert.service;

import com.airquality.alert.model.Alert;
import com.airquality.alert.model.NotificationChannel;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

import java.util.List;

/**
 * Main notification service that coordinates sending across all channels.
 */
@Service
public class NotificationService {

    private static final Logger logger = LoggerFactory.getLogger(NotificationService.class);

    private final EmailNotificationService emailService;
    private final TelegramNotificationService telegramService;
    private final PushNotificationService pushService;

    public NotificationService(
            EmailNotificationService emailService,
            TelegramNotificationService telegramService,
            PushNotificationService pushService) {
        this.emailService = emailService;
        this.telegramService = telegramService;
        this.pushService = pushService;
    }

    /**
     * Send notifications for an alert across all configured channels.
     *
     * @param alert The alert to send notifications for
     * @return List of channels that were successfully sent
     */
    public List<NotificationChannel> sendAlertNotifications(Alert alert) {
        logger.info("Sending alert notifications for alert: {} (AQI: {}, Level: {})",
                alert.getLocationName(), alert.getAqiValue(), alert.getAlertLevel());

        // Determine which channels to use based on alert severity
        List<NotificationChannel> channelsToUse = determineChannels(alert);

        for (NotificationChannel channel : channelsToUse) {
            try {
                boolean sent = sendToChannel(channel, alert);
                if (sent) {
                    alert.addChannelSent(channel);
                    logger.info("Notification sent via {}", channel.getDisplayName());
                }
            } catch (Exception e) {
                logger.error("Failed to send notification via {}: {}", channel, e.getMessage());
            }
        }

        return alert.getChannelsSent();
    }

    /**
     * Determine which notification channels to use based on alert severity.
     */
    private List<NotificationChannel> determineChannels(Alert alert) {
        return switch (alert.getAlertLevel()) {
            case NORMAL -> List.of();
            case ADVISORY -> List.of(NotificationChannel.PUSH);
            case WARNING -> List.of(NotificationChannel.EMAIL, NotificationChannel.PUSH);
            case CRITICAL -> List.of(NotificationChannel.EMAIL, NotificationChannel.PUSH, NotificationChannel.TELEGRAM);
            case EMERGENCY, HAZARDOUS -> List.of(
                    NotificationChannel.EMAIL,
                    NotificationChannel.PUSH,
                    NotificationChannel.TELEGRAM,
                    NotificationChannel.SMS
            );
        };
    }

    /**
     * Send notification to a specific channel.
     */
    private boolean sendToChannel(NotificationChannel channel, Alert alert) {
        return switch (channel) {
            case EMAIL -> emailService.sendAlertEmail(alert);
            case TELEGRAM -> telegramService.sendAlertMessage(alert);
            case PUSH -> pushService.sendPushNotification(alert);
            case SMS -> sendSmsNotification(alert); // Simplified for now
        };
    }

    /**
     * Send SMS notification (placeholder).
     */
    private boolean sendSmsNotification(Alert alert) {
        logger.info("SMS notification would be sent for alert: {}", alert.getId());
        // In production, integrate with Twilio, AWS SNS, etc.
        return true;
    }

    /**
     * Send test notification to verify configuration.
     */
    public boolean sendTestNotification(NotificationChannel channel) {
        Alert testAlert = Alert.create(
                "test_location",
                "Test Location",
                100,
                com.airquality.alert.model.AlertLevel.ADVISORY,
                "This is a test notification"
        );

        try {
            return sendToChannel(channel, testAlert);
        } catch (Exception e) {
            logger.error("Test notification failed: {}", e.getMessage());
            return false;
        }
    }
}

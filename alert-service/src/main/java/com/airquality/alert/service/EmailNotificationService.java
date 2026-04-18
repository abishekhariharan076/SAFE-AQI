package com.airquality.alert.service;

import com.airquality.alert.model.Alert;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.mail.SimpleMailMessage;
import org.springframework.mail.javamail.JavaMailSender;

/**
 * Email notification service.
 *
 * In production, integrate with SendGrid, AWS SES, or SMTP server.
 */
@Service
public class EmailNotificationService {

    private static final Logger logger = LoggerFactory.getLogger(EmailNotificationService.class);

    private final JavaMailSender emailSender;

    @Value("${notification.email.mock:true}")
    private boolean mockMode;

    @Value("${alert.recipient.email:admin@example.com}")
    private String recipientEmail;

    public EmailNotificationService(JavaMailSender emailSender) {
        this.emailSender = emailSender;
    }

    /**
     * Send alert email notification.
     */
    public boolean sendAlertEmail(Alert alert) {
        if (mockMode) {
            logger.info("[MOCK EMAIL] To: {} | Subject: Air Quality Alert - {} | AQI: {}",
                    recipientEmail, alert.getAlertLevel().getDisplayName(), alert.getAqiValue());
            logger.info("[MOCK EMAIL] Body: {}", buildEmailBody(alert));
            return true;
        }

        try {
            logger.info("Sending email to {} for alert {}", recipientEmail, alert.getId());

            SimpleMailMessage message = new SimpleMailMessage();
            message.setTo(recipientEmail);
            message.setSubject("Air Quality Alert - " + alert.getAlertLevel().getDisplayName());
            message.setText(buildEmailBody(alert));
            
            emailSender.send(message);

            return true;
        } catch (Exception e) {
            logger.error("Failed to send email: {}", e.getMessage());
            return false;
        }
    }

    /**
     * Build email body from alert.
     */
    private String buildEmailBody(Alert alert) {
        return String.format("""
                AIR QUALITY ALERT

                Location: %s
                AQI Value: %d
                Alert Level: %s
                Time: %s

                Health Advisory:
                %s

                Recommended Actions:
                - %s
                - Use air filtration at %s setting
                - Monitor air quality updates

                ---
                Air Quality Monitoring System
                """,
                alert.getLocationName(),
                alert.getAqiValue(),
                alert.getAlertLevel().getDisplayName(),
                alert.getCreatedAt(),
                getHealthAdvisory(alert),
                getRecommendedAction(alert),
                alert.getAlertLevel().getRecommendedFiltrationLevel().getDisplayName()
        );
    }

    private String getHealthAdvisory(Alert alert) {
        return switch (alert.getAlertLevel()) {
            case NORMAL -> "Air quality is satisfactory.";
            case ADVISORY -> "Air quality is acceptable for most people.";
            case WARNING -> "Sensitive groups may experience health effects.";
            case CRITICAL -> "Everyone may begin to experience health effects.";
            case EMERGENCY -> "Health alert: everyone may experience serious effects.";
            case HAZARDOUS -> "Emergency conditions. Entire population at risk.";
        };
    }

    private String getRecommendedAction(Alert alert) {
        return switch (alert.getAlertLevel()) {
            case NORMAL, ADVISORY -> "No special actions needed.";
            case WARNING -> "Sensitive groups should limit outdoor exertion.";
            case CRITICAL -> "Avoid prolonged outdoor exertion.";
            case EMERGENCY -> "Stay indoors with air filtration running.";
            case HAZARDOUS -> "EMERGENCY: Stay indoors, do not leave shelter.";
        };
    }
}

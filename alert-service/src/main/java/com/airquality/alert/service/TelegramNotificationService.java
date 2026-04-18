package com.airquality.alert.service;

import com.airquality.alert.model.Alert;
import com.airquality.alert.model.AlertLevel;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Mono;

/**
 * Telegram bot notification service.
 *
 * Send messages via Telegram Bot API.
 */
@Service
public class TelegramNotificationService {

    private static final Logger logger = LoggerFactory.getLogger(TelegramNotificationService.class);

    @Value("${notification.telegram.mock:true}")
    private boolean mockMode;

    @Value("${telegram.bot.token:}")
    private String botToken;

    @Value("${telegram.chat.id:}")
    private String chatId;

    private final WebClient webClient;

    public TelegramNotificationService(WebClient.Builder webClientBuilder) {
        this.webClient = webClientBuilder.baseUrl("https://api.telegram.org").build();
    }

    /**
     * Send alert message via Telegram.
     */
    public boolean sendAlertMessage(Alert alert) {
        if (mockMode || botToken == null || botToken.isEmpty() || chatId == null || chatId.isEmpty()) {
            if (!mockMode) {
                logger.warn("Telegram mockMode is false, but botToken or chatId is missing. Falling back to mock mode.");
            }
            logger.info("[MOCK TELEGRAM] Chat: {} | AQI: {} | Level: {}",
                    (chatId == null || chatId.isEmpty()) ? "not configured" : chatId,
                    alert.getAqiValue(),
                    alert.getAlertLevel().getDisplayName());
            logger.info("[MOCK TELEGRAM] Message: {}", buildTelegramMessage(alert));
            return true;
        }

        try {
            String message = buildTelegramMessage(alert);

            webClient.post()
                    .uri("/bot{token}/sendMessage", botToken)
                    .bodyValue(new TelegramMessageRequest(chatId, message, "HTML"))
                    .retrieve()
                    .bodyToMono(TelegramResponse.class)
                    .block();

            logger.info("Telegram notification sent for alert {}", alert.getId());
            return true;

        } catch (Exception e) {
            logger.error("Failed to send Telegram notification: {}", e.getMessage());
            return false;
        }
    }

    /**
     * Build formatted Telegram message.
     */
    private String buildTelegramMessage(Alert alert) {
        String emoji = getAlertEmoji(alert.getAlertLevel());

        return String.format("""
                %s <b>Air Quality Alert</b> %s

                📍 <b>Location:</b> %s
                📊 <b>AQI:</b> %d
                ⚠️ <b>Level:</b> %s

                %s

                🔧 <b>Filtration:</b> %s
                """,
                emoji, emoji,
                alert.getLocationName(),
                alert.getAqiValue(),
                alert.getAlertLevel().getDisplayName(),
                getBriefAdvisory(alert),
                alert.getAlertLevel().getRecommendedFiltrationLevel().getEmoji() + " " +
                    alert.getAlertLevel().getRecommendedFiltrationLevel().getDisplayName()
        );
    }

    private String getAlertEmoji(AlertLevel level) {
        return switch (level) {
            case NORMAL -> "✅";
            case ADVISORY -> "ℹ️";
            case WARNING -> "⚠️";
            case CRITICAL -> "🔴";
            case EMERGENCY -> "🚨";
            case HAZARDOUS -> "☣️";
        };
    }

    private String getBriefAdvisory(Alert alert) {
        return switch (alert.getAlertLevel()) {
            case NORMAL -> "Air quality is good. Enjoy outdoor activities!";
            case ADVISORY -> "Air quality is acceptable. Sensitive individuals should consider limiting prolonged outdoor exertion.";
            case WARNING -> "Members of sensitive groups may experience health effects. Limit outdoor activities.";
            case CRITICAL -> "Everyone may begin to experience health effects. Avoid outdoor exertion.";
            case EMERGENCY -> "Health alert! Stay indoors with air filtration running.";
            case HAZARDOUS -> "EMERGENCY! Entire population at risk. Seek shelter immediately.";
        };
    }

    // Inner classes for Telegram API
    private record TelegramMessageRequest(String chat_id, String text, String parse_mode) {}
    private record TelegramResponse(boolean ok, int message_id) {}
}

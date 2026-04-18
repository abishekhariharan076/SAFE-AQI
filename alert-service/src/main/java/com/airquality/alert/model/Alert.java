package com.airquality.alert.model;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/**
 * Alert entity representing an AQI-based alert.
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class Alert {

    private String id;
    private String locationId;
    private String locationName;
    private int aqiValue;
    private AlertLevel alertLevel;
    private String message;
    private List<NotificationChannel> channelsSent;
    private boolean acknowledged;
    private Instant acknowledgedAt;
    private String acknowledgedBy;
    private Instant createdAt;
    private Instant updatedAt;

    /**
     * Create a new alert with default values.
     */
    public static Alert create(String locationId, String locationName, int aqiValue, AlertLevel level, String message) {
        return Alert.builder()
                .id(UUID.randomUUID().toString())
                .locationId(locationId)
                .locationName(locationName)
                .aqiValue(aqiValue)
                .alertLevel(level)
                .message(message)
                .channelsSent(new ArrayList<>())
                .acknowledged(false)
                .createdAt(Instant.now())
                .updatedAt(Instant.now())
                .build();
    }

    /**
     * Add a notification channel to the sent list.
     */
    public void addChannelSent(NotificationChannel channel) {
        if (this.channelsSent == null) {
            this.channelsSent = new ArrayList<>();
        }
        this.channelsSent.add(channel);
    }

    /**
     * Acknowledge this alert.
     */
    public void acknowledge(String acknowledgedBy) {
        this.acknowledged = true;
        this.acknowledgedAt = Instant.now();
        this.acknowledgedBy = acknowledgedBy;
        this.updatedAt = Instant.now();
    }
}

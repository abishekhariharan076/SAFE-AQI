package com.airquality.alert.dto;

import com.airquality.alert.model.AlertLevel;
import com.airquality.alert.model.FiltrationLevel;
import com.airquality.alert.model.NotificationChannel;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.Instant;
import java.util.List;

/**
 * Response DTO for alert operations.
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class AlertResponse {

    private String id;
    private String locationId;
    private String locationName;
    private int aqiValue;
    private Integer predictedAqi;
    private AlertLevel alertLevel;
    private String message;
    private List<NotificationChannel> channelsSent;
    private FiltrationLevel recommendedFiltration;
    private boolean alertTriggered;
    private boolean acknowledged;
    private Instant createdAt;

    /**
     * Convert entity to response DTO.
     */
    public static AlertResponse fromAlert(com.airquality.alert.model.Alert alert, Integer predictedAqi) {
        return AlertResponse.builder()
                .id(alert.getId())
                .locationId(alert.getLocationId())
                .locationName(alert.getLocationName())
                .aqiValue(alert.getAqiValue())
                .predictedAqi(predictedAqi)
                .alertLevel(alert.getAlertLevel())
                .message(alert.getMessage())
                .channelsSent(alert.getChannelsSent())
                .recommendedFiltration(alert.getAlertLevel().getRecommendedFiltrationLevel())
                .alertTriggered(alert.getAlertLevel() != AlertLevel.NORMAL)
                .acknowledged(alert.isAcknowledged())
                .createdAt(alert.getCreatedAt())
                .build();
    }
}

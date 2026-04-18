package com.airquality.alert.service;

import com.airquality.alert.dto.AlertRequest;
import com.airquality.alert.dto.AlertResponse;
import com.airquality.alert.model.Alert;
import com.airquality.alert.model.AlertLevel;
import com.airquality.alert.repository.AlertRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.stream.Collectors;

/**
 * Main alert service for evaluating AQI and managing alerts.
 */
@Service
public class AlertService {

    private static final Logger logger = LoggerFactory.getLogger(AlertService.class);

    private final AlertRepository repository;
    private final NotificationService notificationService;

    public AlertService(AlertRepository repository, NotificationService notificationService) {
        this.repository = repository;
        this.notificationService = notificationService;
    }

    /**
     * Evaluate AQI reading and trigger alerts if necessary.
     */
    public AlertResponse evaluateAndAlert(AlertRequest request) {
        logger.info("Evaluating alert for location {} (AQI: {})",
                request.getLocationName(), request.getAqiValue());

        // Determine alert level
        AlertLevel level = AlertLevel.fromAqi(request.getAqiValue());

        // Check if alert should be triggered
        boolean shouldAlert = level != AlertLevel.NORMAL || request.getForceAlert();

        if (!shouldAlert) {
            logger.info("No alert needed - AQI is in NORMAL range");
            return createNoAlertResponse(request);
        }

        // Create alert
        Alert alert = Alert.create(
                request.getLocationId(),
                request.getLocationName(),
                request.getAqiValue(),
                level,
                buildAlertMessage(request, level)
        );

        // Send notifications
        notificationService.sendAlertNotifications(alert);

        // Save alert
        repository.save(alert);

        logger.info("Alert created: {} (Level: {})", alert.getId(), level);

        return AlertResponse.fromAlert(alert, request.getPredictedAqi());
    }

    /**
     * Get alert by ID.
     */
    public AlertResponse getAlert(String id) {
        return repository.findById(id)
                .map(alert -> AlertResponse.fromAlert(alert, null))
                .orElse(null);
    }

    /**
     * Get all alerts.
     */
    public List<AlertResponse> getAllAlerts() {
        return repository.findAll().stream()
                .map(alert -> AlertResponse.fromAlert(alert, null))
                .collect(Collectors.toList());
    }

    /**
     * Get active (unacknowledged) alerts.
     */
    public List<AlertResponse> getActiveAlerts() {
        return repository.findActiveAlerts().stream()
                .map(alert -> AlertResponse.fromAlert(alert, null))
                .collect(Collectors.toList());
    }

    /**
     * Acknowledge an alert.
     */
    public boolean acknowledgeAlert(String id, String acknowledgedBy) {
        return repository.findById(id)
                .map(alert -> {
                    alert.acknowledge(acknowledgedBy);
                    repository.save(alert);
                    logger.info("Alert {} acknowledged by {}", id, acknowledgedBy);
                    return true;
                })
                .orElse(false);
    }

    /**
     * Dismiss/close an alert.
     */
    public boolean dismissAlert(String id) {
        boolean deleted = repository.delete(id);
        if (deleted) {
            logger.info("Alert {} dismissed", id);
        }
        return deleted;
    }

    /**
     * Get alerts by location.
     */
    public List<AlertResponse> getAlertsByLocation(String locationId) {
        return repository.findByLocationId(locationId).stream()
                .map(alert -> AlertResponse.fromAlert(alert, null))
                .collect(Collectors.toList());
    }

    /**
     * Get recent alerts.
     */
    public List<AlertResponse> getRecentAlerts(int hours) {
        return repository.findRecent(hours).stream()
                .map(alert -> AlertResponse.fromAlert(alert, null))
                .collect(Collectors.toList());
    }

    /**
     * Get alert statistics.
     */
    public AlertStats getStats() {
        return new AlertStats(
                repository.count(),
                repository.findUnacknowledged().size(),
                repository.findActiveAlerts().size()
        );
    }

    /**
     * Build alert message based on level.
     */
    private String buildAlertMessage(AlertRequest request, AlertLevel level) {
        String base = String.format(
                "Air quality in %s is %s with AQI of %d.",
                request.getLocationName(),
                level.getDisplayName().toLowerCase(),
                request.getAqiValue()
        );

        if (request.getPredictedAqi() != null) {
            base += String.format(" Predicted to reach %d in coming hours.", request.getPredictedAqi());
        }

        return base;
    }

    /**
     * Create response when no alert is triggered.
     */
    private AlertResponse createNoAlertResponse(AlertRequest request) {
        return AlertResponse.builder()
                .locationId(request.getLocationId())
                .locationName(request.getLocationName())
                .aqiValue(request.getAqiValue())
                .predictedAqi(request.getPredictedAqi())
                .alertLevel(AlertLevel.NORMAL)
                .message("Air quality is in normal range. No alert needed.")
                .alertTriggered(false)
                .build();
    }

    /**
     * Alert statistics DTO.
     */
    public record AlertStats(int total, int unacknowledged, int active) {}
}

package com.airquality.alert.repository;

import com.airquality.alert.model.Alert;
import com.airquality.alert.model.AlertLevel;
import org.springframework.stereotype.Repository;

import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import java.util.stream.Collectors;

/**
 * In-memory repository for alerts.
 *
 * In production, this would connect to a database.
 */
@Repository
public class AlertRepository {

    private final Map<String, Alert> alerts = new ConcurrentHashMap<>();

    /**
     * Save an alert.
     */
    public Alert save(Alert alert) {
        alerts.put(alert.getId(), alert);
        return alert;
    }

    /**
     * Find alert by ID.
     */
    public Optional<Alert> findById(String id) {
        return Optional.ofNullable(alerts.get(id));
    }

    /**
     * Find all alerts for a location.
     */
    public List<Alert> findByLocationId(String locationId) {
        return alerts.values().stream()
                .filter(a -> a.getLocationId().equals(locationId))
                .collect(Collectors.toList());
    }

    /**
     * Find all unacknowledged alerts.
     */
    public List<Alert> findUnacknowledged() {
        return alerts.values().stream()
                .filter(a -> !a.isAcknowledged())
                .collect(Collectors.toList());
    }

    /**
     * Find active alerts (unacknowledged, severity >= WARNING).
     */
    public List<Alert> findActiveAlerts() {
        return alerts.values().stream()
                .filter(a -> !a.isAcknowledged())
                .filter(a -> a.getAlertLevel().getSeverity() >= AlertLevel.WARNING.getSeverity())
                .collect(Collectors.toList());
    }

    /**
     * Find alerts by level.
     */
    public List<Alert> findByLevel(AlertLevel level) {
        return alerts.values().stream()
                .filter(a -> a.getAlertLevel() == level)
                .collect(Collectors.toList());
    }

    /**
     * Get all alerts sorted by creation time.
     */
    public List<Alert> findAll() {
        return new ArrayList<>(alerts.values());
    }

    /**
     * Get recent alerts (last N hours).
     */
    public List<Alert> findRecent(int hours) {
        Instant cutoff = Instant.now().minusSeconds(hours * 3600L);
        return alerts.values().stream()
                .filter(a -> a.getCreatedAt().isAfter(cutoff))
                .collect(Collectors.toList());
    }

    /**
     * Delete an alert.
     */
    public boolean delete(String id) {
        return alerts.remove(id) != null;
    }

    /**
     * Clear all alerts.
     */
    public void clear() {
        alerts.clear();
    }

    /**
     * Get alert count.
     */
    public int count() {
        return alerts.size();
    }
}

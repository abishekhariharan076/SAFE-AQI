package com.airquality.alert.controller;

import com.airquality.alert.dto.AlertRequest;
import com.airquality.alert.dto.AlertResponse;
import com.airquality.alert.service.AlertService;
import jakarta.validation.Valid;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/**
 * REST Controller for alert operations.
 */
@RestController
@RequestMapping("/api/alerts")
@CrossOrigin(origins = "*")
public class AlertController {

    private static final Logger logger = LoggerFactory.getLogger(AlertController.class);

    private final AlertService alertService;

    public AlertController(AlertService alertService) {
        this.alertService = alertService;
    }

    /**
     * Evaluate AQI and trigger alerts if necessary.
     */
    @PostMapping("/evaluate")
    public ResponseEntity<AlertResponse> evaluateAlert(
            @Valid @RequestBody AlertRequest request) {
        logger.info("POST /evaluate - Location: {}", request.getLocationName());
        AlertResponse response = alertService.evaluateAndAlert(request);
        return ResponseEntity.ok(response);
    }

    /**
     * Get all alerts.
     */
    @GetMapping
    public ResponseEntity<List<AlertResponse>> getAllAlerts() {
        return ResponseEntity.ok(alertService.getAllAlerts());
    }

    /**
     * Get active (unacknowledged) alerts.
     */
    @GetMapping("/active")
    public ResponseEntity<List<AlertResponse>> getActiveAlerts() {
        return ResponseEntity.ok(alertService.getActiveAlerts());
    }

    /**
     * Get alert by ID.
     */
    @GetMapping("/{id}")
    public ResponseEntity<AlertResponse> getAlert(@PathVariable String id) {
        AlertResponse response = alertService.getAlert(id);
        if (response == null) {
            return ResponseEntity.notFound().build();
        }
        return ResponseEntity.ok(response);
    }

    /**
     * Get alerts by location.
     */
    @GetMapping("/location/{locationId}")
    public ResponseEntity<List<AlertResponse>> getAlertsByLocation(
            @PathVariable String locationId) {
        return ResponseEntity.ok(alertService.getAlertsByLocation(locationId));
    }

    /**
     * Acknowledge an alert.
     */
    @PostMapping("/{id}/acknowledge")
    public ResponseEntity<Void> acknowledgeAlert(
            @PathVariable String id,
            @RequestParam String acknowledgedBy) {
        boolean success = alertService.acknowledgeAlert(id, acknowledgedBy);
        return success ? ResponseEntity.ok().build() : ResponseEntity.notFound().build();
    }

    /**
     * Dismiss/close an alert.
     */
    @DeleteMapping("/{id}")
    public ResponseEntity<Void> dismissAlert(@PathVariable String id) {
        boolean success = alertService.dismissAlert(id);
        return success ? ResponseEntity.ok().build() : ResponseEntity.notFound().build();
    }

    /**
     * Get alert statistics.
     */
    @GetMapping("/stats")
    public ResponseEntity<AlertService.AlertStats> getStats() {
        return ResponseEntity.ok(alertService.getStats());
    }

    /**
     * Get recent alerts.
     */
    @GetMapping("/recent")
    public ResponseEntity<List<AlertResponse>> getRecentAlerts(
            @RequestParam(defaultValue = "24") int hours) {
        return ResponseEntity.ok(alertService.getRecentAlerts(hours));
    }
}

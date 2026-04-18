package com.airquality.alert.controller;

import com.airquality.alert.dto.FiltrationCommand;
import com.airquality.alert.dto.FiltrationStatus;
import com.airquality.alert.service.FiltrationControlService;
import jakarta.validation.Valid;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/**
 * REST Controller for filtration control operations.
 */
@RestController
@RequestMapping("/api/filtration")
@CrossOrigin(origins = "*")
public class FiltrationController {

    private static final Logger logger = LoggerFactory.getLogger(FiltrationController.class);

    private final FiltrationControlService filtrationService;

    public FiltrationController(FiltrationControlService filtrationService) {
        this.filtrationService = filtrationService;
    }

    /**
     * Get filtration status for a location.
     */
    @GetMapping("/status/{locationId}")
    public ResponseEntity<FiltrationStatus> getStatus(
            @PathVariable String locationId,
            @RequestParam(defaultValue = "Unknown") String locationName) {
        FiltrationStatus status = filtrationService.getStatus(locationId, locationName);
        return ResponseEntity.ok(status);
    }

    /**
     * Get status for all locations.
     */
    @GetMapping("/status")
    public ResponseEntity<List<FiltrationStatus>> getAllStatuses() {
        return ResponseEntity.ok(filtrationService.getAllStatuses());
    }

    /**
     * Set manual filtration control.
     */
    @PostMapping("/manual")
    public ResponseEntity<FiltrationStatus> setManualFiltration(
            @Valid @RequestBody FiltrationCommand command) {
        logger.info("POST /manual - Location: {}, Level: {}",
                command.getLocationId(), command.getLevel());
        FiltrationStatus status = filtrationService.setManualFiltration(command);
        return ResponseEntity.ok(status);
    }

    /**
     * Enable/disable auto mode globally.
     */
    @PostMapping("/auto-mode")
    public ResponseEntity<Void> setAutoMode(
            @RequestParam boolean enabled) {
        filtrationService.setAutoMode(enabled);
        logger.info("Auto mode set to: {}", enabled);
        return ResponseEntity.ok().build();
    }

    /**
     * Update filtration based on AQI (called by backend scheduler).
     */
    @PostMapping("/update")
    public ResponseEntity<FiltrationStatus> updateFiltration(
            @RequestParam String locationId,
            @RequestParam String locationName,
            @RequestParam int aqiValue,
            @RequestParam(required = false) Integer predictedAqi) {
        logger.info("POST /update - Location: {}, AQI: {}, Predicted: {}",
                locationName, aqiValue, predictedAqi);
        FiltrationStatus status = filtrationService.updateFiltration(
                locationId, locationName, aqiValue, predictedAqi);
        return ResponseEntity.ok(status);
    }
}

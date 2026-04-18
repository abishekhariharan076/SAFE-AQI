package com.airquality.alert.service;

import com.airquality.alert.dto.FiltrationCommand;
import com.airquality.alert.dto.FiltrationStatus;
import com.airquality.alert.model.AlertLevel;
import com.airquality.alert.model.FiltrationLevel;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.time.Instant;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Service for automated filtration control.
 *
 * Simulates controlling air filtration systems based on AQI levels.
 */
@Service
public class FiltrationControlService {

    private static final Logger logger = LoggerFactory.getLogger(FiltrationControlService.class);

    @Value("${filtration.auto.enabled:true}")
    private boolean autoModeEnabled;

    // In-memory state for each location
    private final Map<String, FiltrationState> locationStates = new ConcurrentHashMap<>();

    /**
     * Update filtration level based on AQI reading.
     */
    public FiltrationStatus updateFiltration(String locationId, String locationName, int aqiValue, Integer predictedAqi) {
        AlertLevel level = AlertLevel.fromAqi(aqiValue);
        FiltrationLevel recommendedLevel = level.getRecommendedFiltrationLevel();

        FiltrationState state = locationStates.computeIfAbsent(locationId, k -> new FiltrationState());

        FiltrationLevel previousLevel = state.currentLevel;

        // Auto-adjust if enabled
        if (autoModeEnabled) {
            state.currentLevel = recommendedLevel;
            state.lastUpdated = Instant.now();
            state.lastChangeReason = String.format("Auto-adjusted for AQI %d (%s)", aqiValue, level.getDisplayName());
        }

        state.currentAqi = aqiValue;
        state.predictedAqi = predictedAqi;

        // Log change if level changed
        if (previousLevel != state.currentLevel) {
            logger.info("Filtration changed for {}: {} -> {}",
                    locationName, previousLevel, state.currentLevel);
        }

        return buildStatus(locationId, locationName, state, recommendedLevel);
    }

    /**
     * Manual filtration control override.
     */
    public FiltrationStatus setManualFiltration(FiltrationCommand command) {
        FiltrationState state = locationStates.computeIfAbsent(command.getLocationId(), k -> new FiltrationState());

        state.currentLevel = command.getLevel() != null ? command.getLevel() : FiltrationLevel.MEDIUM;
        state.autoMode = command.getAutoMode() != null ? command.getAutoMode() : false;
        state.lastUpdated = Instant.now();
        state.lastChangeReason = command.getReason() != null ? command.getReason() : "Manual override";

        logger.info("Manual filtration set for {}: {} (Auto: {})",
                command.getLocationId(), state.currentLevel, state.autoMode);

        return buildStatus(
                command.getLocationId(),
                "Manual Location",
                state,
                state.currentLevel
        );
    }

    /**
     * Get current filtration status for a location.
     */
    public FiltrationStatus getStatus(String locationId, String locationName) {
        FiltrationState state = locationStates.get(locationId);
        if (state == null) {
            return FiltrationStatus.builder()
                    .locationId(locationId)
                    .locationName(locationName)
                    .currentLevel(FiltrationLevel.OFF)
                    .recommendedLevel(FiltrationLevel.OFF)
                    .autoMode(true)
                    .currentAqi(0)
                    .lastUpdated(Instant.now())
                    .build();
        }

        AlertLevel level = AlertLevel.fromAqi(state.currentAqi);
        return buildStatus(locationId, locationName, state, level.getRecommendedFiltrationLevel());
    }

    /**
     * Get status for all locations.
     */
    public java.util.List<FiltrationStatus> getAllStatuses() {
        return locationStates.entrySet().stream()
                .map(entry -> {
                    String locationId = entry.getKey();
                    FiltrationState state = entry.getValue();
                    AlertLevel level = AlertLevel.fromAqi(state.currentAqi);
                    return buildStatus(locationId, "Location " + locationId, state, level.getRecommendedFiltrationLevel());
                })
                .toList();
    }

    /**
     * Enable/disable auto mode.
     */
    public void setAutoMode(boolean enabled) {
        autoModeEnabled = enabled;
        logger.info("Filtration auto mode: {}", enabled ? "ENABLED" : "DISABLED");
    }

    /**
     * Build status DTO.
     */
    private FiltrationStatus buildStatus(String locationId, String locationName, FiltrationState state, FiltrationLevel recommended) {
        return FiltrationStatus.builder()
                .locationId(locationId)
                .locationName(locationName)
                .currentLevel(state.currentLevel)
                .recommendedLevel(recommended)
                .autoMode(state.autoMode)
                .currentAqi(state.currentAqi)
                .predictedAqi(state.predictedAqi)
                .estimatedEnergyConsumption(state.currentLevel.getEstimatedEnergyConsumption())
                .lastUpdated(state.lastUpdated)
                .lastChangeReason(state.lastChangeReason)
                .build();
    }

    /**
     * Internal state for a location.
     */
    private static class FiltrationState {
        FiltrationLevel currentLevel = FiltrationLevel.OFF;
        boolean autoMode = true;
        int currentAqi = 0;
        Integer predictedAqi = null;
        Instant lastUpdated = Instant.now();
        String lastChangeReason = "Initial state";
    }
}

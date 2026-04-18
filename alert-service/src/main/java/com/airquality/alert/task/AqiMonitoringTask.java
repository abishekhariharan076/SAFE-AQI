package com.airquality.alert.task;

import com.airquality.alert.dto.AlertRequest;
import com.airquality.alert.service.AlertService;
import com.airquality.alert.service.FiltrationControlService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.web.reactive.function.client.WebClient;

import java.util.List;
import java.util.Map;

/**
 * Scheduled task to monitor AQI and trigger alerts automatically.
 */
@Component
@ConditionalOnProperty(name = "task.aqi-monitoring.enabled", havingValue = "true", matchIfMissing = true)
public class AqiMonitoringTask {

    private static final Logger logger = LoggerFactory.getLogger(AqiMonitoringTask.class);

    @Value("${backend.api.url:http://localhost:8000}")
    private String backendUrl;

    @Value("${monitoring.locations:}")
    private List<String> monitoredLocations;

    private final AlertService alertService;
    private final FiltrationControlService filtrationService;
    private final WebClient webClient;

    public AqiMonitoringTask(AlertService alertService, FiltrationControlService filtrationService) {
        this.alertService = alertService;
        this.filtrationService = filtrationService;
        this.webClient = WebClient.builder().baseUrl(backendUrl).build();
    }

    /**
     * Periodically fetch AQI data and evaluate alerts.
     * Runs every 5 minutes.
     */
    @Scheduled(fixedRateString = "300000") // 5 minutes
    public void monitorAqiAndAlert() {
        logger.info("Running scheduled AQI monitoring task...");

        // Default locations if not configured
        List<String> locations = monitoredLocations;
        if (locations == null || locations.isEmpty()) {
            locations = List.of("loc_001", "loc_002", "loc_003");
        }

        for (String locationId : locations) {
            try {
                fetchAndEvaluate(locationId);
            } catch (Exception e) {
                logger.error("Error monitoring location {}: {}", locationId, e.getMessage());
            }
        }

        logger.info("AQI monitoring task completed");
    }

    /**
     * Fetch AQI data and evaluate for a single location.
     */
    private void fetchAndEvaluate(String locationId) {
        // Fetch current AQI from backend
        Map<String, Object> aqiData;
        try {
            aqiData = webClient.get()
                    .uri("/api/v1/aqi/current?location_id={locationId}", locationId)
                    .retrieve()
                    .bodyToMono(Map.class)
                    .block();
        } catch (Exception e) {
            logger.warn("Failed to fetch AQI for {}: {}", locationId, e.getMessage());
            return;
        }

        if (aqiData == null) {
            logger.warn("No AQI data returned for {}", locationId);
            return;
        }

        // Extract AQI value
        Integer aqiValue = (Integer) aqiData.get("aqi_value");
        String locationName = (String) aqiData.getOrDefault("location_name", locationId);

        if (aqiValue == null) {
            logger.warn("Invalid AQI value for {}", locationId);
            return;
        }

        logger.info("Evaluating AQI for {}: {}", locationName, aqiValue);

        // Create alert request
        AlertRequest request = AlertRequest.builder()
                .locationId(locationId)
                .locationName(locationName)
                .aqiValue(aqiValue)
                .build();

        // Evaluate and trigger alerts
        alertService.evaluateAndAlert(request);

        // Update filtration control
        filtrationService.updateFiltration(locationId, locationName, aqiValue, null);
    }
}

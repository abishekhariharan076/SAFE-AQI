package com.airquality.alert.dto;

import com.airquality.alert.model.FiltrationLevel;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.Instant;

/**
 * Status DTO for filtration system.
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class FiltrationStatus {

    private String locationId;
    private String locationName;
    private FiltrationLevel currentLevel;
    private FiltrationLevel recommendedLevel;
    private boolean autoMode;
    private int currentAqi;
    private Integer predictedAqi;
    private double estimatedEnergyConsumption;
    private Instant lastUpdated;
    private String lastChangeReason;
}

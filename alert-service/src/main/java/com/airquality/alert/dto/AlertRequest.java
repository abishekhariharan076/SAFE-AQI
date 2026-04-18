package com.airquality.alert.dto;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

/**
 * Request DTO for alert evaluation.
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class AlertRequest {

    @NotBlank(message = "Location ID is required")
    private String locationId;

    @NotBlank(message = "Location name is required")
    private String locationName;

    @NotNull(message = "AQI value is required")
    @Min(value = 0, message = "AQI must be between 0 and 500")
    @Max(value = 500, message = "AQI must be between 0 and 500")
    private Integer aqiValue;

    private Integer predictedAqi;

    private Boolean forceAlert = false;
}

package com.airquality.alert.dto;

import com.airquality.alert.model.FiltrationLevel;
import jakarta.validation.constraints.NotBlank;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

/**
 * Command DTO for filtration control.
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class FiltrationCommand {

    @NotBlank(message = "Location ID is required")
    private String locationId;

    private FiltrationLevel level;

    private Boolean autoMode = true;

    private String reason;
}

package com.airquality.alert.model;

/**
 * Alert level enumeration based on AQI severity.
 */
public enum AlertLevel {
    NORMAL("Normal", 0, "#00E400"),
    ADVISORY("Advisory", 1, "#FFFF00"),
    WARNING("Warning", 2, "#FF7E00"),
    CRITICAL("Critical", 3, "#FF0000"),
    EMERGENCY("Emergency", 4, "#8F3F97"),
    HAZARDOUS("Hazardous", 5, "#7E0023");

    private final String displayName;
    private final int severity;
    private final String colorCode;

    AlertLevel(String displayName, int severity, String colorCode) {
        this.displayName = displayName;
        this.severity = severity;
        this.colorCode = colorCode;
    }

    public String getDisplayName() {
        return displayName;
    }

    public int getSeverity() {
        return severity;
    }

    public String getColorCode() {
        return colorCode;
    }

    /**
     * Determine alert level from AQI value.
     */
    public static AlertLevel fromAqi(int aqi) {
        if (aqi <= 50) return NORMAL;
        if (aqi <= 100) return ADVISORY;
        if (aqi <= 150) return WARNING;
        if (aqi <= 200) return CRITICAL;
        if (aqi <= 300) return EMERGENCY;
        return HAZARDOUS;
    }

    /**
     * Get recommended filtration level for this alert level.
     */
    public FiltrationLevel getRecommendedFiltrationLevel() {
        return switch (this) {
            case NORMAL -> FiltrationLevel.OFF;
            case ADVISORY -> FiltrationLevel.LOW;
            case WARNING -> FiltrationLevel.MEDIUM;
            case CRITICAL -> FiltrationLevel.HIGH;
            case EMERGENCY, HAZARDOUS -> FiltrationLevel.MAXIMUM;
        };
    }
}

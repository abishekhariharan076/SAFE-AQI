package com.airquality.alert.model;

/**
 * Filtration intensity levels.
 */
public enum FiltrationLevel {
    OFF("Off", 0, "⭕"),
    LOW("Low", 1, "🌱"),
    MEDIUM("Medium", 2, "💨"),
    HIGH("High", 3, "💨💨"),
    MAXIMUM("Maximum", 4, "🚨💨");

    private final String displayName;
    private final int intensity;
    private final String emoji;

    FiltrationLevel(String displayName, int intensity, String emoji) {
        this.displayName = displayName;
        this.intensity = intensity;
        this.emoji = emoji;
    }

    public String getDisplayName() {
        return displayName;
    }

    public int getIntensity() {
        return intensity;
    }

    public String getEmoji() {
        return emoji;
    }

    /**
     * Get estimated energy consumption (kWh per hour).
     */
    public double getEstimatedEnergyConsumption() {
        return switch (this) {
            case OFF -> 0.0;
            case LOW -> 0.5;
            case MEDIUM -> 1.2;
            case HIGH -> 2.5;
            case MAXIMUM -> 4.0;
        };
    }

    /**
     * Parse from string (case-insensitive).
     */
    public static FiltrationLevel fromString(String value) {
        if (value == null) return MEDIUM;
        try {
            return valueOf(value.toUpperCase());
        } catch (IllegalArgumentException e) {
            return MEDIUM;
        }
    }
}

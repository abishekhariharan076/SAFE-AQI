package com.airquality.alert;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.scheduling.annotation.EnableScheduling;

/**
 * Main Spring Boot Application for Alert Service.
 *
 * Handles AQI-based alerts, notifications, and automated filtration control.
 */
@SpringBootApplication
@EnableScheduling
public class AlertServiceApplication {

    public static void main(String[] args) {
        SpringApplication.run(AlertServiceApplication.class, args);
        System.out.println("===========================================");
        System.out.println("  Air Quality Alert Service Started");
        System.out.println("  Running on port 8081");
        System.out.println("===========================================");
    }
}

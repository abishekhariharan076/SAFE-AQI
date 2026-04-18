# Alert Service - Java Spring Boot

Enterprise-grade alert microservice for AQI-based notifications and automated filtration control.

## Features

- **Rule-based alert evaluation** - Configurable AQI thresholds
- **Multi-channel notifications** - Email, Push, Telegram
- **Automated filtration control** - Dynamic intensity adjustment
- **Alert history & tracking** - Persistent alert logs
- **Health check endpoints** - Service monitoring

## Tech Stack

- Java 17+
- Spring Boot 3.2
- Spring Web
- Spring Scheduler
- Lombok
- REST Client (for API calls)

## Project Structure

```
alert-service/
├── src/main/java/com/airquality/alert/
│   ├── AlertServiceApplication.java
│   ├── config/
│   │   ├── SchedulerConfig.java
│   │   └── RestConfig.java
│   ├── controller/
│   │   ├── AlertController.java
│   │   └── FiltrationController.java
│   ├── model/
│   │   ├── Alert.java
│   │   ├── AlertLevel.java
│   │   ├── FiltrationLevel.java
│   │   └── NotificationChannel.java
│   ├── service/
│   │   ├── AlertService.java
│   │   ├── NotificationService.java
│   │   ├── EmailNotificationService.java
│   │   ├── TelegramNotificationService.java
│   │   └── FiltrationControlService.java
│   ├── repository/
│   │   └── AlertRepository.java (in-memory)
│   └── dto/
│       ├── AlertRequest.java
│       ├── AlertResponse.java
│       └── FiltrationCommand.java
├── src/main/resources/
│   ├── application.properties
│   └── application-dev.properties
├── pom.xml
└── README.md
```

## Quick Start

```bash
cd alert-service

# Build
mvn clean package

# Run
java -jar target/alert-service-1.0.0.jar

# Access health endpoint
curl http://localhost:8081/health
```

## Alert Thresholds

| AQI Range | Alert Level | Actions |
|-----------|-------------|---------|
| 0-50 | Normal | No alert |
| 51-100 | Advisory | Info notification |
| 101-150 | Warning | Email + Push |
| 151-200 | Critical | All channels + Filtration HIGH |
| 201-300 | Emergency | All channels + Filtration MAX |
| 301-500 | Hazardous | Emergency protocols |

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Service health check |
| `/api/alerts/evaluate` | POST | Evaluate AQI and trigger alerts |
| `/api/alerts` | GET | Get all alerts |
| `/api/alerts/{id}/acknowledge` | POST | Acknowledge an alert |
| `/api/filtration/status` | GET | Get current filtration status |
| `/api/filtration/manual` | POST | Manual filtration control |

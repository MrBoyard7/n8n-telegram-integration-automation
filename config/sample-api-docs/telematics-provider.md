# Telematics Provider API Documentation

## Overview

This API allows third-party systems to submit telematics and GPS tracking data.

## Authentication

All API requests require authentication using an **API Key**.

Include the key in the request header:

```
X-API-Key: your-api-key-here
```

Alternatively, **Bearer Token** authentication is supported:

```
Authorization: Bearer <your-token>
```

## Endpoints

### Submit Tracking Position

```
POST /v1/tracking/positions
```

Submit a telematics payload containing device position and vehicle status.

**Request Body:**

| Field      | Type    | Required | Description                    |
|------------|---------|----------|--------------------------------|
| deviceId   | string  | Yes      | Unique device identifier       |
| lat        | float   | Yes      | Latitude in decimal degrees    |
| lng        | float   | Yes      | Longitude in decimal degrees   |
| timestamp  | string  | Yes      | ISO 8601 timestamp             |
| speed      | float   | No       | Speed in km/h                  |
| bearing    | float   | No       | Heading in degrees             |
| altitude   | float   | No       | Altitude in meters             |
| ignition   | boolean | No       | Ignition on/off status         |
| odometer   | float   | No       | Odometer reading in km         |

**Response:** `200 OK` on success, `400 Bad Request` on validation error.

### Get Device Status

```
GET /v1/devices/{deviceId}/status
```

Retrieve the current status of a tracking device.

### Batch Upload

```
POST /v1/tracking/batch
```

Upload multiple position records in a single request.

## Error Codes

| Code | Description              |
|------|--------------------------|
| 400  | Bad Request              |
| 401  | Unauthorized             |
| 403  | Forbidden                |
| 404  | Not Found                |
| 500  | Internal Server Error    |

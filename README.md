# Healthcare Engagement Dashboard

Full-stack app that displays physician messages, provides a search bar to filter by physician ID, and allows classification of each message.

It uses **FastAPI** for the backend, **React** for the frontend, and **SQLite** for storage.  

Includes **unit tests**, **API latency logging**, and a **Dockerfile**.

# Setup

### 1. Create the frontend distribution:
Make sure Node.js and npm are installed.
```bash
cd frontend
npm install
npm run build
cd ..
```
### 2. (Optional) Run pytests:
```bash
cd backend
cp ../frontend/dist ./frontend_dist
python init_db.py
pytest
cd ..
```
### 3. Make sure Docker is running.
For Windows, start Docker Desktop.
### 4. Build the Docker Image:
```bash
docker build -t dashboard .
```
### 5. Deploy the Docker container:
```bash
docker run -p 8000:8000 dashboard
```

# API

## GET `/physicians`
List physicians (with filters for state and specialty).
#### Params
- `state` (optional)
- `specialty` (optional)
#### Example Request
```
GET /physicians?state=NY
```
#### Response
```json
{
    "physicians": [
        {
            "id": 106,
            "npi": "1526478978",
            "first_name": "Jamie",
            "last_name": "Martinez",
            "specialty": "Gastroenterology",
            "state": "NY",
            "consent_opt_in": "True",
            "preferred_channel": "sms"
        }
    ]
}
```

## GET `/messages`
List/filter messages (by physician_id and date range).
#### Params
- `physician_id` (optional)
- `date_start` (optional)
- `date_end` (optional)
#### Example Request
```
GET /messages?physician_id=101&date_start=2025-09-01&date_end=2025-09-30
```
#### Response:
```json
{
    "messages": [
        {
            "id": 10006,
            "physician_id": 101,
            "channel": "email",
            "direction": "inbound",
            "timestamp": "2025-09-07T07:25:32",
            "message_text": "Eligibility for clinical trial referral.",
            "campaign_id": "CMP-10",
            "topic": "trial",
            "compliance_tag": "disallowed",
            "sentiment": "negative",
            "delivery_status": "delivered",
            "response_latency_sec": "2460.0",
            "compliance_policy_id": null
        },
        {
            "id": 10040,
            "physician_id": 101,
            "channel": "voice",
            "direction": "inbound",
            "timestamp": "2025-09-11T00:01:32",
            "message_text": "Clarify dosing schedule and titration.",
            "campaign_id": "CMP-58",
            "topic": "dosing",
            "compliance_tag": "allowed",
            "sentiment": "neutral",
            "delivery_status": "delivered",
            "response_latency_sec": "31.0",
            "compliance_policy_id": null
        },
        {
            "id": 10057,
            "physician_id": 101,
            "channel": "sms",
            "direction": "outbound",
            "timestamp": "2025-09-14T00:16:32",
            "message_text": "Medical information request on latest data.",
            "campaign_id": "CMP-50",
            "topic": "medical_info",
            "compliance_tag": "allowed",
            "sentiment": "neutral",
            "delivery_status": "delivered",
            "response_latency_sec": "",
            "compliance_policy_id": null
        },
        {
            "id": 10124,
            "physician_id": 101,
            "channel": "voice",
            "direction": "inbound",
            "timestamp": "2025-09-20T20:34:32",
            "message_text": "Question about reimbursement and prior auth forms.",
            "campaign_id": "CMP-22",
            "topic": "reimbursement",
            "compliance_tag": "allowed",
            "sentiment": "neutral",
            "delivery_status": "delivered",
            "response_latency_sec": "952.0",
            "compliance_policy_id": null
        }
    ]
}
```
## POST `/classify/{message_id}`
Classify the message according to the policies outlined in `backend/data/compliance_policies.json`.
#### Params
- `message_id` (required)
#### Example Request
```
GET http://127.0.0.1:8000/classify/10002
```
#### Response
```json
{
    "compliance_policy_id": "R-005",
    "compliance_policy_name": "Clinical trial info must cite registry",
    "keywords_matched": [
        "clinical trial",
        "trial"
    ],
    "info": "Matching compliance policy found: R-005"
}
```
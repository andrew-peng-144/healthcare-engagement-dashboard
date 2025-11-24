# Healthcare Engagement Dashboard

Full-stack app that displays physician messages, provides a search bar to filter by physician ID, and allows classification of each message.

It uses **FastAPI** for the backend, **React** for the frontend, and **SQLite** for storage.  

Includes **unit tests**, **API latency logging**, and a **Dockerfile**.

## Setup

### 1. Create the frontend distribution:
```bash
cd frontend
npm run build
cd ..
```
### 2. (Optional) Run pytests:
```bash
cd backend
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

## API

### GET `/physicians`
List physicians (with filters for state and specialty).
#### Params
- `state` (optional)
- `specialty` (optional)
#### Response
```json
{
    "compliance_policy_id": "string",
    "compliance_policy_name": "string",
    "keywords_matched": "string"[],
    "info": "string"
}
```

### GET /messages
List/filter messages (by physician_id and date range).
#### Params
- `physician_id` (optional)
- `date_start` (optional)
- `date_end` (optional)
#### Response
```json
{
    "messages": [
        {
            "id": "number",
            "physician_id": "number",
            "channel": "string",
            "direction": "string",
            "timestamp": "string",
            "message_text": "string",
            "campaign_id": "string",
            "topic": "string",
            "compliance_tag": "string",
            "sentiment": "string",
            "delivery_status": "string",
            "response_latency_sec": "string",
            "compliance_policy_id": "string"
        },
        ...
    ]
}
```
### POST /classify/{message_id}
Classify the message according to the policies outlined in `backend/data/compliance_policies.json`.
#### Params
- `message_id` (required)
#### Response
```json
{
    "physicians": [
        {
            "id": "number",
            "npi": "string",
            "first_name": "string",
            "last_name": "string",
            "specialty": "string",
            "state": "string",
            "consent_opt_in": "string",
            "preferred_channel": "string"
        }
    ]
}
```
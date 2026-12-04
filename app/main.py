import json
from pathlib import Path
from uuid import uuid4
from typing import Literal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="AI Logistics Shipment Exception Resolution Agent")
records = json.loads((Path(__file__).parent / "data.json").read_text())
actions = {}
from datetime import date
AS_OF = date(2026,12,4)
def assess(item, records):
    latest = max(item["events"], key=lambda e:e["date"])
    delivered = latest["status"] == "delivered"
    late = max(0,(AS_OF-date.fromisoformat(item["promised"])).days) if not delivered else 0
    stale = (AS_OF-date.fromisoformat(latest["date"])).days >= 2 and not delivered
    exception = latest["status"] in {"customs_hold","damaged","failed_delivery"}
    score = 0 if delivered else min(100, 25*late+25*stale+35*exception+20*item["critical"])
    action = "Close tracking" if delivered else "Contact carrier for exception resolution" if exception else "Request carrier status and revised ETA" if late or stale else "Monitor shipment"
    return {"id":item["id"],"latest_event":latest,"days_overdue":late,"stale_scan":stale,"exception":exception,"priority":score,"recommendation":action,"customer_draft":f"Shipment {item['id']}: {latest['status']}. Our team will review the tracking information before confirming next steps.","evidence":item["events"]}

class Review(BaseModel):
    decision: Literal["approved","rejected"]
    reviewer: str = Field(min_length=2)
    note: str = ""

@app.get("/health")
def health():
    return {"status":"ok"}

@app.get("/api/queue")
def queue():
    return sorted([assess(r,records) for r in records],key=lambda r:r["priority"],reverse=True)

@app.get("/api/records/{record_id}")
def detail(record_id: str):
    for r in records:
        if r["id"] == record_id:
            return assess(r,records)
    raise HTTPException(404,"Record not found")

@app.post("/api/records/{record_id}/actions")
def draft(record_id: str):
    result = detail(record_id)
    key = uuid4().hex
    actions[key] = {"id":key,"assessment":result,"status":"pending_approval","executed":False}
    return actions[key]

@app.get("/api/actions")
def list_actions():
    return list(actions.values())

@app.post("/api/actions/{action_id}/decision")
def decide(action_id: str, review: Review):
    if action_id not in actions:
        raise HTTPException(404,"Action not found")
    action = actions[action_id]
    if action["status"] != "pending_approval":
        raise HTTPException(409,"Already reviewed")
    action.update(status=review.decision,review=review.model_dump())
    return action

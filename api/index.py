from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List
import numpy as np

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

TELEMETRY = [{"region":"apac","service":"recommendations","latency_ms":142.79,"uptime_pct":98.523},{"region":"apac","service":"checkout","latency_ms":164.46,"uptime_pct":97.867},{"region":"apac","service":"checkout","latency_ms":132.17,"uptime_pct":97.179},{"region":"apac","service":"checkout","latency_ms":207.85,"uptime_pct":99.1},{"region":"apac","service":"recommendations","latency_ms":131.81,"uptime_pct":97.723},{"region":"apac","service":"recommendations","latency_ms":228.48,"uptime_pct":98.901},{"region":"apac","service":"recommendations","latency_ms":210.21,"uptime_pct":98.41},{"region":"apac","service":"support","latency_ms":164.56,"uptime_pct":98.813},{"region":"apac","service":"catalog","latency_ms":220.34,"uptime_pct":97.416},{"region":"apac","service":"checkout","latency_ms":200.19,"uptime_pct":99.368},{"region":"apac","service":"support","latency_ms":227.05,"uptime_pct":97.872},{"region":"apac","service":"catalog","latency_ms":154.39,"uptime_pct":98.059},{"region":"emea","service":"payments","latency_ms":180.44,"uptime_pct":99.416},{"region":"emea","service":"catalog","latency_ms":134.59,"uptime_pct":98.794},{"region":"emea","service":"recommendations","latency_ms":118.36,"uptime_pct":97.12},{"region":"emea","service":"checkout","latency_ms":132.11,"uptime_pct":99.409},{"region":"emea","service":"catalog","latency_ms":114.51,"uptime_pct":97.428},{"region":"emea","service":"catalog","latency_ms":112.76,"uptime_pct":97.504},{"region":"emea","service":"catalog","latency_ms":157.34,"uptime_pct":98.233},{"region":"emea","service":"support","latency_ms":174.57,"uptime_pct":98.148},{"region":"emea","service":"support","latency_ms":227.41,"uptime_pct":98.201},{"region":"emea","service":"catalog","latency_ms":202.27,"uptime_pct":97.605},{"region":"emea","service":"analytics","latency_ms":145.67,"uptime_pct":97.856},{"region":"emea","service":"analytics","latency_ms":212.16,"uptime_pct":98.223},{"region":"amer","service":"analytics","latency_ms":197.04,"uptime_pct":99.077},{"region":"amer","service":"payments","latency_ms":147.56,"uptime_pct":99.092},{"region":"amer","service":"catalog","latency_ms":149.82,"uptime_pct":98.411},{"region":"amer","service":"recommendations","latency_ms":158.62,"uptime_pct":98.7},{"region":"amer","service":"payments","latency_ms":167.83,"uptime_pct":97.456},{"region":"amer","service":"analytics","latency_ms":143.97,"uptime_pct":97.591},{"region":"amer","service":"catalog","latency_ms":134.61,"uptime_pct":99.218},{"region":"amer","service":"catalog","latency_ms":227.36,"uptime_pct":99.453},{"region":"amer","service":"checkout","latency_ms":206.65,"uptime_pct":99.172},{"region":"amer","service":"catalog","latency_ms":160.2,"uptime_pct":97.679},{"region":"amer","service":"recommendations","latency_ms":118.77,"uptime_pct":98.136},{"region":"amer","service":"analytics","latency_ms":121.95,"uptime_pct":97.728}]

class RequestBody(BaseModel):
    regions: List[str]
    threshold_ms: float

@app.options("/")
async def options_handler():
    return JSONResponse(
        content={},
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "POST, OPTIONS",
            "Access-Control-Allow-Headers": "*",
        }
    )

@app.post("/")
async def analyze(req: RequestBody):
    results = {}
    for region in req.regions:
        records = [r for r in TELEMETRY if r["region"] == region]
        if not records:
            continue
        latencies = [r["latency_ms"] for r in records]
        uptimes = [r["uptime_pct"] for r in records]
        results[region] = {
            "avg_latency": round(float(np.mean(latencies)), 4),
            "p95_latency": round(float(np.percentile(latencies, 95)), 4),
            "avg_uptime": round(float(np.mean(uptimes)), 4),
            "breaches": int(sum(1 for l in latencies if l > req.threshold_ms))
        }
    return JSONResponse(
        content=results,
        headers={"Access-Control-Allow-Origin": "*"}
    )

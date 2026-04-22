from fastapi import FastAPI
from pydantic import BaseModel, Field, ConfigDict
import sqlite3
from typing import Optional
from datetime import datetime

app = FastAPI()

def init_db():
    conn = sqlite3.connect("experiments.db")
    cur = conn.cursor()
    
    cur.execute("""
        CREATE TABLE IF NOT EXISTS Runs (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              RunId INTEGER NOT NULL,
              Algorithm TEXT NOT NULL,
              Captured INTEGER NOT NULL,
              TimeToCapture REAL NOT NULL,
              InactivityTime REAL NOT NULL,
              FellToDeath INTEGER NOT NULL,
              TimedOut INTEGER NOT NULL,
              AvgDecisionMs REAL,
              DecisionCount INTEGER,
              TotalDecisionMs REAL,
              GCAllocBytes INTEGER,
              SpawnDistance REAL,
              DistanceTraveled REAL,
              MinDistToPlayer REAL,
              FinalDistToPlayer REAL,
              RepathCount INTEGER,
              JumpsFired INTEGER,
              MapName TEXT NOT NULL,
              PlayerStartX REAL,
              PlayerStartY REAL,
              EnemyStartX REAL,
              EnemyStartY REAL,
              Timestamp TEXT
        )
    """)
    
    conn.commit()
    conn.close()

@app.on_event("startup")
def startup_event():
    init_db()

class RunResult(BaseModel):
      model_config = ConfigDict(populate_by_name=True)

      run_id: int = Field(alias="RunId")
      algorithm: str = Field(alias="Algorithm")
      captured: bool = Field(alias="Captured")
      time_to_capture: float = Field(alias="TimeToCapture")
      inactivity_time: float = Field(alias="InactivityTime")
      fell_to_death: bool = Field(alias="FellToDeath")
      timed_out: bool = Field(alias="TimedOut")
      avg_decision_ms: Optional[float] = Field(None, alias="AvgDecisionMs")
      decision_count: Optional[int] = Field(None, alias="DecisionCount")
      total_decision_ms: Optional[float] = Field(None, alias="TotalDecisionMs")
      gc_alloc_bytes: Optional[int] = Field(None, alias="GCAllocBytes")
      spawn_distance: Optional[float] = Field(None, alias="SpawnDistance")
      distance_traveled: Optional[float] = Field(None, alias="DistanceTraveled")
      min_dist_to_player: Optional[float] = Field(None, alias="MinDistToPlayer")
      final_dist_to_player: Optional[float] = Field(None, alias="FinalDistToPlayer")
      repath_count: Optional[int] = Field(None, alias="RepathCount")
      jumps_fired: Optional[int] = Field(None, alias="JumpsFired")
      map_name: str = Field(alias="MapName")
      player_start_x: Optional[float] = Field(None, alias="PlayerStartX")
      player_start_y: Optional[float] = Field(None, alias="PlayerStartY")
      enemy_start_x: Optional[float] = Field(None, alias="EnemyStartX")
      enemy_start_y: Optional[float] = Field(None, alias="EnemyStartY")
      timestamp: Optional[str] = None

@app.post("/admin/backup-and-clear")
def backup_and_clear():
    conn = sqlite3.connect("experiments.db")
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS Runs_Bkp AS
        SELECT * FROM Runs WHERE 0
    """)

    cur.execute("INSERT INTO Runs_Bkp SELECT * FROM Runs")
    backed_up = cur.rowcount

    cur.execute("DELETE FROM Runs")

    conn.commit()
    conn.close()
    return {"status": "ok", "rows_backed_up": backed_up}

@app.post("/run")
def insert_run(data: RunResult):
    conn = sqlite3.connect("experiments.db")
    cur = conn.cursor()

    cur.execute("""
          INSERT INTO Runs (
              RunId, Algorithm, Captured, TimeToCapture, InactivityTime,
              FellToDeath, TimedOut, AvgDecisionMs, DecisionCount,
              TotalDecisionMs, GCAllocBytes, SpawnDistance, DistanceTraveled,
              MinDistToPlayer, FinalDistToPlayer, RepathCount, JumpsFired,
              MapName, PlayerStartX, PlayerStartY, EnemyStartX, EnemyStartY, Timestamp
          )
          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
      """, (
          data.run_id,
          data.algorithm,
          int(data.captured),
          data.time_to_capture,
          data.inactivity_time,
          int(data.fell_to_death),
          int(data.timed_out),
          data.avg_decision_ms,
          data.decision_count,
          data.total_decision_ms,
          data.gc_alloc_bytes,
          data.spawn_distance,
          data.distance_traveled,
          data.min_dist_to_player,
          data.final_dist_to_player,
          data.repath_count,
          data.jumps_fired,
          data.map_name,
          data.player_start_x,
          data.player_start_y,
          data.enemy_start_x,
          data.enemy_start_y,
          data.timestamp or datetime.now().isoformat()
      ))

    conn.commit()
    conn.close()
    return {"status": "ok"}

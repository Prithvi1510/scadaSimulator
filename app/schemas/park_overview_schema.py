from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from enum import Enum

class TurbineState(str, Enum):
    online = "online"
    runup = "runup"
    mstop = "mstop"
    wtg_error = "wtg_error"
    statewait = "statewait"
    offline = "offline"
    curtailed = "curtailed"


class HighestError(BaseModel):
    datetime: datetime
    message: str


class TurbineCard(BaseModel):
    wtgName: str
    wtgCustomerName: str
    turbineState: str
    curtailed: Optional[bool] = None
    ws: float
    wdir: float
    nacelleDir: float
    highestError: Optional[HighestError] = None 

class Feeder(BaseModel):
    id: int
    name: str


class MonitorFarmResponse(BaseModel):
    view: str
    num_turbines: int
    average_wind_speed: float
    average_temperature: float
    average_wind_direction: float
    current_generation: float
    production_today: float
    avg_ws_today: float
    production_current_month: float
    avg_ws_current_month: float
    production_current_year: float
    avg_ws_current_year: float
    feeder: List[Feeder]
    turbine_card_data: List[TurbineCard]



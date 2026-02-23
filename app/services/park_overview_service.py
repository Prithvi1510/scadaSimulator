from datetime import datetime
import math 
from app.schemas.park_overview_schema import (
    TurbineCard,
    Feeder,
    HighestError,
    TurbineState
)
import random 


from app.core.simulation_state import (
    SIMULATION_START_TIME,
    BASE_PRODUCTION_DAY,
    BASE_PRODUCTION_MONTH,
    BASE_PRODUCTION_YEAR
)

ERROR_POOL = [
    "gearbox temperature high",
    "pitch system fault",
    "hydraulic pressure low",
    "yaw misalignment detected",
    "generator overvoltage"
]


def get_smooth_wind(base_ws: float, index: int, elapsed: float):
    """
    Generates smooth wind variation per turbine
    """
    ws = base_ws + math.sin((elapsed / 30) + index) * 1.2
    wdir = (110 + (elapsed / 5) + index * 3) % 360
    nacelle = (wdir + math.sin(elapsed / 10) * 5) % 360

    return round(ws, 2), round(wdir, 2), round(nacelle, 2)


def maybe_generate_error(index: int, elapsed: float):
    """
    Deterministic 10% error using time and turbine index.
    More stable than random().
    """
    seed = int(elapsed / 10) + index
    random.seed(seed)

    if random.randint(1, 10) == 1:
        return random.choice(ERROR_POOL)
    return None



def update_turbine_states(turbines: list[TurbineCard]) -> list[TurbineCard]:
    updated_turbines: list[TurbineCard] = []

    now = datetime.now()
    elapsed_seconds = (now - SIMULATION_START_TIME).total_seconds()

    for idx, turbine in enumerate(turbines):

        ws, wdir, nacelle = get_smooth_wind(
            base_ws=8.5,
            index=idx,
            elapsed=elapsed_seconds
        )

        state: TurbineState = turbine.turbineState
        highest_error: HighestError | None = None

        # 🔹 If turbine currently in error → 5% chance to recover
        if state == TurbineState.wtg_error:
            if random.random() < 0.05:
                state = TurbineState.online

        # 🔹 If turbine NOT in error → maybe generate new one
        if state != TurbineState.wtg_error:
            error_message = maybe_generate_error(idx, elapsed_seconds)

            if error_message:
                state = TurbineState.wtg_error
                highest_error = HighestError(
                    datetime=datetime.now().replace(microsecond=0),
                    message=error_message
                )

        updated_turbines.append(
            TurbineCard(
                wtgName=turbine.wtgName,
                wtgCustomerName=turbine.wtgCustomerName,
                turbineState=state,
                ws=ws,
                wdir=wdir,
                nacelleDir=nacelle,
                highestError=highest_error
            )
        )

    return updated_turbines




def maybe_recover_turbine(
    current_state: TurbineState
) -> TurbineState:
    """
    If turbine is in error, give 5% chance to recover to online.
    Otherwise return current state.
    """
    if current_state == TurbineState.wtg_error:
        if random.random() < 0.05:  # 5% probability
            return TurbineState.online

    return current_state



turbines = [

    TurbineCard(wtgName="wtg-01", wtgCustomerName="customer-01", turbineState=TurbineState.online, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),
    TurbineCard(wtgName="wtg-02", wtgCustomerName="customer-01", turbineState=TurbineState.online, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),
    TurbineCard(wtgName="wtg-03", wtgCustomerName="customer-01", turbineState=TurbineState.online, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),
    TurbineCard(wtgName="wtg-04", wtgCustomerName="customer-01", turbineState=TurbineState.online, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),
    TurbineCard(wtgName="wtg-05", wtgCustomerName="customer-02", turbineState=TurbineState.online, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),

    TurbineCard(wtgName="wtg-06", wtgCustomerName="customer-03", turbineState=TurbineState.online, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),
    TurbineCard(wtgName="wtg-07", wtgCustomerName="customer-04", turbineState=TurbineState.online, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),
    TurbineCard(wtgName="wtg-08", wtgCustomerName="customer-04", turbineState=TurbineState.online, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),
    TurbineCard(wtgName="wtg-09", wtgCustomerName="customer-04", turbineState=TurbineState.online, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),
    TurbineCard(wtgName="wtg-10", wtgCustomerName="customer-05", turbineState=TurbineState.online, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),

    TurbineCard(wtgName="wtg-11", wtgCustomerName="customer-06", turbineState=TurbineState.runup, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),
    TurbineCard(wtgName="wtg-12", wtgCustomerName="customer-06", turbineState=TurbineState.runup, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),
    TurbineCard(wtgName="wtg-13", wtgCustomerName="customer-06", turbineState=TurbineState.runup, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),

    TurbineCard(wtgName="wtg-14", wtgCustomerName="customer-06", turbineState=TurbineState.curtailed, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),
    TurbineCard(wtgName="wtg-15", wtgCustomerName="customer-06", turbineState=TurbineState.curtailed, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),

    TurbineCard(wtgName="wtg-16", wtgCustomerName="customer-06", turbineState=TurbineState.offline, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),
    TurbineCard(wtgName="wtg-17", wtgCustomerName="customer-06", turbineState=TurbineState.offline, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),
    TurbineCard(wtgName="wtg-18", wtgCustomerName="customer-06", turbineState=TurbineState.offline, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),

    TurbineCard(wtgName="wtg-19", wtgCustomerName="customer-07", turbineState=TurbineState.mstop, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),
    TurbineCard(wtgName="wtg-20", wtgCustomerName="customer-08", turbineState=TurbineState.mstop, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),

    TurbineCard(
        wtgName="wtg-21",
        wtgCustomerName="customer-09",
        turbineState=TurbineState.wtg_error,
        ws=8.5,
        wdir=110.0,
        nacelleDir=108.0,
        highestError=HighestError(
            datetime=datetime.now(),
            message="gearbox temperature high"
        )
    ),

    TurbineCard(
        wtgName="wtg-22",
        wtgCustomerName="customer-09",
        turbineState=TurbineState.wtg_error,
        ws=8.5,
        wdir=110.0,
        nacelleDir=108.0,
        highestError=HighestError(
            datetime=datetime.now(),
            message="pitch system fault"
        )
    ),

    TurbineCard(wtgName="wtg-23", wtgCustomerName="customer-1", turbineState=TurbineState.statewait, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),
    TurbineCard(wtgName="wtg-24", wtgCustomerName="customer-11", turbineState=TurbineState.statewait, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),
    TurbineCard(wtgName="wtg-25", wtgCustomerName="customer-12", turbineState=TurbineState.statewait, ws=8.5, wdir=110.0, nacelleDir=108.0, highestError=None),
]


# ==========================
# SIMULATION BASE STATE
# ==========================



def get_park_overview(park_id: str = None , turbines = turbines) :

    now = datetime.now()
    elapsed_seconds = (now - SIMULATION_START_TIME).total_seconds()

    view_name = f"monitorFarm/{park_id}" if park_id else "monitorFarm/local"

    # ==========================
    # Smooth Wind Simulation
    # ==========================

    # Wind oscillates smoothly between 7.5 and 9.5
    average_wind_speed = 8.5 + math.sin(elapsed_seconds / 60) * 1.0

    # Temperature changes slowly
    average_temperature = 32 + math.sin(elapsed_seconds / 300) * 2

    # Wind direction slowly rotates
    average_wind_direction = (110 + elapsed_seconds / 5) % 360

    # ==========================
    # Power Generation Model
    # ==========================

    # Simple proportional generation model
    current_generation = average_wind_speed * 2.2

    # Production increases over time
    production_today = BASE_PRODUCTION_DAY + (elapsed_seconds * 0.05)
    production_current_month = BASE_PRODUCTION_MONTH + (elapsed_seconds * 0.05)
    production_current_year = BASE_PRODUCTION_YEAR + (elapsed_seconds * 0.05)

    feeders = [
        Feeder(id=1, name="feeder-a"),
        Feeder(id=2, name="feeder-b"),
        Feeder(id=3, name="feeder-c"),
    ]

    return {
        "view": view_name,
        "numTurbines": 25,
        "averageWindSpeed": round(average_wind_speed, 2),
        "averageTemperature": round(average_temperature, 2),
        "averageWindDirection": round(average_wind_direction, 2),
        "currentGeneration": round(current_generation, 2),
        "productionToday": round(production_today, 2),
        "avgWsToday": round(average_wind_speed, 2),
        "productionCurrentMonth": round(production_current_month, 2),
        "avgWsCurrentMonth": round(average_wind_speed, 2),
        "productionCurrentYear": round(production_current_year, 2),
        "avgWsCurrentYear": round(average_wind_speed, 2),
        "feeder": feeders,
        "turbineCardData": update_turbine_states(turbines),
    }



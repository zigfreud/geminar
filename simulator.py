import argparse
import asyncio
import random
from contextlib import contextmanager
from datetime import datetime, timezone

from sqlalchemy import select

from app.database import Base, SessionLocal, engine
from app.models import Location, TelemetryLog


DEFAULT_INTERVAL_SECONDS = 30
DEFAULT_INITIAL_HUMIDITY = 100.0
MIN_HUMIDITY = 0.0
MAX_TEMPERATURE = 30.0
MIN_TEMPERATURE = 20.0


def clamp_humidity(value: float) -> float:
    return max(MIN_HUMIDITY, min(DEFAULT_INITIAL_HUMIDITY, value))


@contextmanager
def get_session():
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def ensure_location_exists(location_id: int) -> None:
    with get_session() as session:
        location = session.get(Location, location_id)
        if location is None:
            raise ValueError(f"Location com id={location_id} nao encontrada.")


def get_latest_humidity(location_id: int) -> float:
    with get_session() as session:
        stmt = (
            select(TelemetryLog.soil_moisture)
            .where(TelemetryLog.location_id == location_id)
            .order_by(TelemetryLog.timestamp.desc())
            .limit(1)
        )
        latest_humidity = session.execute(stmt).scalar_one_or_none()
        if latest_humidity is None:
            return DEFAULT_INITIAL_HUMIDITY
        return clamp_humidity(float(latest_humidity))


def create_telemetry_log(location_id: int, humidity: float, temperature: float) -> None:
    with get_session() as session:
        telemetry_log = TelemetryLog(
            timestamp=datetime.now(timezone.utc),
            location_id=location_id,
            soil_moisture=round(clamp_humidity(humidity), 2),
            temperature=round(temperature, 2),
        )
        session.add(telemetry_log)


async def run_simulator(location_id: int, interval_seconds: int) -> None:
    ensure_location_exists(location_id)
    current_humidity = get_latest_humidity(location_id)

    while True:
        humidity_drop = random.randint(1, 3)
        current_humidity = clamp_humidity(current_humidity - humidity_drop)
        temperature = random.uniform(MIN_TEMPERATURE, MAX_TEMPERATURE)

        create_telemetry_log(location_id, current_humidity, temperature)
        print(
            f"[{datetime.now().isoformat()}] "
            f"Location={location_id} umidade={current_humidity:.2f} temperatura={temperature:.2f}"
        )

        await asyncio.sleep(interval_seconds)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Simulador de sensor de solo para o GEMINAR.")
    parser.add_argument("--location-id", type=int, required=True, help="ID da Location a ser simulada.")
    parser.add_argument(
        "--interval",
        type=int,
        default=DEFAULT_INTERVAL_SECONDS,
        help=f"Intervalo entre insercoes em segundos. Padrao: {DEFAULT_INTERVAL_SECONDS}.",
    )
    return parser.parse_args()


async def main() -> None:
    args = parse_args()
    Base.metadata.create_all(bind=engine)
    await run_simulator(location_id=args.location_id, interval_seconds=args.interval)


if __name__ == "__main__":
    asyncio.run(main())

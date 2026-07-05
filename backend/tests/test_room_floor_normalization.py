from app.models import Floor, normalize_floor
from app.schemas.room import RoomCreate


def test_normalize_floor_accepts_canonical_and_legacy_values() -> None:
    assert normalize_floor("ground") == Floor.GROUND
    assert normalize_floor("GROUND") == Floor.GROUND
    assert normalize_floor("GF") == Floor.GROUND
    assert normalize_floor("first") == Floor.FIRST
    assert normalize_floor("2nd") == Floor.SECOND


def test_room_create_falls_back_to_unknown_for_invalid_floor() -> None:
    room = RoomCreate(
        room_number="100",
        floor="unexpected-floor",
        room_type="single",
        monthly_rent="5000.00",
    )
    assert room.floor == Floor.UNKNOWN

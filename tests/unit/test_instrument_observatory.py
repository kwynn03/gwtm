"""Instruments carry their observatory site, or null when they have none."""

from types import SimpleNamespace

from server.core.enums.instrumenttype import InstrumentType
from server.schemas.instrument import InstrumentSchema

PALOMAR = SimpleNamespace(
    id=1,
    name="Palomar Observatory",
    latitude=33.3567,
    longitude=-116.8633,
    elevation=1706.0,
    min_dec=-26.64,
    max_dec=90.0,
)

KMTNET = SimpleNamespace(
    id=2,
    name="KMTNet",
    latitude=None,
    longitude=None,
    elevation=None,
    min_dec=-90.0,
    max_dec=29.83,
)


def instrument(**overrides):
    fields = dict(
        id=47,
        instrument_name="ZTF",
        nickname="ZTF",
        instrument_type=InstrumentType.photometric,
        datecreated=None,
        submitterid=None,
        observatory=None,
    )
    fields.update(overrides)
    return SimpleNamespace(**fields)


def test_instrument_includes_its_observatory():
    data = InstrumentSchema.model_validate(instrument(observatory=PALOMAR)).model_dump()
    assert data["observatory"] == {
        "id": 1,
        "name": "Palomar Observatory",
        "latitude": 33.3567,
        "longitude": -116.8633,
        "elevation": 1706.0,
        "min_dec": -26.64,
        "max_dec": 90.0,
    }


def test_instrument_without_an_observatory_has_null():
    # Space instruments have no observatory
    data = InstrumentSchema.model_validate(instrument(id=13, observatory=None)).model_dump()
    assert data["observatory"] is None


def test_observatory_elevation_is_optional():
    site = SimpleNamespace(**{**vars(PALOMAR), "elevation": None})
    data = InstrumentSchema.model_validate(instrument(observatory=site)).model_dump()
    assert data["observatory"]["elevation"] is None


def test_network_has_no_location_but_a_dec_range():
    inst = instrument(id=95, observatory=KMTNET)
    data = InstrumentSchema.model_validate(inst).model_dump()
    obs = data["observatory"]
    assert (obs["latitude"], obs["longitude"], obs["elevation"]) == (None, None, None)
    assert (obs["min_dec"], obs["max_dec"]) == (-90.0, 29.83)

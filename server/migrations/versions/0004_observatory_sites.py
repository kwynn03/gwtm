"""Load observatory sites and link instruments to them.

Most coordinates and elevations are from the ESO "Astronomical Observatory Sites"
dataset (https://www.datastro.eu/explore/dataset/eso-astronomical-observatory-sites/),
given there to the nearest arcminute or so. Three sites are not in it and were supplied
by the GWTM team. Names are tidied; the source row is noted against each site.

Instruments are linked by id, as in prod (checked against prod's public instrument
list). Ids missing from a database (e.g. a local copy older than prod) match no rows.
Space instruments and networks spread over several sites stay null.

Revision ID: 0004_observatory_sites
Revises: 0003_observatory
Create Date: 2026-12-08
"""

from alembic import op
import sqlalchemy as sa

revision = "0004_observatory_sites"
down_revision = "0003_observatory"
branch_labels = None
depends_on = None

# (name, latitude, longitude, elevation in metres)
SITES = [
    # ESO: Palomar Observatory Palomar Mtn.
    ("Palomar Observatory", 33.3566666666667, -116.863333333333, 1706.0),
    # ESO: Cerro Tololo Inter-Amer. Observatory R I La Serena/Cerro  Tololo
    ("Cerro Tololo Inter-American Observatory", -30.165, -70.815, 2215.0),
    # ESO: Las Campanas Observatory Vallenar/Cerro Las Campanas
    ("Las Campanas Observatory", -29.0083333333333, -70.7, 2282.0),
    # ESO: Lick Observatory San Jose/Mt. Hamilton
    ("Lick Observatory", 37.3433333333333, -121.636666666667, 1290.0),
    # ESO: Siding Spring Observatory Coonabarabran/Siding Spring,  N.S.W.
    ("Siding Spring Observatory", -31.2733333333333, 149.061666666667, 1149.0),
    # ESO: Okayama Astrophysical Observatory Kurashiki/Mt. Chikurin
    ("Okayama Astrophysical Observatory", 34.5733333333333, 133.596666666667, 372.0),
    # ESO: Florence and George Wise Observatory Mitzpe Ramon/Mt. Zin
    ("Wise Observatory", 30.5966666666667, 34.7633333333333, 874.0),
    # ESO: South African Astronomical Observatory Sta. Sutherland
    (
        "South African Astronomical Observatory, Sutherland",
        -32.3783333333333,
        20.8116666666667,
        1771.0,
    ),
    # ESO: European Southern Observatory R La Serena/Cerro La Silla
    ("La Silla Observatory", -29.2566666666667, -70.73, 2347.0),
    # ESO: Indian Astronomical Observatory Hanle/Mt. Saraswati
    ("Indian Astronomical Observatory, Hanle", 32.78, 78.965, 4467.0),
    # ESO: Roque de los Muchachos Observatory La Palma Island  (Canaries)
    ("Roque de los Muchachos Observatory", 28.76, -17.8816666666667, 2326.0),
    # ESO: Dominion Radio Astrophys. Observatory R Penticton, British  Columbia
    ("Dominion Radio Astrophysical Observatory", 49.32, -119.62, 545.0),
    # ESO: MMT Observatory Amado/Mt. Hopkins
    ("MMT Observatory", 31.6883333333333, -110.885, 2608.0),
    # ESO: Steward Observatory Catalina Sta. Tucson/Mt. Lemmon
    ("Mount Lemmon Observing Facility", 32.4433333333333, -110.788333333333, 2790.0),
    # ESO: Steward Observatory Catalina Sta. Tucson/Mt. Bigelow
    ("Mount Bigelow Station", 32.4166666666667, -110.731666666667, 2510.0),
    # ESO: Kitt Peak National Observatory Tucson/Kitt Peak
    ("Kitt Peak National Observatory", 31.9633333333333, -111.6, 2120.0),
    # ESO: W.M. Keck Observatory Hilo/Mauna Kea, Hawaii
    ("W. M. Keck Observatory", 19.8266666666667, -155.475, 4160.0),
    # ESO: Canada-France-Hawaii Tel. Corp. I Hilo/Mauna Kea,  Hawaii
    ("Canada-France-Hawaii Telescope", 19.825, -155.468333333333, 4204.0),
    # ESO: Subaru Tel. Hilo/Mauna Kea, Hawaii
    ("Subaru Telescope", 19.825, -155.476666666667, 4163.0),
    # ESO: Gemini South Observatory La Serena/Cerro Pachón (dataset only has Gemini South; SOAR and Rubin are on the same ridge, a few hundred metres to ~1 km away)
    ("Cerro Pachón", -30.2283333333333, -70.7233333333333, 2725.0),
    # ESO: C.E.K. Mees Solar Observatory Kahului/Haleakala, Maui (dataset has no Pan-STARRS entry; uses the Mees Solar Observatory on the same summit)
    ("Haleakalā Observatory", 20.7066666666667, -156.256666666667, 3054.0),
    # ESO: Wendelstein Solar Observatory Brannenburg (dataset lists the solar observatory; the 2.1 m Fraunhofer telescope is on the same summit)
    ("Wendelstein Observatory", 47.7083333333333, 12.0133333333333, 1838.0),
    # supplied by the GWTM team (site surface; the telescope is at 511.2 m)
    ("Higashi-Hiroshima Observatory", 34.3775, 132.776667, 503.0),
    # supplied by the GWTM team
    ("Nishi-Harima Astronomical Observatory", 35.025278, 134.335556, 432.0),
    # supplied by the GWTM team
    ("H.E.S.S. site, Khomas Highland", -23.271667, 16.5, 1800.0),
]

# observatory name -> instrument ids
INSTRUMENTS = {
    "Palomar Observatory": [44, 47, 76, 91],  # Gattini, ZTF, ZTF_approx, WINTER
    "Cerro Tololo Inter-American Observatory": [
        38,
        77,
        80,
        82,
        83,
        89,
        98,
    ],  # DECam, DECam_approx, T80S, ANDICAM-CCD, ANDICAM-IR, NEWFIRM, DECam_approx2
    "Las Campanas Observatory": [53, 54, 68, 99],  # IMACS_f2, IMACS, Swope, Magellan
    "Lick Observatory": [73, 75],  # Nickel, KAIT
    "Siding Spring Observatory": [50, 92],  # ITEL.SSO.T17, SkyMapper_approx
    "Okayama Astrophysical Observatory": [62, 64],  # OAOWFC, MITSuME-Okayama
    "Wise Observatory": [57, 58],  # WiseC28, WiseC18
    "South African Astronomical Observatory, Sutherland": [78, 97],  # MeerLICHT, PRIME
    "La Silla Observatory": [79],  # BlackGEM
    "Indian Astronomical Observatory, Hanle": [46],  # GROWTH-India
    "Roque de los Muchachos Observatory": [71],  # GOTO-4
    "Dominion Radio Astrophysical Observatory": [67],  # CHIME
    "MMT Observatory": [22, 23, 24, 25, 26],  # MMT, MMT, MMT, MMT, MMT
    "Mount Lemmon Observing Facility": [11],  # CSS
    "Mount Bigelow Station": [39],  # Kuiper
    "Kitt Peak National Observatory": [45],  # KPED
    "W. M. Keck Observatory": [74],  # MOSFIRE
    "Canada-France-Hawaii Telescope": [52],  # CFHT MegaPrime
    "Subaru Telescope": [69, 70],  # HSC, J-GEM/HSC
    "Cerro Pachón": [101, 114],  # Goodman, LSSTCam
    "Haleakalā Observatory": [86, 87, 88],  # PS1, PS1_skycell, PS1_projectioncell
    "Wendelstein Observatory": [106],  # Wendelstein
    "Higashi-Hiroshima Observatory": [61],  # Kanata-HONIR
    "Nishi-Harima Astronomical Observatory": [63],  # Nayuta-NIC
    "H.E.S.S. site, Khomas Highland": [55],  # H.E.S.S.
}


observatory = sa.table(
    "observatory",
    sa.column("name", sa.String),
    sa.column("latitude", sa.Float),
    sa.column("longitude", sa.Float),
    sa.column("elevation", sa.Float),
    schema="public",
)


def upgrade():
    op.bulk_insert(
        observatory,
        [
            {"name": n, "latitude": lat, "longitude": lon, "elevation": el}
            for n, lat, lon, el in SITES
        ],
    )
    conn = op.get_bind()
    link = sa.text(
        "UPDATE public.instrument SET observatory_id ="
        " (SELECT id FROM public.observatory WHERE name = :name)"
        " WHERE id IN :ids"
    ).bindparams(sa.bindparam("ids", expanding=True))
    for name, ids in INSTRUMENTS.items():
        conn.execute(link, {"name": name, "ids": ids})


def downgrade():
    names = [n for n, *_ in SITES]
    conn = op.get_bind()
    conn.execute(
        sa.text(
            "UPDATE public.instrument SET observatory_id = NULL WHERE observatory_id IN"
            " (SELECT id FROM public.observatory WHERE name IN :names)"
        ).bindparams(sa.bindparam("names", expanding=True)),
        {"names": names},
    )
    conn.execute(
        sa.text("DELETE FROM public.observatory WHERE name IN :names").bindparams(
            sa.bindparam("names", expanding=True)
        ),
        {"names": names},
    )

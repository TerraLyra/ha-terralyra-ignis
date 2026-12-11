"""Read-only research adapter for the existing IGNIS GeoNames database."""
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3

from bm_location_candidates import Settlement

DATABASE = Path(__file__).resolve().parents[2] / 'custom_components/terralyra_ignis/data/geonames_cities500.sqlite3'
# Small manually reviewed vocabulary, not a general Hungarian suffix generator.
REVIEWED_ALIASES = {
    # RSS 94613: incident adjective and responding brigade.
    "Szihalom": ("szihalomi",),
    "Mezőkövesd": ("mezőkövesdi",),
    # RSS 94586/94591/94592: observed incident and responder forms.
    "Tornyosnémeti": ("Tornyosnémetiben", "Tornyosnémetin"),
    "Báránd": ("Bárándon", "bárándi"),
    "Gönc": ("gönci",),
    "Konyár": ("konyári",),
    "Hajdúszoboszló": ("hajdúszoboszlói",),
    "Balatonboglár": ("Balatonboglárnál", "balatonboglári"),
    "Lengyeltóti": ("lengyeltóti",),
    # RSS 94319/94317: incident and responding brigade forms.
    "Celldömölk": ("Celldömölkön", "celldömölki"),
    "Győr": ("győri",),
    # RSS 93533/93534: incident locatives and responding brigades.
    "Tura": ("Turán",),
    "Abaújszántó": ("abaújszántói", "Abaújszántón"),
    "Hatvan": ("hatvani",),
    "Encs": ("encsi",),
    # RSS 93522: incident place and responding brigade adjectives.
    "Bácsborsód": ("bácsborsódi", "Bácsborsódon"),
    "Bácsbokod": ("bácsbokodi",),
    "Baja": ("bajai",),
    # RSS 93514/93515: incident locative and responding brigade adjectives.
    "Kenderes": ("Kenderesen",),
    "Karcag": ("karcagi",),
    "Kisújszállás": ("kisújszállási",),
    "Hódmezővásárhely": ("hódmezővásárhelyi",),
    # RSS 93488: incident vicinity and responding brigade.
    "Üllő": ("Üllőnél",),
    "Monor": ("monori",),
    # RSS 93465/93466: incident locatives and brigade adjectives.
    "Tuzsér": ("Tuzséron",),
    "Siófok": ("Siófokon", "siófoki"),
    "Záhony": ("záhonyi",),
    # RSS 93454: location near Gyál, not the road direction.
    "Gyál": ("Gyálnál",),
    # RSS 93427/93426: incident locatives and responding brigade.
    "Miskolc": ("Miskolcon",),
    "Iván": ("Ivánon",),
    "Répcelak": ("répcelaki",),
    # RSS 93397: responding fire brigade adjective.
    "Kőszeg": ("kőszegi",),
    # RSS 93315/93314: observed location and responding-unit forms.
    "Tárnok": ("Tárnokon",),
    "Balmazújváros": ("balmazújvárosi",),
    # RSS 93285: adjective may describe an incident or a responding brigade.
    "Békéscsaba": ("békéscsabai",),
    # Reviewed locative/adjective forms from RSS 93257 and 93273.
    "Paks": ("Pakson", "paksi"),
    "Erdőkertes": ("Erdőkertesen", "erdőkertesi"),
    "Gödöllő": ("gödöllői",),
    # BM RSS 92598/92596: exact observed event and responder forms.
    'Szolnok': ('Szolnokon',),
    'Lébény': ('Lébénynél', 'lébényi'),
    # BM RSS 92588: explicit event and responder forms.
    'Sárisáp': ('Sárisápon', 'sárisápi'),
    'Bajna': ('bajnai',),
    'Nyergesújfalu': ('nyergesújfalui',),
    # BM RSS 92570-92573: reviewed event and responder forms.
    'Sárvár': ('Sárváron', 'sárvári'),
    'Pánd': ('Pándon', 'pándi'),
    'Nagykáta': ('nagykátai',),
    'Kaba': ('kabai',),
    'Kisbér': ('kisbéri',),
    # BM RSS 92559: explicitly observed event/responder forms.
    'Kutas': ('Kutason',),
    'Nagyatád': ('nagyatádi',),
    'Böhönye': ('böhönyei',),
    'Nagybajom': ('nagybajomi',),
    # Explicit forms observed in BM RSS 92493 and 92500.
    'Misefa': ('Misefán',),
    'Sámsonháza': ('Sámsonházán',),
    'Pásztó': ('pásztói',),
    'Keszthely': ('keszthelyi',),
    # BM OKF RSS 92474: observed title form, not a general suffix rule.
    'Gyöngyöshalász': ('Gyöngyöshalásznál',),
    # BM OKF RSS 92462: explicit event/responder inflections.
    'Tiszadob': ('Tiszadobon', 'tiszadobi'),
    'Tiszaújváros': ('tiszaújvárosi',),
    'Hajdúnánás': ('hajdúnánási',),
    # Reviewed RSS 92424/92425; event and responder inflections.
    'Söjtör': ('Söjtörön', 'söjtöri'),
    'Pacsa': ('pacsai',),
    'Tiszaföldvár': ('Tiszaföldváron', 'tiszaföldvári'),
    'Kunszentmárton': ('kunszentmártoni',),
    # Reviewed RSS 92320 and 92341; exact observed inflections only.
    'Dunaújváros': ('Dunaújvárosban',),
    'Pálfa': ('Pálfán',),
    # Reviewed from BM OKF RSS 92280/92282 (2026-09-25); no suffix guessing.
    'Nyírpazony': ('Nyírpazonyban', 'nyírpazonyi'),
    'Nyíregyháza': ('Nyíregyházán', 'nyíregyházi'),
    'Makó': ('Makón', 'makói'),
    'Érd': ('Érden', 'érdi'),
    'Törökbálint': ('Törökbálinton', 'törökbálinti'),
    'Vasvár': ('Vasváron', 'vasvári'),
    'Körmend': ('Körmenden', 'körmendi'),
    'Zalaegerszeg': ('Zalaegerszegen', 'zalaegerszegi'),
    'Szombathely': ('Szombathelyen', 'szombathelyi'),
    'Ajka': ('Ajkán', 'ajkai'),
    'Berettyóújfalu': ('Berettyóújfalun', 'Berettyóújfaluban', 'berettyóújfalui'),
    'Püspökladány': ('Püspökladányba', 'Püspökladányban', 'püspökladányi'),
    'Szeged': ('Szegeden', 'szegedi'),
    'Vértesszőlős': ('Vértesszőlősön', 'vértesszőlősi'),
    'Tatabánya': ('Tatabányán', 'tatabányai'),
    'Nyíradony': ('Nyíradonyban', 'nyíradonyi'),
    'Nyírbátor': ('Nyírbátorban', 'nyírbátori'),
    'Debrecen': ('Debrecenben', 'debreceni'),
    'Egyek': ('Egyeken', 'egyeki'),
}


def load_hungarian_places(database: Path = DATABASE) -> tuple[Settlement, ...]:
    """No database writes, coordinate outputs or new dataset downloads.

    IDs are local content-derived IDs, not upstream GeoNames IDs (the bundled
    reduced database does not retain those). Distinct rows with the same name
    stay separate; exact duplicates are collapsed. IDs can change if data changes.
    """
    uri = database.resolve().as_uri() + '?mode=ro'
    with closing(sqlite3.connect(uri, uri=True)) as connection:
        metadata = connection.execute("SELECT value FROM metadata WHERE key='source'").fetchone()
        if metadata != ('GeoNames cities500',):
            raise ValueError('Unexpected bundled place database')
        rows = connection.execute(
            "SELECT DISTINCT name, admin1_code, latitude, longitude FROM places "
            "WHERE country_code='HU' ORDER BY name, admin1_code, latitude, longitude"
        ).fetchmany(5001)
    if len(rows) > 5000:
        raise ValueError('Hungarian place list exceeds review limit')
    result = []
    for row in rows:
        name = row[0]
        if not isinstance(name, str) or not name.strip():
            raise ValueError('Invalid bundled place name')
        digest = hashlib.sha256(json.dumps(row, ensure_ascii=False).encode()).hexdigest()
        result.append(Settlement('bundled-hu:' + digest, name, REVIEWED_ALIASES.get(name, ())))
    return tuple(result)

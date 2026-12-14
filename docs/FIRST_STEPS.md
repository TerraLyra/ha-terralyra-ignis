# First setup / Első beállítás

> **IGNIS 0.35.0+:** cards are bundled with the integration. See
> [one-time resource setup, updates and older-version migration](CARD_RESOURCES.md).

[English](#english) · [Magyar](#magyar)

## English

### 1. Install and choose a place

Follow [HACS installation](../README.md#installation-through-hacs). Keep an existing
IGNIS installation when updating: do not remove its entry or history. Start with
one named place, Home or a custom location, and verify its coordinates. Add more
places later in the integration options.

In monitored-location settings, set both radii:

- **Monitoring:** how far around this place observations are tracked.
- **Alert:** how far around this place new qualifying satellite observations can
  trigger your notification automation. It must not exceed monitoring; equal is OK.

For an upgrade, preserve your previous notification distance in the alert setting.
Existing locations initially fall back to their monitoring radius unless an alert
radius has been set explicitly. [Radius details](ALERT_RADII.md).

### 2. Check data before configuring notifications

Complete source setup using the integration's available options. Optional accounts
or keys are not needed for every source; see the installation instructions. Enable
only optional report sources relevant to you and follow their documented setup.
Official reports are separate from satellite observations and do not trigger the
satellite notification blueprint.

Open the chosen place's operational-status sensor under the integration's entities.
Check the place name and source status. Initializing means wait for the first
retrieval; an access error needs the relevant credentials checked. Partial or
delayed data means coverage/freshness is limited, not that the area is safe.
An empty result is not an all-clear. [Status details](SOURCE_HEALTH.md).

### 3. Add a map and optional summary

Use the [native map example](MONITORING_RADIUS_MAP.md#recommended-map-card).
It needs no IGNIS JavaScript resource and displays satellite markers and optional
location circles. No fire markers can be a valid empty result; check source status
before interpreting it. These circles are your configured areas, not fire perimeters.

On 0.39.0+, an administrator can use **Developer tools → Actions → TerraLyra
IGNIS: Set up a dashboard card** and choose **Location summary**. Leave confirmation
off first. Follow the [result guidance](CARD_RESOURCES.md#optional-setup-action--stable-0390)
before confirming a missing resource. An already registered card needs no changes.
Reload the browser after registration.

Alternatively, for a per-place summary, register `/terralyra_ignis/cards/ignis-location-summary.js`
once as a **JavaScript module** under **Settings → Dashboards → Resources**.
Then edit your dashboard, add **IGNIS location summary**, and select the place
in its visual editor. No file copying is needed on 0.35.0+. Use one card per place.
Forecast binding is optional. The 0.38.0+ editor offers matching forecast
sensors directly; see [card setup](LOCATION_SUMMARY_CARD.md). Review the chosen
place, both radii and data status in the editor. Notification delivery still
requires the separate blueprint setup below.
If replacing a `/local/` resource, edit the existing entry rather than adding a duplicate.
Fully reload the browser after changing resources.

For a combined starter, open **Map and summary together** in the summary editor,
then **Generate configuration** and **Copy configuration**. Paste into a new
**Manual** dashboard card and review the preview before saving. If clipboard
access is blocked, copy the selected text manually. The map shows all enabled
IGNIS locations; the summary remains bound to the selected place. Generating does
not save the dashboard or enable notifications. Regenerate after changing settings,
and avoid leaving a duplicate summary when replacing the original card.
[Combined setup details](LOCATION_SUMMARY_CARD.md#combined-map-and-summary-starter--04012).

If the summary card is missing from the picker, check that the resource is a
JavaScript module, then fully reload the frontend. If the location list is empty,
check the monitored location in IGNIS settings and wait for its status sensor.
Do not substitute a source-count sensor. A delayed source is a data limitation;
recreating the card will not refresh satellite observations.

<a id="notification-blueprint-english"></a>

### 4. Enable phone notifications

Import the [notification blueprint](../blueprints/automation/terralyra_ignis/satellite_alert.yaml)
from its GitHub file URL under **Settings → Automations & scenes → Blueprints**.
Select the IGNIS installation, Companion App phone and message language, then save.
The blueprint requires IGNIS 0.33.0+ and HA 2026.9+ and is imported separately from
HACS. If replacing an old notification automation, disable that old automation
explicitly to avoid duplicates. Check phone notification permissions.

Each monitored location has a **mobile notifications** switch on the IGNIS device.
Turn it off to mute that location in the official satellite notification blueprint;
other locations in the same alert still notify. Switches default to on and retain
their setting across restarts. Other custom automations and official reports are not
controlled by these switches. Customized blueprint copies need a manual update.

Startup creates a quiet baseline: existing incidents do not generate a notification
just because HA restarted. Manual **Run actions** without an event sends nothing.
Do not treat this as a failed installation or widen the radius just to obtain a
notification. [Notification behavior](ALERT_RADII.md#event-semantics).

### Ready to use

You have checked the place, both radii and source health; the map opens; and the
notification automation uses the intended phone and language. An optional summary
shows the same place. HACS updates the integration and bundled card files. Restart HA after an update
and fully reload the browser or Companion App frontend. Resource paths stay the
same; if old code persists, use the [version-query recovery](CARD_RESOURCES.md#later-updates-and-rollback).
Untouched copies of the earlier official notification blueprint update automatically.
Customized copies are left unchanged; review and update those manually. After deleting
and recreating IGNIS, a saved automation follows the new installation only when it is
the sole available IGNIS installation. If several exist, select the intended one again.
Satellite notices supplement
awareness and do not replace official emergency warnings.

## Magyar

### 1. Telepítés és helyszín

Kövesd a [HACS-telepítés lépéseit](../README.md#installation-through-hacs).
Frissítéskor tartsd meg a meglévő IGNIS-bejegyzést és az előzményeket.
Kezdj egy helyszínnel: Home vagy saját pont, ellenőrzött koordinátákkal.
További helyszíneket később is hozzáadhatsz az integráció beállításaiban.

A helyszínnél állítsd be a két sugarat:

- **Megfigyelés:** ezen belül követjük az észleléseket.
- **Riasztás:** ezen belüli új, megfelelő műholdas észlelés indíthat értesítést.
  Nem lehet nagyobb a megfigyelésnél; a kettő lehet egyforma.

Frissítéskor a korábbi értesítési távolságodat őrizd meg riasztási sugárként.
Külön riasztási érték nélkül a meglévő helyszín megfigyelési sugara az alapérték.

### 2. Adatellátás ellenőrzése

Fejezd be az elérhető adatforrások beállítását. Nem minden forráshoz kell külön
fiók vagy kulcs. A számodra releváns hivatalos riportokat külön, az útmutatójuk
szerint engedélyezd; ezek nem indítják el a műholdas értesítési blueprintet.

Az integráció entitásai között nyisd meg a kiválasztott helyszín működésiállapot-
érzékelőjét. Ellenőrizd a helyszín nevét és a forrásállapotokat. Az első adatokra
várakozáskor várd meg a lekérést; hozzáférési hibánál ellenőrizd az érintett forrás
belépési adatait. A részleges vagy késő adatok korlátozott képet adnak.
A nulla észlelés nem jelent tűzmentességet.

### 3. Térkép és összefoglaló

A [natív térképpéldához](MONITORING_RADIUS_MAP.md#recommended-map-card) nem kell
külön IGNIS JavaScript-fájl. A helyszín körei a beállított sugarakat mutatják,
nem a tűz kiterjedését. Ha nincs tűzjelölő, az adatforrás állapotát is ellenőrizd.

0.39.0-tól rendszergazdaként a **Fejlesztői eszközök → Műveletek → TerraLyra
IGNIS: Dashboardkártya beállítása** műveletben válaszd a **Location summary**
kártyát. Először hagyd kikapcsolva a megerősítést, majd kövesd az
[eredményhez tartozó útmutatást](CARD_RESOURCES.md). Már regisztrált kártyánál
nincs teendő; új erőforrás hozzáadása után töltsd újra a böngészőt.

Kézi lehetőségként az opcionális összefoglalóhoz a **Beállítások → Dashboardok → Erőforrások** alatt
add hozzá egyszer a `/terralyra_ignis/cards/ignis-location-summary.js` címet,
**JavaScript-modul** típussal. Ezután a dashboard szerkesztőjében add hozzá az
**IGNIS location summary** kártyát, és válaszd ki a helyszínt a listából.
0.35.0-tól nem kell fájlt másolni. Helyszínenként egy kártyát használj.
Az előrejelzés hozzárendelése választható lépés. A 0.38.0-s verziótól
a szerkesztő listából kínálja a helyhez tartozó előrejelzéseket; lásd a
[kártya útmutatóját](LOCATION_SUMMARY_CARD.md). Ellenőrizd a helyszínt, a két
sugarat és az adatellátást a beállítások áttekintésében. Az értesítéshez továbbra
is az alábbi, külön blueprint-beállítás szükséges.
Régi `/local/` cím esetén a meglévő erőforrást módosítsd, ne adj hozzá második példányt.
Végül töltsd újra teljesen a böngészőt.

Közös kezdőkártyához az összefoglaló szerkesztőjében nyisd ki a **Térkép és
összefoglaló együtt** részt, majd válaszd a **Konfiguráció készítése** és a másolás
gombot. Illeszd be egy új **Kézi / Manual** dashboardkártyába, és mentés előtt
ellenőrizd az előnézetet. Ha a böngésző tiltja a vágólapot, a kijelölt szöveget
kézzel másold. A térkép minden engedélyezett IGNIS-helyszínt mutat; az összefoglaló
a kiválasztott ponthoz tartozik. A készítés nem ment dashboardot és nem kapcsol be
értesítést. Beállításmódosítás után készíts új konfigurációt, és az eredeti kártya
lecserélésekor ne hagyj két azonos összefoglalót.
[Részletes közös beállítás](LOCATION_SUMMARY_CARD.md#combined-map-and-summary-starter--04012).

Ha az összefoglaló nem szerepel a kártyaválasztóban, ellenőrizd a JavaScript-modul
erőforrást, majd töltsd újra teljesen a felületet. Üres helyszínlistánál ellenőrizd
a megfigyelt pontot az IGNIS beállításaiban, és várd meg az állapotérzékelőjét.
Ne forrásszámláló érzékelőt válassz helyette. A késő forrásadatot a kártya
újralétrehozása nem frissíti.

<a id="notification-blueprint-magyar"></a>

### 4. Értesítési blueprint

A **Beállítások → Automatizálások és jelenetek → Blueprintek** alatt importáld
az [értesítési blueprint](../blueprints/automation/terralyra_ignis/satellite_alert.yaml)
GitHub-fájlhivatkozását. Válaszd ki az IGNIS-példányt, a Companion App telefonját
és a nyelvet, majd mentsd. IGNIS 0.33.0+ és HA 2026.9+ szükséges hozzá.
Régi értesítés cseréjekor azt külön kapcsold ki, hogy ne érkezzen dupla üzenet.
Ellenőrizd a telefon értesítési engedélyét is.

Az IGNIS eszközön minden megfigyelt helyszínhez külön **mobilértesítések** kapcsoló
tartozik. Kikapcsolásával az adott helyszín némítható a hivatalos műholdas értesítési
blueprintben; ugyanabban az eseményben a többi helyszínről továbbra is érkezik üzenet.
A kapcsolók alapállapotban be vannak kapcsolva, és újraindítás után megőrzik az
állapotukat. Az egyedi automatizálásokat és a hatósági híreket nem szabályozzák;
az egyedileg módosított blueprinteket kézzel kell frissíteni.

Újraindításkor a meglévő események csendes alapállapotot adnak; nem küldünk róluk
ismét értesítést. Esemény nélküli kézi indítás sem küld üzenetet. Emiatt ne növeld
meg a riasztási sugarat pusztán azért, hogy értesítést kapj.

A beállítás kész, ha a helyszín, a két sugár és a forrásállapot ellenőrzött,
a térkép megnyílik, az automatizálás pedig a kívánt telefonra és nyelvre van állítva.
A HACS az integrációt és a csomagolt kártyafájlokat is frissíti. Frissítés után
indítsd újra a HA-t, majd töltsd újra teljesen a böngészőt vagy a Companion App
felületét. Az erőforrások útvonala marad; régi megjelenés esetén kövesd a
[verziójelöléses frissítés lépéseit](CARD_RESOURCES.md#magyar-egyszeri-átállás).
A korábbi hivatalos értesítési blueprint változatlan példánya automatikusan frissül.
Az egyedileg módosított példányt a rendszer nem írja felül: azt külön kell átnézni és
frissíteni. Az IGNIS törlése és újratelepítése után a mentett automatizálás csak akkor
követi automatikusan az új példányt, ha az az egyetlen rendelkezésre álló IGNIS-példány.
Több példány esetén válaszd ki újra a megfelelőt.
Az IGNIS értesítése nem helyettesíti a hivatalos hatósági figyelmeztetést.

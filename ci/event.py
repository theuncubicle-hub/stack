#!/usr/bin/env python3
"""Creates ASCENT's first In-App Event (Stack to Space Challenge) with media, as a draft.
Safe to run again: reuses the event if it already exists."""
import os, sys, time, hashlib, jwt, requests
BUNDLE, API = "com.theuncubicle.ascent", "https://api.appstoreconnect.apple.com"
REF = "Stack to Space Challenge 2026"
SCHEDULE = {"publishStart": "2026-12-18T17:00:00Z", "eventStart": "2026-12-22T15:00:00Z", "eventEnd": "2027-01-21T15:00:00Z"}
LOC = {"locale": "en-US", "name": "Stack to Space Challenge",
       "shortDescription": "Stack past floor 75 and break into orbit",
       "longDescription": "One tap, one floor. Over the holidays, build past the clouds into space and claim a spot on Highest Towers."}
for k, lim in (("name", 30), ("shortDescription", 50), ("longDescription", 120)):
    assert len(LOC[k]) <= lim, (k, len(LOC[k]))
token = jwt.encode({"iss": os.environ["ASC_ISSUER_ID"], "iat": int(time.time()), "exp": int(time.time()) + 1200, "aud": "appstoreconnect-v1"},
    os.environ["ASC_KEY_P8"], algorithm="ES256", headers={"kid": os.environ["ASC_KEY_ID"], "typ": "JWT"})
S = requests.Session(); S.headers["Authorization"] = f"Bearer {token}"
def call(m, p, body=None, ok404=False, **q):
    r = S.request(m, API + p, json=body, params=q or None, timeout=60)
    if r.status_code >= 400:
        if ok404: print(f"note: {m} {p} -> {r.status_code}"); return None
        sys.exit(f"::error::{m} {p} -> HTTP {r.status_code}: {r.text[:1500]}")
    return r.json() if r.text else {}
app_id = call("GET", "/v1/apps", **{"filter[bundleId]": BUNDLE})["data"][0]["id"]

terr = call("GET", f"/v1/apps/{app_id}/availableTerritories", ok404=True, limit=200)
territories = [t["id"] for t in terr["data"]] if terr and terr.get("data") else None
if not territories:
    av = call("GET", f"/v1/apps/{app_id}/appAvailabilityV2", ok404=True)
    if av:
        ta = call("GET", f"/v2/appAvailabilities/{av['data']['id']}/territoryAvailabilities", limit=200, include="territory")
        territories = [t["relationships"]["territory"]["data"]["id"] for t in ta["data"] if t["attributes"].get("available")]
if not territories:  # availability not set yet before 1.0: use every territory but China mainland; re-run at submission to match.
    allt = call("GET", "/v1/territories", limit=200)["data"]
    territories = [t["id"] for t in allt if t["id"] != "CHN"]
print("Territories:", len(territories or []))
if not territories: sys.exit("::error::Could not read the app's territories.")

events = call("GET", f"/v1/apps/{app_id}/appEvents", limit=50)["data"]
ev = next((e for e in events if e["attributes"]["referenceName"] == REF), None)
if not ev:
    ev = call("POST", "/v1/appEvents", {"data": {"type": "appEvents", "attributes": {
        "referenceName": REF, "badge": "CHALLENGE", "primaryLocale": "en-US", "priority": "NORMAL",
        "purpose": "APPROPRIATE_FOR_ALL_USERS",
        "purchaseRequirement": "NO_COST_ASSOCIATED",
        "territorySchedules": [{"territories": territories, **SCHEDULE}]},
        "relationships": {"app": {"data": {"type": "apps", "id": app_id}}}}})["data"]
call("PATCH", f"/v1/appEvents/{ev['id']}", {"data": {"type": "appEvents", "id": ev["id"], "attributes": {
    "deepLink": "ascentgame://event/space", "territorySchedules": [{"territories": territories, **SCHEDULE}]}}})
print("Event:", ev["id"], ev["attributes"].get("eventState"))

locs = call("GET", f"/v1/appEvents/{ev['id']}/localizations")["data"]
loc = next((l for l in locs if l["attributes"]["locale"] == "en-US"), None)
attrs = {k: v for k, v in LOC.items() if k != "locale"}
if loc:
    call("PATCH", f"/v1/appEventLocalizations/{loc['id']}", {"data": {"type": "appEventLocalizations", "id": loc["id"], "attributes": attrs}})
else:
    loc = call("POST", "/v1/appEventLocalizations", {"data": {"type": "appEventLocalizations", "attributes": LOC,
        "relationships": {"appEvent": {"data": {"type": "appEvents", "id": ev["id"]}}}}})["data"]

have = call("GET", f"/v1/appEventLocalizations/{loc['id']}/appEventScreenshots")["data"]
have_types = {h["attributes"]["appEventAssetType"] for h in have}
for f, kind in (("ci/event/event_card.png", "EVENT_CARD"), ("ci/event/event_details.png", "EVENT_DETAILS_PAGE")):
    if kind in have_types: print("media exists", kind); continue
    data = open(f, "rb").read()
    shot = call("POST", "/v1/appEventScreenshots", {"data": {"type": "appEventScreenshots",
        "attributes": {"fileName": os.path.basename(f), "fileSize": len(data), "appEventAssetType": kind},
        "relationships": {"appEventLocalization": {"data": {"type": "appEventLocalizations", "id": loc["id"]}}}}})["data"]
    for op in shot["attributes"]["uploadOperations"]:
        r = requests.request(op["method"], op["url"], data=data[op["offset"]:op["offset"] + op["length"]],
                             headers={h["name"]: h["value"] for h in op["requestHeaders"]}, timeout=120)
        if r.status_code >= 400: sys.exit(f"::error::upload {f} -> {r.status_code}")
    call("PATCH", f"/v1/appEventScreenshots/{shot['id']}", {"data": {"type": "appEventScreenshots", "id": shot["id"],
        "attributes": {"uploaded": True}}})
    print("uploaded", kind)

print("::notice title=In-App Event::Saved as a draft. It goes to Apple together with ASCENT 1.0 (Apple requires that for a first release).")

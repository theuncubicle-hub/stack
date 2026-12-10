#!/usr/bin/env python3
"""One-time App Store Connect setup for ASCENT. Safe to run again.
- Turns on Game Center and creates the "Highest Towers" leaderboard (ascent.highscore).
- Creates the $2.99 non-consumable "Remove Ads" purchase, available everywhere."""
import os, sys, time
import jwt, requests

BUNDLE = "com.theuncubicle.ascent"
LEADERBOARD = "ascent.highscore"
IAP_ID = "com.theuncubicle.ascent.removeads"
IAP_PRICE = "2.99"
API = "https://api.appstoreconnect.apple.com"
token = jwt.encode(
    {"iss": os.environ["ASC_ISSUER_ID"], "iat": int(time.time()), "exp": int(time.time()) + 1200, "aud": "appstoreconnect-v1"},
    os.environ["ASC_KEY_P8"], algorithm="ES256", headers={"kid": os.environ["ASC_KEY_ID"], "typ": "JWT"})
S = requests.Session(); S.headers["Authorization"] = f"Bearer {token}"
problems = 0


def call(method, path, body=None, **params):
    global problems
    r = S.request(method, API + path, json=body, params=params or None, timeout=30)
    if r.status_code >= 400:
        problems += 1
        print(f"::warning::{method} {path} -> HTTP {r.status_code}: {r.text[:700]}")
        return None
    return r.json() if r.text else {}


apps = call("GET", "/v1/apps", **{"filter[bundleId]": BUNDLE})
if not apps or not apps["data"]:
    sys.exit("::error::No app with bundle ID " + BUNDLE + " in App Store Connect yet.")
app_id = apps["data"][0]["id"]
print("App:", apps["data"][0]["attributes"]["name"], app_id)

# ---------- Game Center ----------
detail = call("GET", f"/v1/apps/{app_id}/gameCenterDetail")
gc_id = detail and detail.get("data") and detail["data"]["id"]
if not gc_id:
    made = call("POST", "/v1/gameCenterDetails", {"data": {"type": "gameCenterDetails",
        "relationships": {"app": {"data": {"type": "apps", "id": app_id}}}}})
    gc_id = made and made["data"]["id"]
if gc_id:
    print("Game Center detail:", gc_id)
    boards = call("GET", f"/v1/gameCenterDetails/{gc_id}/gameCenterLeaderboards", limit=50) or {"data": []}
    board = next((b for b in boards["data"] if b["attributes"].get("vendorIdentifier") == LEADERBOARD), None)
    if not board:
        made = call("POST", "/v1/gameCenterLeaderboards", {"data": {"type": "gameCenterLeaderboards",
            "attributes": {"referenceName": "High Score", "vendorIdentifier": LEADERBOARD,
                           "defaultFormatter": "INTEGER", "submissionType": "BEST_SCORE", "scoreSortType": "DESC"},
            "relationships": {"gameCenterDetail": {"data": {"type": "gameCenterDetails", "id": gc_id}}}}})
        board = made and made["data"]
    if board:
        print("Leaderboard:", board["id"], LEADERBOARD)
        locs = call("GET", f"/v1/gameCenterLeaderboards/{board['id']}/localizations") or {"data": []}
        if not any(l["attributes"].get("locale") == "en-US" for l in locs["data"]):
            call("POST", "/v1/gameCenterLeaderboardLocalizations", {"data": {"type": "gameCenterLeaderboardLocalizations",
                "attributes": {"locale": "en-US", "name": "Highest Towers", "formatterSuffix": " floors", "formatterSuffixSingular": " floor"},
                "relationships": {"gameCenterLeaderboard": {"data": {"type": "gameCenterLeaderboards", "id": board["id"]}}}}})
        print("::notice title=Game Center::Leaderboard 'Highest Towers' is set up.")

# ---------- Remove Ads purchase ----------
iaps = call("GET", f"/v1/apps/{app_id}/inAppPurchasesV2", limit=50, **{"filter[productId]": IAP_ID}) or {"data": []}
iap = iaps["data"][0] if iaps["data"] else None
if not iap:
    made = call("POST", "/v2/inAppPurchases", {"data": {"type": "inAppPurchases",
        "attributes": {"name": "Remove Ads", "productId": IAP_ID, "inAppPurchaseType": "NON_CONSUMABLE",
                       "reviewNote": "Removes the banner and between-run ads. The optional rewarded Keep Stacking ad stays available."},
        "relationships": {"app": {"data": {"type": "apps", "id": app_id}}}}})
    iap = made and made["data"]
if iap:
    iap_id = iap["id"]
    print("Remove Ads purchase:", iap_id, iap["attributes"].get("state"))
    locs = call("GET", f"/v2/inAppPurchases/{iap_id}/inAppPurchaseLocalizations") or {"data": []}
    if not any(l["attributes"].get("locale") == "en-US" for l in locs["data"]):
        call("POST", "/v1/inAppPurchaseLocalizations", {"data": {"type": "inAppPurchaseLocalizations",
            "attributes": {"locale": "en-US", "name": "Remove Ads", "description": "Play with no banner or between-run ads."},
            "relationships": {"inAppPurchaseV2": {"data": {"type": "inAppPurchases", "id": iap_id}}}}})
    # Price: $2.99 in the U.S., Apple's equivalents everywhere else.
    sched = call("GET", f"/v2/inAppPurchases/{iap_id}/iapPriceSchedule")
    has_price = False
    if sched and sched.get("data"):
        manual = call("GET", f"/v1/inAppPurchasePriceSchedules/{sched['data']['id']}/manualPrices", limit=5) or {"data": []}
        has_price = bool(manual["data"])
    if not has_price:
        point = None
        url = f"/v2/inAppPurchases/{iap_id}/pricePoints"
        page = call("GET", url, limit=200, **{"filter[territory]": "USA"})
        while page and not point:
            point = next((p for p in page["data"] if p["attributes"].get("customerPrice") == IAP_PRICE), None)
            nxt = page.get("links", {}).get("next")
            page = None if point or not nxt else (lambda r: r.json() if r.ok else None)(S.get(nxt, timeout=30))
        if point:
            call("POST", "/v1/inAppPurchasePriceSchedules", {
                "data": {"type": "inAppPurchasePriceSchedules", "relationships": {
                    "inAppPurchase": {"data": {"type": "inAppPurchases", "id": iap_id}},
                    "baseTerritory": {"data": {"type": "territories", "id": "USA"}},
                    "manualPrices": {"data": [{"type": "inAppPurchasePrices", "id": "${price}"}]}}},
                "included": [{"type": "inAppPurchasePrices", "id": "${price}", "attributes": {"startDate": None},
                              "relationships": {"inAppPurchasePricePoint": {"data": {"type": "inAppPurchasePricePoints", "id": point["id"]}}}}]})
            print("Price set to $" + IAP_PRICE)
        else:
            print("::warning::Could not find the $" + IAP_PRICE + " price point")
    # Availability: every territory, including new ones.
    avail = call("GET", f"/v2/inAppPurchases/{iap_id}/inAppPurchaseAvailability")
    if not (avail and avail.get("data")):
        terr, nxt = [], "/v1/territories?limit=200"
        while nxt:
            r = S.get(nxt if nxt.startswith("http") else API + nxt, timeout=30)
            if not r.ok: break
            j = r.json(); terr += [{"type": "territories", "id": t["id"]} for t in j["data"]]; nxt = j.get("links", {}).get("next")
        call("POST", "/v1/inAppPurchaseAvailabilities", {"data": {"type": "inAppPurchaseAvailabilities",
            "attributes": {"availableInNewTerritories": True},
            "relationships": {"inAppPurchase": {"data": {"type": "inAppPurchases", "id": iap_id}},
                              "availableTerritories": {"data": terr}}}})
        print(f"Available in {len(terr)} territories")
    print("::notice title=Remove Ads::" + IAP_ID + " set up at $" + IAP_PRICE)

if problems:
    print(f"::warning title=Setup::{problems} request(s) failed, see warnings above")

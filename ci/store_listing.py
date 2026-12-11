#!/usr/bin/env python3
"""ASCENT 1.0 App Store listing in App Store Connect: app info (category, age rating,
content rights), free price + availability (China mainland left out), text for 14
locales, screenshots and App Previews (iPhone + iPad), review contact/notes, the Remove
Ads review screenshot, build 8, an App Store featuring nomination, and submission.
Steps: blank = all setup. `submit` submits the version + the In-App Event. Safe to re-run."""
import hashlib, json, os, sys, time, glob
import jwt, requests
sys.path.insert(0, os.path.dirname(__file__))
from listing_text import LOCALES, check

BUNDLE, API, VERSION, BUILD = "com.theuncubicle.ascent", "https://api.appstoreconnect.apple.com", "1.0", os.environ.get("BUILD", "8")
EVENT_REF = "Stack to Space Challenge 2026"
IAP_ID = "com.theuncubicle.ascent.removeads"
SUPPORT, MARKETING = "https://theuncubicle-hub.github.io/ascent/", "https://theuncubicle-hub.github.io/"
PRIVACY = "https://theuncubicle-hub.github.io/ascent/privacy.html"
ONLY = set(a for a in sys.argv[1:] if a)
REVIEW = {"contactFirstName": "Michael", "contactLastName": "Bartlett", "contactPhone": "+1 719-582-8344",
          "contactEmail": "theuncubicle@gmail.com", "demoAccountRequired": False, "notes": (
    "ASCENT is a one-tap tower stacking game for iPhone and iPad. No account or login.\n\n"
    "HOW TO PLAY: tap anywhere on the menu to start. A floor slides above the tower; tap to drop it. "
    "Overhang is sliced off; a complete miss ends the run. Every 25 floors the sky changes (City, Clouds, "
    "Stratosphere, Orbit, Deep Space).\n\n"
    "ADS: Google AdMob. A banner shows on the menu only, an interstitial may show between runs (at most every "
    "3rd run, no more than once per 2 minutes), and an optional rewarded ad lets the player keep stacking once per run. "
    "The ATT prompt and Google's consent form (UMP) appear before ads where required.\n\n"
    "IN-APP PURCHASE: 'Remove Ads' (com.theuncubicle.ascent.removeads, non-consumable, $2.99) removes the banner and "
    "between-run ads; the optional rewarded revive stays available. Find it on the main menu (REMOVE ADS); "
    "Restore Purchases is in Settings (gear icon).\n\n"
    "GAME CENTER: 'Highest Towers' leaderboard (trophy icon on the menu).\n\n"
    "IN-APP EVENT: 'Stack to Space Challenge' is submitted with this version. Its deep link "
    "ascentgame://event/space opens the game ready to play.")}
problems = []
if check():
    sys.exit("::error::text too long: " + "; ".join(check()))
token = jwt.encode({"iss": os.environ["ASC_ISSUER_ID"], "iat": int(time.time()), "exp": int(time.time()) + 1200,
                    "aud": "appstoreconnect-v1"}, os.environ["ASC_KEY_P8"], algorithm="ES256",
                   headers={"kid": os.environ["ASC_KEY_ID"], "typ": "JWT"})
S = requests.Session(); S.headers["Authorization"] = f"Bearer {token}"


def call(m, p, body=None, soft=False, **q):
    r = S.request(m, API + p if p.startswith("/") else p, json=body, params=q or None, timeout=90)
    if r.status_code >= 400:
        msg = f"{m} {p} -> HTTP {r.status_code}: {r.text[:1200]}"
        print(("note: " if soft else "::warning::") + msg)
        if not soft: problems.append(msg)
        return None
    return r.json() if r.text else {}


def step(n): return not ONLY or n in ONLY


def pages(path, **q):
    out, r = [], call("GET", path, **q)
    while r:
        out += r["data"]; nxt = r.get("links", {}).get("next")
        r = call("GET", nxt) if nxt else None
    return out


def upload(kind, parent_type, parent_id, rel, f, extra=None):
    data = open(f, "rb").read()
    res = call("POST", f"/v1/{kind}", {"data": {"type": kind, "attributes": {"fileName": os.path.basename(f), "fileSize": len(data), **(extra or {})},
               "relationships": {rel: {"data": {"type": parent_type, "id": parent_id}}}}})
    if not res: return None
    obj = res["data"]
    for op in obj["attributes"]["uploadOperations"]:
        r = requests.request(op["method"], op["url"], data=data[op["offset"]:op["offset"] + op["length"]],
                             headers={h["name"]: h["value"] for h in op["requestHeaders"]}, timeout=180)
        if r.status_code >= 400: problems.append(f"upload {f}: {r.status_code}"); return None
    call("PATCH", f"/v1/{kind}/{obj['id']}", {"data": {"type": kind, "id": obj["id"],
         "attributes": {"uploaded": True, "sourceFileChecksum": hashlib.md5(data).hexdigest()}}})
    print("  uploaded", os.path.basename(f), "->", kind)
    return obj["id"]


app = call("GET", "/v1/apps", **{"filter[bundleId]": BUNDLE})["data"][0]; app_id = app["id"]
print("App", app_id, app["attributes"]["name"])
infos = call("GET", f"/v1/apps/{app_id}/appInfos")["data"]
info = next((i for i in infos if (i["attributes"].get("appStoreState") or i["attributes"].get("state")) not in ("READY_FOR_SALE", "READY_FOR_DISTRIBUTION")), infos[0])
vers = call("GET", f"/v1/apps/{app_id}/appStoreVersions", **{"filter[platform]": "IOS"})["data"]
ver = next(v for v in vers if v["attributes"]["versionString"] == VERSION)
print("Version", VERSION, ver["attributes"]["appStoreState"])

if "status" in ONLY:
    print(json.dumps(info["attributes"], indent=0)[:600])
    print("locales:", [l["attributes"]["locale"] for l in call("GET", f"/v1/appInfos/{info['id']}/appInfoLocalizations")["data"]])
    print("ver attrs:", ver["attributes"])
    print("build:", call("GET", f"/v1/appStoreVersions/{ver['id']}/build", soft=True))
    print("iap:", [(i["attributes"]["productId"], i["attributes"].get("state")) for i in call("GET", f"/v1/apps/{app_id}/inAppPurchasesV2")["data"]])
    print("events:", [(e["attributes"]["referenceName"], e["attributes"].get("eventState")) for e in call("GET", f"/v1/apps/{app_id}/appEvents")["data"]])
    sys.exit(0)

if step("info"):
    call("PATCH", f"/v1/appInfos/{info['id']}", {"data": {"type": "appInfos", "id": info["id"], "relationships": {
        "primaryCategory": {"data": {"type": "appCategories", "id": "GAMES"}},
        "primarySubcategoryOne": {"data": {"type": "appCategories", "id": "GAMES_CASUAL"}},
        "primarySubcategoryTwo": {"data": {"type": "appCategories", "id": "GAMES_ACTION"}}}}})
    call("PATCH", f"/v1/apps/{app_id}", {"data": {"type": "apps", "id": app_id, "attributes": {"contentRightsDeclaration": "DOES_NOT_USE_THIRD_PARTY_CONTENT"}}})
    print("  category Games > Casual / Action, content rights set")

if step("age"):
    ad = call("GET", f"/v1/appInfos/{info['id']}/ageRatingDeclaration")["data"]
    new = {}
    for k, v in ad["attributes"].items():
        if k.endswith(("Url", "Number")) or k in ("kidsAgeBand",): continue
        if k.startswith("advertising"): new[k] = True; continue
        if isinstance(v, bool) or (v is None and k.startswith(("is", "has", "unrestricted", "gambling", "lootBox", "messaging", "parental", "userGenerated", "ageAssurance", "healthOrWellness"))):
            new[k] = False
        elif isinstance(v, str) or v is None:
            new[k] = "NONE"
    if "ageRatingOverrideV2" in new: new.pop("ageRatingOverride", None)
    for _ in range(8):
        r = S.patch(API + f"/v1/ageRatingDeclarations/{ad['id']}", json={"data": {"type": "ageRatingDeclarations", "id": ad["id"], "attributes": new}}, timeout=60)
        if r.status_code < 400: print("  age rating set (no objectionable content; ads: yes)"); break
        changed = False
        for e in r.json().get("errors", []):
            k = e.get("source", {}).get("pointer", "").split("/")[-1]; det = e.get("detail", "")
            if k in new:
                if "BOOLEAN" in det and new[k] not in (True, False): new[k] = False; changed = True
                elif ("STRING" in det or "one of" in det) and new[k] != "NONE": new[k] = "NONE"; changed = True
                elif "not" in det.lower() and "allowed" in det.lower(): new.pop(k); changed = True
        if not changed: problems.append("age: " + r.text[:500]); print("::warning::age", r.text[:500]); break

if step("price"):
    sched = call("GET", f"/v1/apps/{app_id}/appPriceSchedule", soft=True)
    has = sched and sched.get("data") and call("GET", f"/v1/appPriceSchedules/{sched['data']['id']}/manualPrices", soft=True, limit=2)
    if has and has.get("data"):
        print("  price already set")
    else:
        free = next((p for p in pages(f"/v1/apps/{app_id}/appPricePoints", **{"filter[territory]": "USA", "limit": 200})
                     if float(p["attributes"]["customerPrice"]) == 0), None)
        if free and call("POST", "/v1/appPriceSchedules", {"data": {"type": "appPriceSchedules", "relationships": {
                "app": {"data": {"type": "apps", "id": app_id}}, "baseTerritory": {"data": {"type": "territories", "id": "USA"}},
                "manualPrices": {"data": [{"type": "appPrices", "id": "${p1}"}]}}},
                "included": [{"type": "appPrices", "id": "${p1}", "attributes": {"startDate": None},
                              "relationships": {"appPricePoint": {"data": {"type": "appPricePoints", "id": free["id"]}}}}]}):
            print("  price: Free")
    av = call("GET", f"/v1/apps/{app_id}/appAvailabilityV2", soft=True)
    if not (av and av.get("data")):
        terrs = [t["id"] for t in pages("/v1/territories", limit=200)]
        inc = [{"type": "territoryAvailabilities", "id": f"${{t{i}}}", "attributes": {"available": t != "CHN", "releaseDate": None, "preOrderEnabled": False},
                "relationships": {"territory": {"data": {"type": "territories", "id": t}}}} for i, t in enumerate(terrs)]
        if call("POST", "/v2/appAvailabilities", {"data": {"type": "appAvailabilities", "attributes": {"availableInNewTerritories": True},
                "relationships": {"app": {"data": {"type": "apps", "id": app_id}},
                                  "territoryAvailabilities": {"data": [{"type": "territoryAvailabilities", "id": x["id"]} for x in inc]}}}, "included": inc}):
            print(f"  available in {len(terrs) - 1} countries (China mainland left out)")
    else:
        print("  availability already set")

if step("text"):
    ilocs = {l["attributes"]["locale"]: l for l in call("GET", f"/v1/appInfos/{info['id']}/appInfoLocalizations", limit=50)["data"]}
    for loc, f in LOCALES.items():
        attrs = {"name": f["name"], "subtitle": f["subtitle"], "privacyPolicyUrl": PRIVACY}
        if loc in ilocs:
            ok = call("PATCH", f"/v1/appInfoLocalizations/{ilocs[loc]['id']}", {"data": {"type": "appInfoLocalizations", "id": ilocs[loc]["id"], "attributes": attrs}}, soft=True)
        else:
            ok = call("POST", "/v1/appInfoLocalizations", {"data": {"type": "appInfoLocalizations", "attributes": {"locale": loc, **attrs},
                      "relationships": {"appInfo": {"data": {"type": "appInfos", "id": info["id"]}}}}}, soft=True)
        if not ok and loc != "en-US":  # name taken in that store: fall back to the English name
            attrs["name"] = LOCALES["en-US"]["name"]
            if loc in ilocs:
                ok = call("PATCH", f"/v1/appInfoLocalizations/{ilocs[loc]['id']}", {"data": {"type": "appInfoLocalizations", "id": ilocs[loc]["id"], "attributes": attrs}})
            else:
                ok = call("POST", "/v1/appInfoLocalizations", {"data": {"type": "appInfoLocalizations", "attributes": {"locale": loc, **attrs},
                          "relationships": {"appInfo": {"data": {"type": "appInfos", "id": info["id"]}}}}})
        print(("  ok   " if ok else "  FAIL ") + "name/subtitle " + loc + ("" if attrs["name"] == f["name"] else " (English name)"))
    call("PATCH", f"/v1/appStoreVersions/{ver['id']}", {"data": {"type": "appStoreVersions", "id": ver["id"],
         "attributes": {"copyright": "2026 Uncubicle Labs", "releaseType": "MANUAL"}}})
    vlocs = {l["attributes"]["locale"]: l for l in call("GET", f"/v1/appStoreVersions/{ver['id']}/appStoreVersionLocalizations", limit=50)["data"]}
    for loc, f in LOCALES.items():
        attrs = {"description": f["description"], "keywords": f["keywords"], "promotionalText": f["promotionalText"],
                 "supportUrl": SUPPORT, "marketingUrl": MARKETING}
        if loc in vlocs:
            ok = call("PATCH", f"/v1/appStoreVersionLocalizations/{vlocs[loc]['id']}", {"data": {"type": "appStoreVersionLocalizations", "id": vlocs[loc]["id"], "attributes": attrs}})
        else:
            ok = call("POST", "/v1/appStoreVersionLocalizations", {"data": {"type": "appStoreVersionLocalizations", "attributes": {"locale": loc, **attrs},
                      "relationships": {"appStoreVersion": {"data": {"type": "appStoreVersions", "id": ver["id"]}}}}})
        print(("  ok   " if ok else "  FAIL ") + "store text " + loc)

if step("review"):
    cur = call("GET", f"/v1/appStoreVersions/{ver['id']}/appStoreReviewDetail", soft=True)
    if cur and cur.get("data"):
        call("PATCH", f"/v1/appStoreReviewDetails/{cur['data']['id']}", {"data": {"type": "appStoreReviewDetails", "id": cur["data"]["id"], "attributes": REVIEW}})
    else:
        call("POST", "/v1/appStoreReviewDetails", {"data": {"type": "appStoreReviewDetails", "attributes": REVIEW,
             "relationships": {"appStoreVersion": {"data": {"type": "appStoreVersions", "id": ver["id"]}}}}})
    print("  review contact + notes set")

if step("media"):
    en = next(l for l in call("GET", f"/v1/appStoreVersions/{ver['id']}/appStoreVersionLocalizations", limit=50)["data"] if l["attributes"]["locale"] == "en-US")
    for display, folder in (("APP_IPHONE_67", "iphone"), ("APP_IPAD_PRO_3GEN_129", "ipad")):
        sets = call("GET", f"/v1/appStoreVersionLocalizations/{en['id']}/appScreenshotSets")["data"]
        s = next((x for x in sets if x["attributes"]["screenshotDisplayType"] == display), None)
        if not s:
            s = call("POST", "/v1/appScreenshotSets", {"data": {"type": "appScreenshotSets", "attributes": {"screenshotDisplayType": display},
                     "relationships": {"appStoreVersionLocalization": {"data": {"type": "appStoreVersionLocalizations", "id": en["id"]}}}}})["data"]
        for o in call("GET", f"/v1/appScreenshotSets/{s['id']}/appScreenshots", limit=20)["data"]:
            call("DELETE", f"/v1/appScreenshots/{o['id']}")
        ids = [i for i in (upload("appScreenshots", "appScreenshotSets", s["id"], "appScreenshotSet", f)
                           for f in sorted(glob.glob(f"store/screens/{folder}/*.png"))) if i]
        if ids:
            call("PATCH", f"/v1/appScreenshotSets/{s['id']}/relationships/appScreenshots", {"data": [{"type": "appScreenshots", "id": i} for i in ids]})
    for ptype, f in (("IPHONE_67", "store/preview/ascent_preview_iphone.mp4"), ("IPAD_PRO_3GEN_129", "store/preview/ascent_preview_ipad.mp4")):
        if not os.path.exists(f): continue
        sets = call("GET", f"/v1/appStoreVersionLocalizations/{en['id']}/appPreviewSets")["data"]
        s = next((x for x in sets if x["attributes"]["previewType"] == ptype), None)
        if not s:
            s = call("POST", "/v1/appPreviewSets", {"data": {"type": "appPreviewSets", "attributes": {"previewType": ptype},
                     "relationships": {"appStoreVersionLocalization": {"data": {"type": "appStoreVersionLocalizations", "id": en["id"]}}}}})["data"]
        for o in call("GET", f"/v1/appPreviewSets/{s['id']}/appPreviews", limit=5)["data"]:
            call("DELETE", f"/v1/appPreviews/{o['id']}")
        upload("appPreviews", "appPreviewSets", s["id"], "appPreviewSet", f, {"mimeType": "video/mp4", "previewFrameTimeCode": "00:00:10:00"})

if step("iap"):
    iap = next(i for i in call("GET", f"/v1/apps/{app_id}/inAppPurchasesV2")["data"] if i["attributes"]["productId"] == IAP_ID)
    cur = call("GET", f"/v2/inAppPurchases/{iap['id']}/appStoreReviewScreenshot", soft=True)
    if cur and cur.get("data"):
        print("  Remove Ads review screenshot already there")
    else:
        upload("inAppPurchaseAppStoreReviewScreenshots", "inAppPurchases", iap["id"], "inAppPurchaseV2", "store/iap_review.png")
    print("  Remove Ads state:", call("GET", f"/v2/inAppPurchases/{iap['id']}")["data"]["attributes"].get("state"))

if step("build"):
    b = call("GET", "/v1/builds", **{"filter[app]": app_id, "filter[version]": BUILD, "filter[preReleaseVersion.platform]": "IOS"})["data"]
    if not b: problems.append(f"build {BUILD} not found")
    else:
        b = b[0]
        if b["attributes"].get("usesNonExemptEncryption") is None:
            call("PATCH", f"/v1/builds/{b['id']}", {"data": {"type": "builds", "id": b["id"], "attributes": {"usesNonExemptEncryption": False}}})
        call("PATCH", f"/v1/appStoreVersions/{ver['id']}/relationships/build", {"data": {"type": "builds", "id": b["id"]}})
        print(f"  build {BUILD} ({b['attributes']['processingState']}) attached")

if "nominate" in ONLY:
    body = {"data": {"type": "nominations", "attributes": {
        "name": "ASCENT: Stack to Space launch", "type": "APP_LAUNCH", "submitted": True,
        "description": "ASCENT is a new one-tap tower stacking game from solo indie developer Michael Bartlett (Uncubicle Labs, Colorado Springs). "
                       "Players drop sliding floors to build a tower from the city streets through the clouds, the stratosphere and orbit into deep space, "
                       "with a new twist every 25 floors, perfect-drop streaks that turn the tower gold, and unlockable building styles. "
                       "It launches with the Stack to Space Challenge In-App Event over the holidays (Dec 22 – Jan 21) and plays on iPhone and iPad.",
        "publishStartDate": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + 7 * 86400)),
        "deviceFamilies": ["IPHONE", "IPAD"], "hasInAppEvents": True, "launchInSelectMarketsFirst": False, "preOrderEnabled": False,
        "supplementalMaterialsUris": ["https://theuncubicle-hub.github.io/ascent/press/"], "notes": "Press kit with screenshots and key art at the link above."},
        "relationships": {"relatedApps": {"data": [{"type": "apps", "id": app_id}]}}}}
    r = call("POST", "/v1/nominations", body, soft=True)
    print("  featuring nomination:", "submitted" if r else "not accepted (see note)")

if "submit" in ONLY and not problems:
    events = call("GET", f"/v1/apps/{app_id}/appEvents", limit=50)["data"]
    ev = next((e for e in events if e["attributes"]["referenceName"] == EVENT_REF), None)
    subs = call("GET", "/v1/reviewSubmissions", **{"filter[app]": app_id, "filter[platform]": "IOS"})["data"]
    sub = next((x for x in subs if x["attributes"]["state"] in ("READY_FOR_REVIEW", "UNRESOLVED_ISSUES")), None) or \
        call("POST", "/v1/reviewSubmissions", {"data": {"type": "reviewSubmissions", "attributes": {"platform": "IOS"},
             "relationships": {"app": {"data": {"type": "apps", "id": app_id}}}}})["data"]
    items = call("GET", f"/v1/reviewSubmissions/{sub['id']}/items", include="appStoreVersion,appEvent")["data"]
    print("  draft items:", len(items))
    if not any(i.get("relationships", {}).get("appStoreVersion", {}).get("data") for i in items):
        call("POST", "/v1/reviewSubmissionItems", {"data": {"type": "reviewSubmissionItems", "relationships": {
             "reviewSubmission": {"data": {"type": "reviewSubmissions", "id": sub["id"]}},
             "appStoreVersion": {"data": {"type": "appStoreVersions", "id": ver["id"]}}}}})
    if ev and not any(i.get("relationships", {}).get("appEvent", {}).get("data") for i in items):
        call("POST", "/v1/reviewSubmissionItems", {"data": {"type": "reviewSubmissionItems", "relationships": {
             "reviewSubmission": {"data": {"type": "reviewSubmissions", "id": sub["id"]}},
             "appEvent": {"data": {"type": "appEvents", "id": ev["id"]}}}}})
    if not problems:
        r = call("PATCH", f"/v1/reviewSubmissions/{sub['id']}", {"data": {"type": "reviewSubmissions", "id": sub["id"], "attributes": {"submitted": True}}})
        if r: print("  SUBMITTED:", r["data"]["attributes"]["state"])

print("\nDone." if not problems else "\nProblems:\n" + "\n".join(problems))
sys.exit(1 if problems else 0)

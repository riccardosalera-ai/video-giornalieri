"""Controllo di Buffer: organizzazioni, canali collegati e campi accettati da createPost.

  BUFFER_API_KEY=... python scripts/buffer_check.py
"""
import json, os, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import buffer_api as b

orgs = b.gql("query { account { organizations { id name } } }")["account"]["organizations"]
print("Organizzazioni:", json.dumps(orgs, indent=1))
for o in orgs:
    print(f"\nCanali di {o['name']}:")
    for c in b.channels(o["id"]):
        print(f"  - {c['service']:10} {c.get('displayName') or c['name']}  (id {c['id']})")

for t in ("CreatePostInput", "PostInputMetaData", "YoutubePostMetadataInput", "InstagramPostMetadataInput", "TiktokPostMetadataInput"):
    try:
        r = b.gql('query { __type(name: "%s") { name inputFields { name type { name kind ofType { name } } } } }' % t)
        tp = r["__type"]
        if tp:
            print(f"\n{t}: " + ", ".join(f["name"] for f in tp["inputFields"] or []))
    except RuntimeError as e:
        print(f"{t}: {e}")

tipi = b.gql("query { __schema { types { name kind } } }")["__schema"]["types"]
for t in tipi:
    if any(k in t["name"].lower() for k in ("youtube", "playlist")):
        r = b.gql('query { __type(name: "%s") { name kind inputFields { name type { name kind ofType { name } } } fields { name } enumValues { name } } }' % t["name"])["__type"]
        campi = [f["name"] for f in (r.get("inputFields") or r.get("fields") or r.get("enumValues") or [])]
        print(f"\n{t['name']} ({t['kind']}): {', '.join(campi)}")

# Stato dei post recenti (per capire se un video non e' uscito davvero)
q = b.gql('query { __type(name: "Query") { fields { name args { name type { name kind ofType { name } } } } } }')["__type"]["fields"]
print("\nQuery:", ", ".join(f["name"] + "(" + ",".join(a["name"] for a in f["args"]) + ")" for f in q))
for nome in ("PostsInput", "PostsFiltersInput", "Post", "PostStatus", "PostError"):
    try:
        tp = b.gql('query { __type(name: "%s") { name kind inputFields { name } fields { name } enumValues { name } } }' % nome)["__type"]
        if tp:
            print(f"{nome}: " + ", ".join(x["name"] for x in (tp.get("inputFields") or tp.get("fields") or tp.get("enumValues") or [])))
    except RuntimeError as e:
        print(nome, e)

org = orgs[0]["id"]
try:
    tp = b.gql('query { __type(name: "PostError") { fields { name } } }')["__type"]
    campi_err = " ".join(f["name"] for f in tp["fields"]) if tp else ""
except RuntimeError:
    campi_err = ""
err = "error { " + campi_err + " }" if campi_err else ""
r = b.gql('query($i: PostsInput!) { posts(first: 30, input: $i) { edges { node { id status channelService sentAt dueAt externalLink %s text } } } }' % err,
          {"i": {"organizationId": org, "sort": [{"field": "dueAt", "direction": "desc"}]}})
print("\nUltimi post:")
for e in r["posts"]["edges"]:
    n = e["node"]
    print(f"  {n['channelService']:9} {n['status']:8} {n.get('sentAt') or n.get('dueAt')} {n.get('externalLink') or ''} {n.get('error') or ''} | {(n.get('text') or '')[:50]}")

for nome in ("PostError", "DailyPostingLimitsInput", "DailyPostingLimit", "DailyPostingLimitStatus"):
    try:
        tp = b.gql('query { __type(name: "%s") { kind inputFields { name } fields { name type { name kind ofType { name } } } } }' % nome)["__type"]
        print(nome, json.dumps(tp)[:600])
    except RuntimeError as e:
        print(nome, e)
yt = [c["id"] for c in b.channels(org) if c["service"] == "youtube"]
try:
    r = b.gql('query($i: PostsInput!) { posts(first: 10, input: $i) { edges { node { id status channelService dueAt error { message } } } } }',
              {"i": {"organizationId": org, "filter": {"status": ["error"]}}})
    for e in r["posts"]["edges"]:
        print("ERRORE:", e["node"])
except RuntimeError as e:
    print("errori:", e)

import datetime
for c in b.channels(org):
    try:
        r = b.gql('query($i: DailyPostingLimitsInput!) { dailyPostingLimits(input: $i) { channelId isAtLimit limit scheduled sent } }',
                  {"i": {"channelIds": [c["id"]], "date": datetime.date.today().isoformat()}})
        print("LIMITE", c["service"], r["dailyPostingLimits"])
    except RuntimeError as e:
        print("LIMITE", c["service"], e)

arg = [a for f in q if f["name"] == "post" for a in f["args"]]
print("ARG post:", arg)
print("STATO di prova:", b.stato_post("6b1f9f384e5641fbcc107055"))

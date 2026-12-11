import json, urllib.request

URL = "http://127.0.0.1:8545"
def rpc(method, params, id_=1):
    body = json.dumps({"jsonrpc":"2.0","id":id_,"method":method,"params":params}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)

# 11 trivial calls: eth_callMany bundles (cap is 10) vs trace_callMany (no cap)
calls = [[{"from":"0x0000000000000000000000000000000000000001",
           "to":"0x0000000000000000000000000000000000000002",
           "value":"0x0"}, ["trace"]] for _ in range(11)]

print("== trace_callMany with 11 calls ==")
res = rpc("trace_callMany", [calls, "latest"])
print("result" if "result" in res else "ERROR", "->",
      f"{len(res['result'])} results" if "result" in res else res["error"])

print("== eth_callMany with 11 bundles (1 tx each) ==")
bundles = [{"transactions":[{"from":"0x0000000000000000000000000000000000000001",
            "to":"0x0000000000000000000000000000000000000002","value":"0x0"}]} for _ in range(11)]
res = rpc("eth_callMany", [bundles, {}, None])
print("result" if "result" in res else "ERROR", "->",
      res.get("error", {}).get("message", f"{len(res['result'])} results"))

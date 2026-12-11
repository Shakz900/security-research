arc trace_callmany cap bypass

this one is circlefin/arc-node v0.9.0, HEAD 69280c0. missing cap check on a sibling rpc method basically.

arc's rpc middleware caps eth_callMany at 10 calls per request on purpose. its in crates/evm-node/src/rpc_middleware.rs:110-118, ARC_RPC_MAX_CALL_MANY_CALLS_DEFAULT = 10. and rpc_middleware.rs:460-515, check_call_many validates every eth_callMany in a request or batch against that budget. only matches method name eth_callMany tho.

trace_callMany just isnt checked by that middleware. upstream reth 2.8.1-arc.3 has no cap either. trace_call_many runs every entry one by one with a full TracingInspector. each call is only gas capped by --rpc.gascap, default 50,000,000 gas. one trace permit held for the whole request. no per request timeout. only bound is the rpc max request size, about 10 MiB.

and the shipped configs expose trace publicly anyway. deployments/docker-compose.yml:80 has --http.api=eth,net,web3,txpool,trace,debug. deployments/arc_execution.yaml:47 has --http.api=admin,net,eth,web3,debug,txpool,trace.

i ran it live on a local node, poc is poc/arc/poc1_cap_bypass.py. local arc-node v0.9.0, official prebuilt binary, sha256 verified, commit 69280c0. chain arc-localdev, on 127.0.0.1:8545. dummy data only. no live endpoint probed.

trace_callMany with 11 trivial calls gave 200 OK, 11 results. eth_callMany with 11 bundles got rejected -32602, "eth_callMany call count 11 exceeds the 10 calls remaining of the 10 allowed per request". eth_callMany with 10 bundles gave OK.

so yh the bypass is proven live, not just from reading source. cap exists, it fires for eth_callMany, and trace_callMany just walks straight past it.

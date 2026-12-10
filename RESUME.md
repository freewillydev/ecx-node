# Resume — Square Lightning research

- Source milestone complete. See REPORT.md for all four verdicts, source lines, estimates, and test order.
- ECX finality fixture passed nine assertions against upstream c8474e0. Re-run with `python3 check-locktime.py /path/to/ecx/node/checkout` and an installed clang++.
- The packaged Elements+ daemon rejected liquid-regtest and elementsregtest in fresh isolated directories. Two archived binaries also rejected liquid-regtest. No CLN executable was available. Slot-24 Lightning funding, payment and recovery are unverified.
- SideShift read-only checks found on-chain BTC available and the explicit Lightning destination disabled. No orders, transactions, fund transfers, changes to servers, or deployments were made.
- Next research milestone is a two-peer CLN channel cycle on an isolated slot-24-compatible test chain, then a synthetic BTC Lightning invoice swap across two pre-funded test networks.

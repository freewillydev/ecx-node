# Slot 24 Lightning compatibility and ECX block timing

December 9, 2026, Central time.

## 1. Which binaries can start a private chain?

**Production binaries have no runtime switch for an alternate network.** The daemon reads config and then applies the production-name guard before selecting parameters or creating network settings. The CLI independently applies the same guard. The Haskell selector returns success for exactly the production chain name in production mode. A second daemon guard checks the frozen identity. Flags like `-con_elementsmode`, a fresh datadir, and `-networkactive=0` do not change either guard. `-drivechainbmmslot=24` cannot enable native drivechain support on a custom chain. It checks the slot that consensus already selected. [Elements+ source](https://github.com/freewillydev/Elements-plus-node)

| Source in the inspected Elements+ checkout | What it does |
|---|---|
| `src/bitcoind.cpp:129–146`, `src/common/init.cpp:19–47` | Parses CLI and config, applies production gate, then selects params. |
| `src/bitcoin-cli.cpp:189–190`, `src/chainparamsbase.cpp:80–83` | CLI shares the name guard. |
| `src/consensus/tx_check.cpp:540–558`, `src/haskell/Drivechain.hs:858–865`, `src/haskell/NodeRules.hs:95–107` | Trace from the emitted error into the exact-name predicate. |
| `src/init.cpp:1959–1978,2053–2109` | Checks the immutable identity and validates slot-related options against consensus. |
| `src/chainparams.cpp:158–214`, `src/kernel/chainparams.cpp:834–848,1599–1661` | Canonical Elements sets native slot 24. A custom chain takes a different constructor and derives different block zero and asset. |
| `src/CMakeLists.txt:550–553`, `cmake/module/DrivechainFunctionalTests.cmake:1–24` | The existing `BUILD_TESTS=ON` build exposes non-installed functional-test node and CLI targets. The compile definition is scoped to the test targets. |

**An already-built test binary works for generic Elements.** On the M4, the archived October 28 `elements-functional-test-node` and `elements-functional-test-cli` started `elementsregtest` in a fresh scratch directory. Read-only RPC showed zero peers, networking disabled, genesis `cd179c84c35f51825f20a3b91a18d45f0c53b5ceb744a5b6ef8f0babe809396f` and pegged/fee asset `b2e15d0d7a0c94e4e2ce0fe6e8691b9e451377f6e46e8045a86f7c4b5d4f0f23`. The daemon stopped cleanly. This control cannot validate the exact slot-24 CLN row. Running a production identity with networking disabled can expose block zero, but native block production and peg-in still require the authenticated ECX parent and a matching slot-24 proposal. The source binds the genesis and pegged asset to the parent protocol manifest and replay checkpoint. Raw production chain parameters include the Bitcoin/ECX parent genesis, a pre-fork checkpoint, and zero child subsidy. A regtest parent or a local fake subsidy changes the validation model. See `src/elements_drivechain_identity.h:18–37,62–85,103–114,135–147`, `src/kernel/chainparams.cpp:1050–1102`, `src/node/miner.cpp:323–345` and `src/rpc/mining.cpp:164–177`.

## 2. Patches and test scope

- **Elements+ fixture** — [elements-slot24-lab.patch](patches/elements-slot24-lab.patch). A private chain selector, `elements-slot24-regtest`, is wired only into the existing functional-test daemon. It reuses slot 24's block zero, asset, address encoding and signed-block format, then disables the parent and native BMM rules and sets a one-unit subsidy for explicitly local test funds. It uses a separate chain subdirectory and P2P magic, starts with P2P disabled, and rejects RPC allow-list overrides that could expose RPC. This exercises Lightning transaction compatibility and unilateral recovery under controllable local blocks. Native peg-in, BMM and peg-out require a subsequent authenticated parent fixture and are outside what this patch exercises. A regression test of those paths would need a separately frozen private parent/child identity or a replay fixture that reproduces the canonical parent and proposal without connecting to production.
- **CLN profile** — [cln-slot24-chainparams.patch](patches/cln-slot24-chainparams.patch), based on CLN `bb88e53c8af7f9bf782d75ffea157f54b690decf`. The network is `elements-slot24`; address HRP `elements`; Lightning HRP `ecxel` (invoices start `lnecxel`); Base58 versions 68 and 13; production CLI selector `-chain=elements`; default RPC port 7081. The row uses the exact genesis `339338fc0b0bb0335be328093701858361cfdaad31928825727113f402cc6f68` and fee asset `15c55e428c298fb593589e4b3e020870913d247f419143d0fc916fffcf0860c1`. The asset wire tag is `01` plus the 32 reversed ID bytes. BIP32 versions in the CLN row follow libwally's standard internal encoding. The Elements+ node has different wallet extended-key prefixes. Check address derivation and wallet exports separately and avoid exchanging extended keys between the implementations. For the lab use a test-only CLI wrapper via CLN's `bitcoin-cli` option that requires and replaces the first `-chain=elements` argument with `-chain=elements-slot24-regtest`, then execs the functional-test CLI. Use explicit scratch datadirs, isolated RPC ports, new CLN keys and private loopback peers. The fixture intentionally shares the production genesis used for Lightning network identification, so it must stay isolated from any real Lightning peers. [CLN chainparams.c:165–234](https://github.com/ElementsProject/lightning/blob/bb88e53c8af7f9bf782d75ffea157f54b690decf/bitcoin/chainparams.c#L165-L234) · [CLN backend argument order](https://github.com/ElementsProject/lightning/blob/bb88e53c8af7f9bf782d75ffea157f54b690decf/plugins/bcli.c#L67-L97)

**The row is insufficient for production blocks with drivechain extensions.** Elements+ serializes optional withdrawal and BMM hashes before `nTime` and may append a BMM proof after the transactions. CLN reads `nTime` immediately after the Merkle root and rejects trailing bytes after the transactions. Its standard backend passes raw blocks through. Even if the fixture passes, production will need an extension-aware decoder tested against a small corpus of raw block/expected hash pairs. It must retain the real block identity and previous-header links. Separately validate the asset of the channel funding output before supporting public gossip. See Elements+ `src/primitives/block.h:241–278,390–410` and the pinned CLN parser and backend. [CLN block.c:165–227](https://github.com/ElementsProject/lightning/blob/bb88e53c8af7f9bf782d75ffea157f54b690decf/bitcoin/block.c#L165-L227) · [CLN getrawblock backend](https://github.com/ElementsProject/lightning/blob/bb88e53c8af7f9bf782d75ffea157f54b690decf/plugins/bcli.c#L343-L389)

Both diffs pass dry-run application to their source bases. A byte-level check reconstructed both requested identifiers from the CLN initializer. The Elements+ patch targets the local `elements-m4` snapshot. The original files are pinned by [SHA-256](elements-source-sha256.txt) because the checkout contains local source changes. Compilation and the channel lifecycle are unverified. No build, clone, or large download was started.

**Peak disk budget, excluding chain sync** — plan for **8–12 GiB** for Elements+ with warm dependencies or **15–25 GiB** from a cold toolchain, with the existing functional-test targets, release flags, and no GUI. A historical Elements+ build directory on this machine is about 976 MiB, which excludes the compiler, dependency stores and any peak staging files. Plan for **3–6 GiB** for CLN with its prerequisite toolchains cached or **8–12 GiB** cold. These are estimates for approval and provisioning, not measured build peaks. At last inspection the M4 had 1.6 GiB free and T705 had 32 MiB free. Use a volume with **at least 40 GiB free** for both cold builds plus headroom, with toolchain caches and temporary outputs placed there too. [Elements+ build prerequisites](https://github.com/freewillydev/Elements-plus-node#build-and-test)

## 3. ECX block gaps and Lightning deadlines

The sample includes all 13,232 header gaps from the last common block **973,727** to ECX block **986,959**. The first ECX block timestamp is Oct 29 at **1:59:55 p.m. CDT** and the tip timestamp is Dec 9 at **11:17:18 p.m. CST**. The ~1 MiB raw data came from seven batched Electrum header reads. Checks covered the fork-parent anchor, contiguous hash links, each header against its declared PoW target, and representative hashes against the explorer HTTPS endpoint. They did not independently replay difficulty consensus. The archived raw file SHA-256 is `f236423e580ab0b45e89c4c535e5e3acc926261626528b265b8b80052038766b`. [Explorer at height 986,959](https://explorer.ecash.ninja/api/block-height/986959) · [Gap and window statistics](ecx-timing.json)

| Adjacent header timestamps | Count | Share |
|---|---:|---:|
| Zero or negative | 707 | 5.34% |
| Positive up to 1 minute | 8,514 | 64.34% |
| Over 1 up to 5 minutes | 2,384 | 18.02% |
| Over 5 up to 10 minutes | 728 | 5.50% |
| Over 10 up to 60 minutes | 725 | 5.48% |
| Over 1 up to 6 hours | 154 | 1.16% |
| Over 6 up to 12 hours | 18 | 0.14% |
| Over 12 hours | 2 | 0.02% |

Single-gap median **13 s**, mean **4m 31s**, p95 **14m 21s**, p99 **1h 15m 19s**, maximum **16h 49m 29s**, ending at [block 986,936](https://explorer.ecash.ninja/api/block-height/986936). The 433 negative and 274 equal timestamps demonstrate why these are header-clock observations. The dataset does not include actual first-seen wall-clock arrivals. Rolling differences of median-time-past (the median of 11 header timestamps) smooth timestamp reversals and remain a proxy.

| Height window | Fastest observed MTP span | Fastest 5% cutoff | Median | Slowest 5% cutoff |
|---|---:|---:|---:|---:|
| 18 blocks | 16 s | 30 s | 7m 20s | 6h 19m |
| 34 blocks | 35 s | 57 s | 14m 33s | 12h 43m |
| 40 blocks | 42 s | 1m 07s | 17m 11s | 15h 13m |
| 72 blocks | 1m 28s | 2m | 31m 38s | 29h 33m |
| 144 blocks | 3m 08s | 4m 09s | 1h 03m | 71h 14m |
| 2,016 blocks | 1h 08m 44s | 1h 17m | 34h 20m | 17.1 days |

**Implication for channel settings.** A 144-block `to_self_delay` can represent only a few minutes on this header clock. An 18-block final HTLC margin and a 34- or 40-block forwarding delta can compress below a minute. The latter two need time for detection, broadcast, confirmation and reorg recovery, not just a reaction from node software. Even 2,016 blocks only produced about an hour at the observed fast extreme. Increasing margins also lengthens timeout recovery on slow days, and both peers have policy limits. These data do not establish a production-safe CSV or CLTV value. Keep real value out of ECX Lightning until first-seen monitoring can measure fast bursts and recovery exercises can test fee bumps, reorgs and independent chain stalls. Treat this pre-987,840 sample separately from any eventual difficulty change. For a converter, size each margin on its own chain and use the BOLT11 wall-clock expiry for the Square invoice. [BOLT 2 on delay selection](https://github.com/lightning/bolts/blob/191462825ae341f0a27098765c075f01ca9bc6c2/02-peer-protocol.md#L2614-L2694)

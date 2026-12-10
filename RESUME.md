# Resume — Square Lightning research

- Source milestone complete. See REPORT.md for all four verdicts, source lines, estimates, and test order.
- ECX finality fixture passed nine assertions against upstream c8474e0. Re-run with `python3 check-locktime.py /path/to/ecx/node/checkout` and an installed clang++.
- The packaged Elements+ daemon rejected liquid-regtest and elementsregtest in fresh isolated directories. Two archived binaries also rejected liquid-regtest. No CLN executable was available. Slot-24 Lightning funding, payment and recovery are unverified.
- SideShift read-only checks found on-chain BTC available and the explicit Lightning destination disabled. No orders, transactions, fund transfers, changes to servers, or deployments were made.
- Next research milestone is a two-peer CLN channel cycle on an isolated slot-24-compatible test chain, then a synthetic BTC Lightning invoice swap across two pre-funded test networks.

## Follow-up milestone — December 9, 2026

- See [FOLLOWUP.md](FOLLOWUP.md) for the startup trace, build budgets, CLN production decoder blocker and timing distributions. The archived functional-test executables started an offline generic Elements regtest at height zero. Their genesis and asset differ from slot 24.
- Both diffs dry-apply to their intended source bases. No compilation was performed. The Elements+ diff provides an identity-compatible Lightning fixture with local mining. It omits native parent authentication. The CLN row is separate from the still-needed production BMM/withdrawal block decoding.
- **Decision for Luke to approve before a build:** designate a scratch volume or host with at least **40 GiB free** and authorize toolchain/dependency fetches there if caches are cold. Approve building only the non-installed `elements-functional-test-node` and `elements-functional-test-cli` from the pinned local Elements+ files with the fixture patch (`BUILD_TESTS=ON`, `BUILD_GUI=OFF`, wallet enabled, release build, explicit GHC 9.6.7 path), and a headless CLN lab build at `bb88e53c8af7f9bf782d75ffea157f54b690decf` with the chainparams patch. Put toolchain caches, temporary output and new datadirs on that approved scratch volume. The current M4 and T705 volumes lack the required space.
- After approval, build and first check block zero, fee asset, networking state and RPC startup. Verify a mature explicit-value funding coin and a full two-peer CLN channel cycle with force-close, HTLC timeout and penalty. Use loopback only, fresh keys and test funds. An authenticated private parent fixture and the production block decoder remain separate milestones.
- Reproduce the timing snapshot from the compact public capture with `python3 block-timing.py /path/to/scratch/ecx-headers.bin --download --end 986959`. Omit `--download` to analyze the existing file. See `ecx-timing.json` for exact seconds and `FOLLOWUP.md` for the interpretation.

## Decoder and hold-margin milestone — December 10, 2026

- [Decoder and margins report](DECODER-AND-MARGINS.md). Apply the new CLN decoder diff after the existing slot-24 chainparams diff. The C decoder patch dry-applies to the pinned CLN source. No build was run. The existing scratch-volume decision above also covers this additional CLN diff, pending Luke's approval.
- The local Slot 24 block file supplied two real blocks without extensions. The wire check matched both hashes, the predecessor and both transaction Merkle roots. Synthetic variants covered all three nonempty extension combinations and truncated/surplus tails.
- On the approved scratch volume, the next native decoder test is an authentic Slot 24 block with a known block ID and an independently verified parent M8/M7 edge. Then run CLN against the isolated lab chain and test the channel lifecycle. The converter remains a lab-only design until BTC attempt tracking and source recovery are demonstrably safe under stalls, bursts and reorgs.

## Replay and pricing milestone — December 10, 2026

- [Replay and pricing report](REPLAY-AND-PRICING.md). The ECX witness-v0 sighash branch exactly matched Bitcoin Core v32.1. Standard Lightning spends replay if the exact channel funding outpoint is also spendable on Bitcoin and their script conditions hold. A verified ECX-only funding outpoint protects its descendants. The marker fits a negotiated funding or simple-close locktime with a non-final input. It cannot replace commitment or second-stage HTLC fields.
- The isolated ECX Lightning lab should check a deliberately shared funding case, a confirmed split-input case, and a marker-funded case. Guard all funding intake, replacement and splice flows. The current build approval and scratch-volume decision above are unchanged.
- The [read-only market snapshot](checkout-market-snapshot.json) shows about 41,384 sats/ECX at $600 size on SideShift's on-chain BTC pair, about 4.44% observed two-way spread at that size, and the Lightning destination disabled. No fixed quote or order was requested. Use a fresh sized reference and current actual cost inputs before quoting.

## Slot 24 asset and hold safety milestone — December 10, 2026

- [Slot 24 replay, asset checks and hold safety](SLOT24-ASSET-AND-HOLD-SAFETY.md). Native Elements+ Lightning transactions do not replay as Bitcoin spends. Ordinary Slot 24 funding watches already check the full fee-asset tag. The raw amount helper does not verify the explicit value prefix and length, and stock getutxout drops asset identity. No patch was applied in this source milestone.
- Before the first funding or splice test, add a fail-closed explicit policy-asset/value precondition at raw and PSBT ingress, plus the Elements-aware RPC check. Test the correct asset, a different explicit asset, a blinded asset, and a policy asset with a confidential value. Keep zero-conf disabled until covered. The scratch-volume/build decision above still applies.
- Converter lab checks must cover cooperative cancellation, unpaid on-chain timeout, ambiguous BTC status and paid-BTC/source-timeout loss. Require full irrevocable source acceptance and independently bounded recovery headroom before sending BTC. Cap live and paid-but-uncollected aggregate exposure.

## Funding guard milestone — December 10, 2026

- [Funding guard report](FUNDING-ASSET-GUARD.md) and [CLN diff](patches/cln-slot24-funding-asset-guard.patch). The guard dry-applies to the pinned CLN sources and shares the existing funding-watch and gossip asset predicates. It checks explicit raw values, bcli asset identity and dual-fund/splice PSET ingress. No build was attempted. The existing scratch-volume approval remains the gate for running the patched CLN.
- Slot 24 consensus supports an explicit policy asset paired with a confidential value and valid rangeproof. Test that exact shape in the lab, along with valid funding, wrong asset, truncated value, RBF, gossip and splice branches. The local two-block sample contains explicit outputs only.
- Elements+ has intrinsic replay separation and remains the first isolated CLN trial. Native ECX is closer to market rebalancing, but its measured block bursts and stalls still prevent a defensible production converter margin. Slot 24 needs its own timing and redemption evidence.

## Redemption, cadence and refill milestone — December 10, 2026

- [Slot 24 redemption and refill report](SLOT24-REDEMPTION-AND-REFILL.md). Native withdrawal is an irreversible burn followed by a parent-enforcer M6 proposal and miner voting. Bit 30 is a separate optional child-header field. The native submit RPC does not populate it. No completed active-parent M6 or executable child-asset cash-out was established. Do not price converter inventory at native ECX par from the peg alone.
- The canonical local XOR-masked block store contains exactly genesis and block 1. This cannot support a cadence distribution. Production needs authenticated parent BMM edges, so child stalls and bursts require their own measurements.
- Read-only SideShift still indicates an ECX → on-chain BTC pair with the Lightning destination disabled. phoenixd requires three deposit confirmations before an ACINQ zero-conf splice may make funds spendable. The future refill workflow must reconcile old deposits, payouts and refunds by outpoint before retrying. It remains an advance-refill assessment only.
- The scratch-volume build decision remains above. No build, quote, order, withdrawal, transaction or deployment was performed in this milestone.

## Peg-in and converter admission milestone — December 10, 2026

- [Slot 24 peg-in and converter admission](SLOT24-PEGIN-AND-ADMISSION.md). The active-slot M5 contribution is authenticated and replayed by Elements+, then claimable without a federation or wallet key after six parent confirmations counting inclusion. Child BMM inclusion is a separate wait. The local block file has two native claims in block 1. The separate wallet-disabled qualification reached mempool admission only. The M6 exit still depends on parent miner authorization and has no unilateral refund.
- No demonstrated Slot 24 recycling route was found. Budget outbound BTC, source inbound, aggregate BTC at risk and child inventory independently. Keep live or ambiguous BTC attempts reserved and never infer that BTC failed from Square invoice expiry alone. The source timing and no-exit gates keep the converter lab-only.
- After Luke approves the scratch volume, the next lab milestone is an authenticated private parent M5 through consolidation, maturity, child BMM inclusion and a CLN spend. Exercise immature and duplicate claims and parent reorgs. The scratch-volume build decision above still applies. This milestone performed only source reads, a tiny existing-block decode and public pair metadata lookup.

## Slot 24 BMM and Lightning recovery milestone — December 10, 2026

- [Slot 24 BMM and Lightning recovery](SLOT24-BMM-AND-RECOVERY.md). A payer can self-produce a candidate with ordinary funded wallets, with no designated producer key. The M8 bid is a parent ECX transaction fee, and the pinned enforcer chooses the highest observed absolute fee per slot as template policy. Confirmation still needs the exact active parent successor's matching M7 and published child block.
- The native Slot 24 block uses an authenticated parent edge and rejects the separate bit-20 proof format. Corrected the earlier inference that absence of an appended proof identified a pre-activation Slot 24 block. A production lab check should compare a native block and its M8/M7 edge.
- Child confirmation can wait indefinitely. The default 14-day mempool expiry is local policy, automatic bidding skips empty candidates, and child CSV and CLTV heights can stall while ECX or BTC advances. The converter remains lab-only. After scratch-volume approval, exercise omission, idle-block recovery, a parent reorg, a force-close, a penalty and an HTLC timeout on an authenticated isolated parent and child.

## CLN retries and idle Slot 24 blocks milestone — December 10, 2026

- [CLN retries, idle blocks and checkout liveness](SLOT24-RETRIES-AND-IDLE-BLOCKS.md). Corrected the earlier rebroadcast claim. One observed tip change arms CLN's self-rearming 30–59 second resend after each completed round. A startup with a scan root already at the frozen tip can leave the timer unarmed after initial submits. Eligible anchor and on-chain spends can refresh fees. Stock bcli sends individually, and startup recovers from channel state and block replay.
- Native Slot 24 permits coinbase-only blocks with a valid BMM edge. An opt-in change to the native producer's empty-candidate gate could let it pay the ordinary positive bid from its funded ECX wallet. It would remove the need for other child traffic and preserve the parent miner dependency.
- Open channels can forward off-chain during a stall. Channel funding confirmation and on-chain enforcement still need blocks. The converter remains lab-only. After scratch-volume approval, test cold and warm retry, eviction, restart, coinbase-only BMM, and child maturity with synthetic funds. This milestone used source reads only.

## Source settlement and breach enforcement milestone — December 10, 2026

- [Source settlement and breach enforcement](SOURCE-SETTLEMENT-ENFORCEMENT.md). Both commitment views and revocations are required for irrevocable off-chain removal. An older revoked commitment is still spendable on-chain. CLN uses a stored revocation secret to penalize the payer's delayed or HTLC outputs, including an applicable second-stage output. Each confirmed defense needs Slot 24 block inclusion. A tower's pre-signed main-output penalty helps with availability and detection, with no inclusion guarantee.
- Separate uncollected-HTLC exposure from the channel-held balance still exposed to a breach. The payer's unpaid hold recovery can wait on source maturity, and an already-paid Square sale can cost the converter BTC even after cooperative source settlement if breach defense later fails. Native ECX has stronger enforcement liveness because miners can include penalties directly, but ECX stalls and bursts still constrain CSV. The converter remains lab-only.
- After scratch-volume approval, test stale commitment before HTLC add and with a pending HTLC, immediate penalty and second-stage penalty, watchtower coverage, and selective omission across the CSV window on the isolated parent and child. No runtime test or build was performed.

## Penalty window and watchtower coverage milestone — December 10, 2026

- [Penalty window and watchtower coverage](PENALTY-WINDOW-AND-WATCHTOWER.md). The converter's configured delay applies to the payer's delayed main and second-stage HTLC sweeps. The proposed Slot 24 profile defaults to 144 blocks. Pinned CLN accepts peer delays of 0–2,016 on this check. At default, a breach confirmed at H has 143 later pre-race block heights before the payer first competes at H+144.
- CLN pre-signs only the peer's non-dust delayed main-output remedy for the tower hook. Its resolver creates direct revoked-HTLC and actual second-stage penalties after observing the relevant spends. The tower reduces reaction time for the covered output and still needs inclusion.
- The existing ECX headers reproduce the 3m08s fastest 144-block MTP span and give 3m06s to the last pre-race height. The maximum header gap was 16h49m29s. These are header-clock observations and supply no Slot 24 cadence or recovery bound. Keep the converter lab-only. Scratch-volume approval remains the gate for runtime checks.

## Ranked checkout designs

Ranked by trust minimization across the payer and converter first, then checkout speed with the required balances already prepared. The two channel rows describe source substrates. The converter row describes the separate exchange mechanism using one of them. This ranks protocol trust separately from deployment readiness.

| Design | Verdict | Trust assumptions | Worst-case loss and bearer | Time-to-checkout | Evidence |
| --- | --- | --- | --- | --- | --- |
| 1. Native ECX Lightning | Big work for production, small lab port | ECX-only funding, monitored channels and direct ECX miner inclusion. Separate conversion is needed for Square. | Payer or channel operator can lose affected channel funds if a breach goes unpunished. | Off-chain in seconds once funded and routed. Square still needs a conversion leg. | [Replay and pricing](REPLAY-AND-PRICING.md), [penalty window](PENALTY-WINDOW-AND-WATCHTOWER.md) |
| 2. Cross-chain hold-invoice converter, preferably native source | Big work, lab only | Same hash and full source HTLC acceptance, independent recovery across both chains, converter pricing and availability. | Converter can lose the BTC invoice and fees if the BTC leg pays and source enforcement fails. Payer funds can remain locked on stall. | Potentially seconds on funded channels, inside the live invoice if routed. | [Converter design](REPORT.md#3-cross-network-converter--big-work), [admission](SLOT24-PEGIN-AND-ADMISSION.md) |
| 3. Slot 24 CLN | Small patch for trial, production blocked on evidence | Parent BMM inclusion and treasury enforcement, child producers and miner-authorized M6 exit. | Payer or operator can lose channel funds to an unpunished breach or be stranded with child inventory. | Potentially seconds once funded. Opening, BMM recovery and exit have no demonstrated bound. | [BMM and recovery](SLOT24-BMM-AND-RECOVERY.md), [redemption](SLOT24-REDEMPTION-AND-REFILL.md) |
| 4. Native ECX Ark / statechain-style virtual outputs | Big work, lab only. Instant trust-free receipt and bounded exit are blocked. | Verified pre-signed exit and timely ECX inclusion. Instant Ark receipts trust ASP non-collusion. Statechains rely on key erasure, signature accounting and backup priority. | Holder can lose the affected coin or VTXO. Converter can lose the BTC sale plus fees. Ark ASP fronts principal and may have it stranded or unrecovered. | Potentially seconds using prefunded balances and a live BTC route. Exit and confirmed refresh have no checkout bound. | [Ark and statechain source trace](ARK-STATECHAIN-ECX.md) |
| 5. Payer-posted reservation for zero-conf ECX | Big work for the confirmed-reserve variant. Standalone trustless nonconfirmation bond blocked. | Confirmed 2-of-2 reserve, authentic preimage, converter cooperation for unused/refund funds, ECX inclusion and realizable price. | Converter can lose up to $600 plus BTC fees. Payer can have the sale-sized reserve stranded indefinitely. | Signing plus BTC routing inside the POS window after advance ECX confirmation. | [Zero-conf ECX reservation](ZERO-CONF-ECX-RESERVATION.md) |
| 6. phoenixd + SideShift advance refill | Works as advance refill | Temporary SideShift custody and payout/refund, BTC inclusion and ACINQ swap-in availability. | Payer has refill principal exposed to the operator and can face delayed recovery. | Seconds once funded. Advance refill requires an ECX wait, shift handling and three BTC confirmations from payout. | [Refill state machine](SLOT24-REDEMPTION-AND-REFILL.md#3-advance-refill-through-sideshift-and-phoenixd) |
| 7. ECX-backed Cashu / Fedimint-style ecash | Big work with custody. Unilateral exit blocked. | Single mint or independent guardian quorum controls ECX reserves. Separate BTC outbound float, quote and payment reconciliation. | Payer can lose all notes or uncredited deposits. Gateway can lose about $600 plus fees per paid sale and accumulated claims. | Potentially seconds with confirmed credits, live service and BTC route. ECX settlement is deferred. | [ECX ecash mint and gateway](ECX-Ecash-MINT.md) |

### Zero-conf reservation milestone — December 10, 2026

- [Reservation source trace](ZERO-CONF-ECX-RESERVATION.md). A confirmed native ECX 2-of-2 reserve can back a zero-conf checkout payment with a Square-preimage claim and cooperative return. It removes payer-only replacement authority and creates a payer lock-up risk. No native script supplies trustless wall-clock nonconfirmation slashing. The scratch-volume build decision above remains recorded. No prototype, build, order or transaction was run.


### Native ECX Ark and statechain milestone — December 10, 2026

- [Ark and statechain exits](ARK-STATECHAIN-ECX.md). A pre-signed package gives a funded payer an independent exit under the applicable sweep or backup deadline. Instant receipt still carries co-signing or key-server trust. Ranked just above the 2-of-2 reserve because a verified live exit removes the payer's indefinite dependence on the converter's refund signature. The 2-of-2 remains stronger against payer-only replacement of an authorized sale.
- Height-based Bark expiry and Mercury backups freeze in a halt. Seconds-denominated Arkade CSV uses chain MTP. Neither gives a bounded exit, and ECX bursts can exhaust safety margins. The ASP can operate a separate BTC Lightning gateway with separate capital, exposure limits and invoice binding. No runtime proof was attempted. The existing scratch-volume decision remains recorded.


### ECX-backed ecash milestone — December 10, 2026

- [Cashu and Fedimint ECX-backed mint](ECX-Ecash-MINT.md). Cashu has custom units and permits a BOLT11 melt quote in its advertised source unit. The stock Fedimint mint and gateway use BTC millisats. Both can pay the original Square invoice once funded. ECX-backed issuance, redemption, conversion, and reliable reconciliation require custom implementation.
- A single mint controls the full payer reserve. A 3-of-4 federation needs three signing shares for direct treasury theft and can lose quorum with two unavailable guardians. Notes and in-federation refunds provide no unilateral ECX exit. Rated below advance refill for persistent custody exposure.
- Existing note balances can fund checkout without an ECX block if the issuer, gateway and BTC route are live. ECX stalls delay deposits, redemption and float recycling. No build, transaction or live quote was attempted. The scratch-volume build decision remains recorded.

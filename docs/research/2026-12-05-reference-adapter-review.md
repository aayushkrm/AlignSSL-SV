# Adaptive reference adapter review

A separate agent was dispatched as `gpt-6.1-terra` with `high` effort;
backend routing is not independently attested. It reviewed the synthetic-only
adapter for repeat-shift windows, mask boundaries, clipping and uncertainty.
The initial implementation failed to fetch the 200-base scoring flanks after
shifts resolved. A local regression test exposed that issue and the adapter
now expands the window for those flanks as well.

The reviewer identified missing explanations for flank-fetch exhaustion and
several overly conservative tri-state results. The revised code distinguishes
incomplete flanks from ambiguous or cropped shift boundaries, reports fetch
exhaustion, and preserves proven impossible outcomes for complete empty
tracks. The reviewer rechecked the fixes and found no remaining substantive
issue within its synthetic scope. The frozen protocol requires the deletion
body **and** both flanks inside each mask; a flank-only interpretation would
be a different protocol.

The focused adapter suite passed 11 tests. An independent local randomized
check also compared 100 synthetic adaptive-window evaluations against the
full-contig primitive. These checks do not prove all coordinate and repeat
cases, and no real truth data were inspected.

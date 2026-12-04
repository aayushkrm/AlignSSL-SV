# Short-read deletion discovery: literature update

5 December 2026. A literature scout requested as `gpt-6-luna` at `max`
effort searched the recent field. Parallel Research required OAuth in that
agent's session, so it used web and primary-source alternatives. Its search
is targeted, not exhaustive.

[SCARD](https://doi.org/10.1007/s11427-026-3265-5), published in April 2026,
combines split reads, chimeric pairs and read depth to find rare structural
variants in short-read genomes. The paper reports recovery of 18 previously
ascertained exonic deletion/duplication cases, 490 bp–24.5 kb, and reports
additional rare calls beyond 13 other methods. These selected cases and paper
claims do not establish its performance on our 50–2,000 bp repeat-defined
frame. Its [pipeline is public](https://sourceforge.net/projects/scard/files/).
Add SCARD to the stronger caller-union feasibility audit if the Manta headroom
check warrants that stage; evaluate its supported variant size, input,
output, access and runtime before claiming a fair comparison.

[HitSV](https://doi.org/10.1038/s41587-026-03332-9) is another direct
repeat-aware short-read comparator already in the plan. Raw-read assembly
([FermiKit](https://pmc.ncbi.nlm.nih.gov/articles/PMC4757955/)), mapped-mate
read rescue ([Pindel](https://pmc.ncbi.nlm.nih.gov/articles/PMC2781750/)),
and catalog-guided realignment ([PanSVR](https://pmc.ncbi.nlm.nih.gov/articles/PMC8417358/))
are relevant prior art. A credible contribution needs matched-read,
donor-excluded incremental evidence and measured review burden; raw-read,
repeat-aware or assembly-based discovery alone is not novel.

The November [Denti et al. evaluation](https://doi.org/10.1038/s41467-026-79601-7)
studies long-read callers and highlights sensitivity of rankings to evaluation
choices; it is not a direct short-read comparison. The November [Fu et al.
pangenome study](https://doi.org/10.1016/j.xgen.2026.101419) addresses
somatic calling; its SV arm uses long reads, so it does not establish a
short-read deletion result. The scout identified no new general-purpose
short-read difficult-region deletion caller in its limited November–December
search; absence from that search is not proof that none exists.

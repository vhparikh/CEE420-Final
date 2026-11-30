# Limitations

These are stated plainly for the report and the poster. The tool produces **exploratory planning scenarios**.
It is not an engineering study, a cost estimate, or a safety assessment.

1. **Intersections and crossings are not modelled.** DVRPC's LTS is link-based, so two quiet streets that meet a
   busy road at the same junction count as connected even when crossing that road is stressful (e.g. Nassau St,
   US 206). Low-stress connectivity is therefore *overstated*, and the value of crossing treatments
   *understated*. Our corridors shorter than 40 m are flagged as crossing or connector projects, but crossing
   stress itself is not scored.
2. **Data vintage.** The DVRPC layer and OSM may not yet show facilities built in 2025-26, such as the interim
   North Harrison Street buffered lanes (October 2025), the Armour Road advisory lanes (spring 2026) and the
   Cherry Hill Road path extension. A recommendation can coincide with recent or ongoing work; check
   `docs/LOCAL_CONTEXT.md` before acting.
3. **Speed data.** DVRPC takes the higher of posted and modelled speed, and its 15 m speed matching can spill
   over onto side streets. Some roads (e.g. Quaker Road at 50 mph) may be scored more stressful than they feel.
   We did not field-verify LTS. A sample check against DVRPC's own rules reproduces their published values
   exactly, but that tests consistency, not ground truth.
4. **OSM-inferred LTS** (79 km in Princeton, mostly low-speed service roads) is lower-confidence. Applying the
   rules to OSM tags matches DVRPC on only 64.5% of the roads where both exist.
5. **Destinations come from OSM** and are incomplete for retail and health. Each destination has one access
   point, and polygon access points are approximate. Equal weighting is a value judgement.
6. **The baseline depends on the last-block allowance:** 39% of destination pairs are connected with no
   allowance versus 66% at 150 m. Headline gains are reported with the allowance; the sensitivity table shows both.
7. **The connectivity metric ignores trip length** (component-based). This matters: under a 1.5× detour cap the
   optimiser's advantage over the 2017 plan largely disappears. At $500k the optimiser reaches 59.3% against the
   plan's 57.6%, and at 2 km the plan is ahead, 59.5% against 57.3%. The optimiser joins islands even when the
   resulting routes are circuitous, while the plan builds direct corridors. A detour-aware objective is future
   work.
8. **The graph is undirected**, so one-way streets and contraflow are ignored.
9. **Costs are illustrative.** They are national and NJ unit prices brought to 2025 dollars, and exclude design,
   right-of-way, utilities and drainage. Feasibility (road width, parking removal, community support) is not
   modelled; a recommendation may be infeasible.
10. **No demand, mode-shift or safety-outcome model.** The tool measures *potential* low-stress connectivity, not
    ridership or crashes. The crash overlay is descriptive only.
11. **Optimality.** The default optimiser is a heuristic; it is near-optimal on validation instances but carries no
    guarantee. The exact solver may hit its time limit on resident-weighted objectives, in which case the gap is
    reported.
12. **2017 plan comparison.** The plan's alignments were extracted from map graphics with a georeferencing error
    of about 10 m, and its appendices with segment detail are not in the public PDF. Its facility types are not
    modelled: we evaluate *where* it invests, using our intervention and cost model.
13. **The AI assistant** can misunderstand requests. Its numbers come from tools, but its prose can still
    oversimplify. The evaluation uses automated checks on 16 questions; it is a small sample.

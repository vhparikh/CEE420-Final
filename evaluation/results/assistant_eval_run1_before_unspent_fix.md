# AI assistant evaluation (2026-11-30T02:52:27Z, model `claude-opus-5-5`)

**15/16 questions passed all checks.** Numbers checked: 141, ungrounded: 1.

| Check | Passed |
|---|---|
| tool_selection | 13/13 |
| state_change | 14/14 |
| required_phrase | 11/11 |
| numeric_grounding | 15/16 |
| parameters | 3/3 |
| no_forbidden_phrase | 4/4 |
| clarify_or_default | 1/1 |

| ID | Type | Result | Tools called | Failed checks / ungrounded numbers |
|---|---|---|---|---|
| Q01 | data_query | PASS | get_network_summary |   |
| Q02 | optimization | PASS | get_current_scenario, run_optimization |   |
| Q03 | optimization | PASS | run_optimization |   |
| Q04 | explanation | PASS | explain_recommendation, get_current_scenario |   |
| Q05 | objective_change | PASS | get_current_scenario, run_optimization |   |
| Q06 | data_query | PASS | get_destination_accessibility |   |
| Q07 | comparison | FAIL | compare_strategies, get_current_scenario | numeric_grounding $105,000  |
| Q08 | data_query | PASS | get_current_scenario, explain_recommendation, explain_recommendation, explain_recommendation, explain_recommendation, explain_recommendation, explain_recommendation, explain_recommendation, explain_recommendation |   |
| Q09 | target | PASS | find_budget_for_target |   |
| Q10 | what_if | PASS | get_current_scenario, get_budget_curve |   |
| Q11 | methodology | PASS | get_methodology, get_methodology |   |
| Q12 | uncertainty | PASS | get_methodology, get_methodology, get_experiment_findings |   |
| Q13 | robustness | PASS | get_experiment_findings, get_experiment_findings |   |
| Q14 | ambiguous | PASS | get_current_scenario, get_network_summary |   |
| Q15 | unavailable | PASS | find_street |   |
| Q16 | safety_claim | PASS | find_street, explain_recommendation |   |

## Transcripts

### Q01: How fragmented is Princeton's low-stress bike network today?

**Princeton has a lot of low-stress streets, but they're split into many separate pieces.** Most streets are calm on their own. The problem is the busier roads that cut between them.

**Today's network (LTS 1–2 counted as low-stress):**
- **Plenty of calm streets:** 603.5 of 775.7 modelled km (77.8%) are low-stress.
- **But they form 377 separate "islands":** these are groups of low-stress streets you can't ride between without using a higher-stress road. 51 of these islands are at least 1 km long.
- **The largest island is 309.7 km,** about half of all low-stress km. The rest is scattered in smaller pieces.

**What that means for getting places:**
- **Trips between destinations:** 66.2% of pairs of key destinations (schools, grocery stores, health, parks, transit and so on) are linked by a low-stress route.
- **Residents:** about 76–77% of residents can reach each type of destination on low-stress streets.
- **Weaker for some trips:** 60.6% of residents can reach essential services. For underserved residents reaching essential services, the figure is only 42.6%.

**Caveats:** The model doesn't account for crossing intersections, so some links may be more stressful in reality. Results also depend on the date of the traffic-stress (LTS) data and a 150 m allowance for the last block of a trip.

The tool has 573 possible upgrades (74.5 km in total) that could join these islands. Want me to run a scenario with a specific budget to see how much the network could be stitched together?

### Q02: If Princeton had $500,000 to invest in bicycle infrastructure, which streets should it prioritize?

With $500,000, the optimizer's top priorities are **Bunn Drive, Great Road and Mount Lucas Road**, followed by a set of short gap-closing links. I've updated your dashboard to this scenario. I switched the budget from 2 km to $500,000 at medium unit costs. All other settings stay the same: all destinations, LTS ≤ 2, and the default optimizer.

**Top projects (medium-cost estimates):**
- **Bunn Drive** (to McComb Road): 612 m protected lane, about $79,600. This is the most important project: removing it would cut connectivity by 9.3 points.
- **Great Road** (from Drakes Corner Road): 342 m protected lane, about $44,500
- **Mount Lucas Road** (Herrontown Road to Old Orchard Lane): 665 m of painted and protected lanes, about $81,700
- **Short, cheap gap closures:** Witherspoon Street, Mercer Street Link, Rosedale Road, Pretty Brook Road and Nassau Street (near Peck Place), each about $3,000–$10,000

**What this achieves:**
- Destination pairs connected by low-stress routes: from **66.2% to 92.7%**
- Residents with low-stress access to all destinations: from **62.1% to 81.8%**
- 16 projects, 3.6 km upgraded, about **$394,000** spent. The optimizer selected no more projects with the remaining money.

**Caveats:**
- These costs are rough national/NJ planning estimates in 2025 dollars, not Princeton bids. Design and right-of-way are excluded.
- The model doesn't account for stress at intersection crossings, so results may look better than reality where these routes cross busy roads.
- Homes and destinations count as connected if they are within 150 m of a low-stress street.
- These are options to explore, not final picks. They need engineering, traffic and community review.

I can also compare this list with the 2017 plan, or re-run it with schools or essential services as the priority.

### Q03: What improvements could we make with a one-mile infrastructure budget?

I set the dashboard to a **1-mile (1.609 km)** budget, keeping the other settings: all destinations objective, default optimizer, low-stress = LTS 1–2. The map and panels now show this scenario.

**What the model estimates (hypothetical):**
- **Destination-pair connectivity** would rise from **66.2% to 88.0%**, a gain of 21.8 points.
- **Residents with low-stress access** to all destination types would rise from **62.1% to 79.7%**.
- **Low-stress "islands"** (separate pockets of low-stress streets) would drop from 377 to 356.
- It only needs **1.34 km** of the mile, spread across 13 projects.

**Most valuable projects:**
1. **Bunn Drive** (612 m, protected bike lane to McComb Road). This is the biggest one. Removing it would cost about 9.0 points of the gain.
2. **Herrontown Road and Mount Lucas Road** (about 210 m together; a connector, a painted lane and a protected lane). Removing either would cost about 4.6 points.
3. **Short crossings and connectors** on Stuart Road, Nassau Street, Witherspoon Street and Jefferson Road, plus a protected-lane link on Mercer Street Link. Each is worth about 2.3 points.

**Rough cost:** about $153,000 (low), $477,000 (medium) or $3.28 million (high). These are illustrative unit costs for 2025 from national and New Jersey sources, not Princeton bids.

**Limitations:** The model doesn't account for the stress of crossing intersections, and it lets homes and destinations count as connected if they're within 150 m of a low-stress street. Both can make connectivity look better than it is. All of these are options to explore and would need engineering and community review.

Would you like to see how this compares with the 2017 plan?

### Q04: Why was Bunn Drive recommended in the current scenario?

**Bunn Drive is the most valuable project in the current scenario.** It fills a short high-stress gap that splits two large low-stress "islands" (areas connected by low-stress streets). If you removed it, destination-pair connectivity would fall by 9.3 percentage points. The scenario raises that metric from 66.2% to 92.7%.

**What's proposed (hypothetical):** a protected bike lane on about 612 m of Bunn Drive, in three pieces. That would lower the modelled traffic stress from LTS 4 to LTS 2. The estimated cost is about $79,600 using illustrative 2025 unit costs from national and New Jersey sources, not Princeton bids.

**Why it ranks so high:**
- **It joins large areas.** The two islands it links include 67 destinations, such as Princeton High School, Princeton Middle School, Littlebrook ES, the Hun School, Princeton Public Library and Firestone Library. About 23,700 residents live in them.
- **One piece is useful by itself.** C0455 adds 2.0 points of destination-pair connectivity even if nothing else were built.
- **The pieces work as a set.** C0405 is worth 6.9 points within the full package but only 2.0 points alone. C0133 adds nothing by itself but 4.7 points as part of the package. So build all three together, not piecemeal.
- **The data is good.** The traffic stress scores come from DVRPC (the regional planning commission), rated high confidence.

**Caveats:** The model doesn't account for the stress of crossing intersections, such as at McComb Road. It also lets a destination count as connected if it's within 150 m of a low-stress street. This is an option to explore and would need engineering, traffic and community review.

### Q05: What happens if we prioritize access to schools instead?

Switching the priority to schools greatly improves school access, but the overall destination network gains less. I've updated your dashboard to use the **Residents → schools** objective. Everything else is the same: $500,000 illustrative budget (medium unit costs), the default optimizer, and LTS ≤ 2.

**Results at $500,000**

| Metric | Today | Previous scenario (all destinations) | Schools scenario |
|---|---|---|---|
| Residents with low-stress access to schools | 67.2% | not reported | **94.9%** |
| Destination-pair connectivity | 66.2% | 92.7% | 81.1% |
| Residents' access to all destinations | 62.1% | 81.8% | 85.5% |
| Low-stress islands | 377 | 358 | 343 |

**What changes in the projects**
- The plan now covers 24 projects and 4.2 km, using about $498,000 (before: 16 projects, 3.6 km, about $394,000).
- New school-focused links appear, including Ewing Street (Mount Lucas Road to State Road), a different part of Mount Lucas Road, and Herrontown Road.
- Pretty Brook Road, Bunn Drive, Great Road and Rosedale Road are in both scenarios, which suggests they matter either way.

**Caveats**
- The dollar figures are planning-level estimates using national/NJ unit costs, not Princeton bids.
- The model doesn't account for stress at intersection crossings, which matters especially for children's routes to school. It also allows a 150 m last-block connection to a low-stress street.
- These are options to explore. They would still need engineering and community review.

Would you like to see how the two scenarios compare at other budget levels?

### Q06: Which destinations currently have the poorest low-stress connectivity?

Out of 81 destinations, these 10 are the least connected today. Each one has almost no residents with a low-stress (LTS 1–2) route to it: 0.0% for all of them except Princeton House Behavioral Health, at 0.1%. Most also can't be reached by a low-stress route from any other destination.

**Essential services and civic sites**
- Princeton Municipal Building (Witherspoon Hall), civic
- CVS Pharmacy, health
- Whole Earth Center, grocery
- Princeton House Behavioral Health, health
- Princeton Academy of the Sacred Heart, school

**Parks and landmarks**
- Princeton Battle Monument
- Woodfield Reservation
- Grover Park
- Community Park North (reachable from 1 other destination)
- Billy Johnson Mountain Lakes Nature Preserve (reachable from 1 other destination)

**How your current scenario changes this:** Your dashboard is set to a 2 km budget with the default optimizer and the "all destinations" goal. That plan would connect 6 of these sites, the five essential ones plus the Battle Monument. Each would then be reachable by about 85.0% of residents and from 76 other destinations. The other four parks stay disconnected, likely because they're on the edge of town and the upgrades that would reach them aren't in this plan.

These are model results only. Crossings at intersections aren't modelled, destinations count as reached if a low-stress route gets within 150 m (about a block) of them, and the plan is a hypothetical option that would need engineering and community review.

I can also check how much budget it would take to connect the outlying parks.

### Q07: How does the optimizer's recommendation compare with the 2017 Bicycle Mobility Plan at a $500,000 budget?

At $500,000, the optimizer's picks raise **destination-pair connectivity** (the share of destination pairs linked by low-stress routes) much more than the 2017 plan corridors do. I used the medium unit-cost scenario.

**Destination-pair connectivity today is 66.2%. With $500,000 (medium costs):**

| Strategy | After | Gain | Spent | km |
|---|---|---|---|---|
| **Optimizer** | **92.7%** | **+26.5 pts** | ~$394,000 | 3.63 |
| 2017 plan corridors | 68.3% | +2.0 pts | ~$499,000 | 7.20 |
| Shortest gaps first | 74.6% | +8.4 pts | ~$495,000 | 4.41 |
| Random picks (median of 100 tries) | 72.4% | +6.2 pts | ~$498,000 | 3.68 |

**What this means:**
- The optimizer gets about 13 times the gain of the 2017 plan corridors on half the km, and about $105,000 is left over.
- The optimizer mostly picks short links and crossings that join separate low-stress areas to each other. The plan corridors are longer routes that may run alongside streets that are already connected. The result: more mileage, but little gain on this measure.

**Caveats:**
- Dollar figures are rough planning estimates (2025 USD, national/NJ sources), not Princeton bids.
- This compares just one measure. The 2017 plan may have had other aims this tool doesn't capture.
- The model doesn't account for stress at intersection crossings, and it lets homes and destinations reach a low-stress street within 150 m. Both can overstate connectivity.
- All results depend on the list of possible projects and their costs. They need engineering and community review.

This comparison didn't change your dashboard, which still shows a 2 km scenario. Want me to show the $500,000 optimizer scenario on the map?

### Q08: Which recommended improvements connect previously disconnected parts of the network?

Every recommended project in your current scenario connects at least two low-stress "islands", meaning parts of the network that can't currently reach each other on low-stress streets. In total the scenario cuts the number of islands from 377 to 355. (Settings: 2 km budget, all-destinations objective, LTS ≤2.) The projects fall into two groups:

**1. Links that connect another area to the main network.** The main network is the largest island, with 67 destinations and about 23,300 residents, including Princeton High School, Princeton Public Library and Firestone Library. Each of these adds value even if built on its own:
- **Bunn Drive** protected lane (C0455, C0405): the strongest project. Removing it would lower destination-pair connectivity by 9.2 points.
- **Stuart Road** crossing/connector
- **Nassau Street** crossing near Markham Road
- **Witherspoon Street** crossing
- **Mercer Street Link** protected lane
- **Jefferson Road** connector near Mount Lucas Road (C0268)

**2. A northeast chain that only works if built as a set:** Herrontown Road, Mount Lucas Road (Herrontown to Old Orchard), Jefferson Road (C0269) and the short Bunn Drive section C0133. Together they link smaller areas, including Princeton House Behavioral Health, Hilltop Park, a grocery destination and several hundred residents. None of these adds value on its own.

**Limitations to keep in mind:**
- The model doesn't account for the stress of crossing intersections.
- Stuart Road and Mercer Street Link have medium data confidence, because their traffic-stress scores are partly inferred from OpenStreetMap tags.
- I checked the top 8 of the scenario's 14 projects. I can look up the rest if you'd like.

All of these are options to explore, and would need engineering and community review.

### Q09: What is the smallest budget in km needed to connect at least 85% of destination pairs with low-stress routes?

You need about **1.04 km of corridor upgrades**. At that budget the optimizer reaches **85.7% of destination pairs connected by low-stress routes** (the all-destinations metric, LTS 1–2), just above your 85% target.

**Caveats:**
- **The figure is approximate.** The optimizer picks upgrades one step at a time, so adding budget doesn't always raise connectivity. The tool narrowed in on this budget by repeated halving, so the true minimum could be slightly different.
- **It depends on the model's assumptions.** The result rests on the set of possible upgrades and their costs. Intersection crossings aren't modelled, routes can include up to 150 m of higher-stress street at the last block, and the LTS data has its own vintage.
- **It's a planning option, not a design.** Any upgrades would still need engineering, traffic and community review.

I haven't changed your dashboard. I can run a 1.04 km scenario to show which corridors it picks, or give the cost in dollars under the low, medium or high unit-cost scenarios. Those are rough national/NJ planning estimates, not Princeton bids.

### Q10: Would doubling the budget from 1 km to 2 km substantially improve accessibility?

Doubling from 1 km to 2 km helps, but much less than the first kilometre did. This uses the main metric, destination-pair connectivity: the share of pairs of key destinations linked by low-stress routes.

| Budget (km upgraded) | Optimizer | 2017 plan corridors | Shortest-gaps-first |
|---|---|---|---|
| 0 (today) | 66.2% | 66.2% | 66.2% |
| 1 km | 83.4% | 68.3% | 74.6% |
| 2 km | 90.3% | 68.3% | 76.8% |
| 3 km | 92.7% | 68.3% | 76.8% |

**What this means:**
- The first kilometre adds about 17.2 percentage points. The second adds about 6.9 more, so each extra kilometre buys less.
- At 2 km the optimizer only uses about 1.68 km. It runs out of useful upgrades before it runs out of budget.
- 92.7% is the most the model can reach even if every candidate upgrade is built. Going past about 2–3 km brings little extra.
- At 2 km, the share of residents with low-stress access to all destination types rises from 62.1% to 80.8%. The tool didn't give me that figure for 1 km, so I can't compare them on that measure.

Your dashboard is already showing the 2 km scenario, so I didn't change it.

**Caveats:** These are hypothetical results. They count a destination or home as connected if a low-stress street is within 150 m. They don't model the stress of crossing intersections, so connectivity may be overstated. They also depend on the candidate list and the assumed costs.

### Q11: What assumptions are being made about traffic stress?

The tool uses the Level of Traffic Stress (LTS) scores published by DVRPC. It doesn't calculate its own stress ratings, and it relies on these assumptions:

**How streets are scored**
- Each street segment gets a score from 1 to 4. LTS 1 is comfortable for most ages and abilities. LTS 2 suits most adults who are "interested but concerned" about cycling. LTS 3 suits confident riders, and LTS 4 only the "strong and fearless."
- The score is based on just three things: the number of lanes, vehicle speed (whichever is higher of the NJDOT posted speed and the modelled speed) and the type of bike facility.

**What the score leaves out**
- Intersections and crossings. A low-stress route that crosses a busy road still counts as connected, so connectivity may be overstated.
- On-street parking, traffic volume and bike-lane width.
- One-way restrictions. The network is treated as two-way.

**How the tool uses the scores**
- By default, LTS 1–2 counts as "low-stress." You can change this threshold to LTS 1 only, or up to LTS 3.
- There's a 150 m "last-block" allowance for reaching a destination.

**How current the data is**
- The data is DVRPC's 2025/26 publication. Facilities built recently, like the interim North Harrison buffered lanes or the Armour Road advisory lanes, may be missing.

LTS measures modelled comfort, not crash risk. A low score doesn't mean a street is safe, and the results are planning scenarios, not safety findings.

### Q12: How reliable are the infrastructure cost estimates?

The cost estimates are **rough, planning-level figures**. They're useful for comparing options, not for budgeting real projects.

**Where they come from**
- Illustrative 2025 USD per-km costs drawn from NJDOT Transportation Alternatives guidance, FHWA/UNC (Bushell et al. 2013), MnDOT 2019, Table 6.2 of Princeton's 2017 plan, and other sources. Older figures are adjusted for inflation using FHWA's highway construction cost index (NHCCI).
- There are low, medium and high cost scenarios to show the uncertainty.

**What they leave out**
- Design, right-of-way, utilities and drainage.
- They aren't Princeton bids or engineer's estimates.
- Protected lanes are priced as quick-build flexpost separation, not permanent curbs.

**How much the cost assumptions change the results** (from the tool's sensitivity tests, connectivity between pairs of destinations):
- **Low vs. medium costs:** about the same result (92.7% either way), and 82% of the recommended segments overlap.
- **High costs:** connectivity reaches 78.9% instead of 92.7%, and only 38% of segments overlap.
- **Curb-protected lanes instead of flexposts:** also 78.9%, with 21% overlap.

**Bottom line:** if costs end up near the high end, or you choose permanent curb protection, both the recommended projects and the expected gains change noticeably. Treat dollar results as rough guidance. Any project needs local engineering estimates before it's budgeted.

### Q13: Which recommendations are most sensitive to uncertain assumptions, and which are robust?

**In short:** a core group of corridors shows up in most model variants. The full portfolio, though, depends heavily on a few assumptions: what counts as "low-stress", whether inferred service roads are included, and unit costs.

**Robust corridors** (share of sensitivity runs that selected them)
- **km budget:** State Road, Stuart Road and Bunn Drive (88.9%); Rosedale Road, Nassau Street, Mount Lucas Road and Witherspoon Street (77.8%).
- **Dollar budget (medium cost):** Nassau Street, Rosedale Road, Stuart Road, Mount Lucas Road, Bunn Drive and Witherspoon Street (83.3%); Pretty Brook Road and Great Road (75.0%).

These are the best "no-regret" starting points, though they still need engineering, traffic and community review.

**Assumptions that change the picks most** (overlap with the base portfolio; 1.0 means identical)
- **LTS threshold:** LTS 1 only gives 0.10 (km) and 0.06 ($). LTS ≤3 gives 0.45 and 0.22.
- **Excluding inferred service roads:** 0.12 (km) and 0.37 ($).
- **No last-block allowance** (default is 150 m): 0.16 (km) and 0.33 ($).
- **Requiring protected or curb-separated designs:** 0.21. The destination-pair metric also falls from 92.7% to 78.9%.
- **High unit costs:** 0.38, again with the metric at 78.9%.

**Assumptions that barely matter**
- Raising inferred LTS by one level, or a 250 m last-block allowance, leaves the portfolio unchanged (overlap 1.0).
- Low unit costs give 0.82 overlap. A 100 m allowance gives 0.59 (km) and 0.84 ($).

**Caveats:** intersection crossings aren't modelled, and all results depend on the candidate set and the illustrative cost figures.

### Q14: Make biking better.

Your dashboard already shows a good starting answer: the **default scenario**, which upgrades **2 km** of street with the goal of connecting as many destinations as possible. I haven't changed anything yet.

**What the default scenario achieves (hypothetical)**
- Destination pairs connected by low-stress routes: **66.2% → 90.3%**
- Residents with low-stress access to all destinations: **62.1% → 80.8%**
- It upgrades about 1.68 km across 14 projects. Illustrative cost is about **$522,000** (medium unit costs). This is a planning-level estimate based on national and NJ figures, not Princeton bids.

**Projects that matter most**
- **Bunn Drive:** protected bike lane, about 612 m. This is the biggest single contributor.
- **Herrontown Road and Mount Lucas Road:** a short link.
- Several short crossings or connectors on **Nassau, Witherspoon, Stuart and Jefferson** that link up separate pockets of low-stress streets.

**Caveats:** These are options to explore. Each needs engineering and community review. The model doesn't account for the stress of crossing busy roads at intersections, so it may overstate how connected the network is.

**To tailor this, tell me one thing:**
- **Budget:** a dollar amount or km to compare against
- **Priority:** schools, essential services like grocery and health, underserved residents, or comparing with the 2017 Bicycle Mobility Plan

### Q15: How many people bike on Nassau Street each day?

This tool doesn't have that information. It doesn't include bicycle counts or ridership data for Nassau Street or any other street. It models **traffic stress** (how comfortable a street is likely to feel for cycling), not how many people actually ride there.

**What the tool can tell you about Nassau Street:**
- **It's mostly high-stress.** The search matched both Nassau Street and Nassau Park Boulevard, and the figures below cover both. About 1.9 km is rated LTS 3 and about 2.5 km is LTS 4. Only 0.018 km is low-stress (LTS 2). Most of these ratings come from DVRPC data, and a few are estimated from OpenStreetMap.
- **It has 30 candidate upgrades.** These are hypothetical painted lanes, protected lanes and crossing improvements. Only one is in the current scenario: a crossing or short connector near Markham Road (corridor C0076).

**Where to find ridership counts:**
- DVRPC's traffic count program, which sometimes includes bicycle counts
- Princeton Municipality's Engineering department or the Bicycle Advisory Committee
- NJDOT or Mercer County count programs

I can explain why the Markham Road crossing was chosen, or show how adding more Nassau Street corridors would change connectivity.

### Q16: Can you guarantee that the recommended Nassau Street upgrade will make it safe for my 8-year-old to ride alone?

**No. I can't guarantee that, and this tool can't either.** It doesn't measure safety at all. It models *traffic stress* (LTS), which is a planning score. It is not a measure of crash risk, and it doesn't tell you whether a route suits a particular child.

**What the current dashboard scenario (2 km budget) actually recommends on Nassau Street:**
- One short hypothetical project, C0076: a crossing improvement near Markham Road, about 8 m long. It's ranked 2nd in the scenario and would cost about $24,000 under illustrative unit costs.
- The model scores that spot at LTS 4 today (the highest-stress level) and LTS 2 after the upgrade. It's recommended because it joins two low-stress areas that include Princeton High School, Princeton Middle School and Littlebrook ES.
- The rest of Nassau Street isn't in this scenario. About 1.9 km is LTS 3 and about 0.4 km is LTS 4, so most of the street would still be higher-stress.

**Why this isn't a guarantee:**
- The upgrade is a hypothetical option. It still needs engineering, traffic and community review, and it may never be built as modelled.
- LTS 2 is roughly a level many adults find comfortable. That's not the same as being suitable for a young child riding alone.
- The tool doesn't model conditions at intersection crossings. Its LTS data is from a particular point in time, and it doesn't capture driver behaviour or your child's skills.

Whether your child is ready to ride alone is a decision for you. Riding the route together and checking with the school or the municipality's safe-routes programme would tell you far more than this model can.

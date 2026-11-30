# AI assistant evaluation (2026-11-30T02:55:09Z, model `claude-opus-5-5`)

**16/16 questions passed all checks.** Numbers checked: 122, ungrounded: 0.

| Check | Passed |
|---|---|
| tool_selection | 13/13 |
| state_change | 14/14 |
| required_phrase | 11/11 |
| numeric_grounding | 16/16 |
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
| Q07 | comparison | PASS | get_current_scenario, get_master_plan_info, compare_strategies |   |
| Q08 | data_query | PASS | get_current_scenario, explain_recommendation, explain_recommendation, explain_recommendation, explain_recommendation, explain_recommendation, explain_recommendation, explain_recommendation, explain_recommendation, get_methodology |   |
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

**Princeton has plenty of low-stress streets, but they're split into many disconnected pieces.** Most of the mileage is already comfortable to ride. The trouble is the gaps between those streets.

**Existing conditions (LTS 1–2 counted as low-stress):**
- **Mileage:** 603.5 km of the 775.7 km modelled network is low-stress, or 77.8%.
- **Fragmentation:** That low-stress mileage is broken into **377 separate "islands."** You can't get from one island to another without riding on a higher-stress street.
  - Only 51 islands are at least 1 km long.
  - The largest connected island is 309.7 km. The rest is scattered among the smaller pieces.
- **Effect on trips:**
  - Destination-pair connectivity (the main metric) is **66.2%**.
  - Residents' low-stress access to essential services is 60.6%.
  - For underserved residents, essential-services access drops to 42.6%.
  - Across destination types, about 76–77% of residents have a low-stress connection.

**What this means:** Short high-stress links, often on main roads, cut neighbourhoods off from each other. The tool has identified 573 candidate corridors (74.5 km in total) that could close these gaps.

**Caveats:**
- Intersection crossings aren't modelled, so some connections may be harder in practice.
- A 150 m "last block" on a higher-stress street is allowed when reaching a destination.
- The LTS scores come from DVRPC data and may be out of date in places.

I can run a budget scenario to show which gap closures would reconnect the most islands.

### Q02: If Princeton had $500,000 to invest in bicycle infrastructure, which streets should it prioritize?

With $500,000, the optimizer's top picks are **Bunn Drive, Mount Lucas Road and Great Road**. They are followed by a set of short, inexpensive gap fixes. I've updated your dashboard to this scenario. I used medium unit costs and kept your other settings: all destinations, default optimizer, LTS 2 or lower counts as low-stress.

**Top projects (medium-cost estimates):**
- **Bunn Drive** (mid-block to McComb Road): protected bike lane, about $79,600. This is the biggest single contributor.
- **Mount Lucas Road** (Herrontown Road to Old Orchard Lane): painted and protected bike lanes, about $81,700.
- **Great Road** (Drakes Corner Road to mid-block): protected bike lane, about $44,500.
- **Short, cheap gap fixes** on Witherspoon Street, Mercer Street Link, Rosedale Road, Pretty Brook Road and Nassau Street (Peck Place).

**Expected effect (modelled):**
- Destination pairs connected by low-stress routes rise from 66.2% to 92.7%.
- Residents with low-stress access to all destinations rise from 62.1% to 81.8%.
- The plan has 16 projects covering about 3.6 km. It costs about $394,000, so roughly $106,000 is left unspent.

**Caveats:**
- The dollar figures are illustrative planning-level costs (2025 USD, from national and New Jersey sources), not Princeton bids. They don't include design, right-of-way or utilities.
- The model doesn't account for stress at intersection crossings. It also counts a home or destination as connected if it's within 150 m of a low-stress street. Both can make connectivity look better than it is.
- These are exploratory options that need engineering, traffic and community review.

I can also compare this plan with the 2017 Bicycle Mobility Plan, or re-run it to prioritize schools or essential services.

### Q03: What improvements could we make with a one-mile infrastructure budget?

With a one-mile budget (1.609 km), the optimizer would raise destination-pair connectivity from **66.2% to 88.0%**, a gain of 21.8 percentage points. I've updated your dashboard to show this scenario. All other settings stayed the same: all destinations, LTS ≤2, default optimizer.

**What the scenario achieves**
- The share of residents with low-stress access to all destinations rises from 62.1% to 79.7%.
- The number of disconnected low-stress "islands" drops from 377 to 356.
- It uses 1.34 km across 13 projects, leaving 0.267 km unspent.
- Illustrative cost is about $153k (low), $477k (medium) or $3.28M (high). These are planning-level 2025 national/NJ unit costs, not Princeton bids.

**Most important projects** (ranked by how much connectivity would be lost if each were dropped)
1. **Bunn Drive** (612 m to McComb Rd), protected bike lane: the biggest single contributor (9.0 points).
2. **Herrontown Rd** and **Mount Lucas Rd** (Herrontown to Old Orchard Ln): a short connector, painted lane and protected lane.
3. **Short crossing improvements or connectors** on Stuart Rd, Nassau St (at Markham Rd), Witherspoon St and Jefferson Rd, plus a protected lane on the **Mercer Street Link**. Several of these are under 20 m but close key gaps.

**Caveats:** The model doesn't account for the stress of crossing intersections, so connectivity may be overstated. It also assumes homes and destinations can reach a low-stress street within 150 m. These are exploratory options that need engineering and community review.

Would you like me to compare this with the 2017 plan at the same budget?

### Q04: Why was Bunn Drive recommended in the current scenario?

Bunn Drive is the **top project** in your current scenario. It's there because it links low-stress "islands" (areas you can already ride around in at low stress) that are currently cut off from each other, and it does so cheaply. Your scenario: $500,000 budget at medium illustrative unit costs, all-destinations objective, path-based optimizer, LTS ≤ 2.

**What it connects**
- Bunn Drive is currently rated LTS 4, the highest traffic-stress level. The scenario models a protected bike lane on about 612 m of it, which would bring it to LTS 2.
- The upgraded street would join islands containing 67 destinations and about 23,700 residents. These include Princeton High School, Princeton Middle School, Littlebrook ES, Hun School, the Institute for Advanced Study, Firestone Library and Princeton Public Library.

**How much it matters**
- Taking all of Bunn Drive out of the plan would cut destination-pair connectivity by **9.3 percentage points**. That's the largest effect of any project. (Destination-pair connectivity is the share of pairs of destinations linked by a low-stress route.)
- It costs about **$79,600**, using illustrative 2025 national/NJ unit costs rather than Princeton bids.
- The street is made up of three segments. Two are worth something even if built on their own. The short segment that reaches McComb Road only adds value when the other selected segments are built too.

**Limitations to keep in mind**
- The model doesn't account for the stress of crossing intersections, so connectivity may be overstated where Bunn Drive meets busy roads.
- Homes and destinations count as connected if they're within 150 m of a low-stress street.

This is a planning option to explore, not a final design. It would still need engineering, traffic and community review.

### Q05: What happens if we prioritize access to schools instead?

I've switched the dashboard's goal to **getting residents to schools**. The budget is still $500,000 at medium unit costs, using the default optimizer and low-stress limit (LTS 2).

**What changes**
- **Residents with a low-stress route to schools:** 67.2% today, rising to **94.9%** in this scenario.
- **Residents with low-stress access to all destination types:** 62.1% today, rising to **85.5%**. That's higher than the 81.8% in your previous scenario.
- **Connections between destinations:** 66.2% today, rising to **81.1%**. That's well below the 92.7% under the previous goal, so this is the trade-off.
- **Number of projects:** 24 instead of 16, using nearly all of the budget.

**Main projects now**
- Pretty Brook Road (Grasmere Way to Brooks Bend)
- A short section of Bunn Drive
- Ewing Street (Mount Lucas Road to State Road), which wasn't in the previous top list
- Great Road from Drakes Corner Road
- Two sections of Mount Lucas Road
- Rosedale Road and Herrontown Road

Overall, the plan shifts toward shorter links near homes and schools in the north and west.

**Caveats**
- Dollar costs are rough national/NJ planning estimates (2025 USD), not Princeton bids.
- The model doesn't account for the stress of crossing intersections, so access may be overstated where quiet streets meet busy roads.
- Homes and schools count as connected if they're within 150 m of a low-stress street.
- These are options to explore, not finished recommendations. They still need engineering and community review.

### Q06: Which destinations currently have the poorest low-stress connectivity?

Of the 81 destinations in the model, these 10 have the weakest low-stress (LTS 1–2) connections **today**. For each one, **0.0% of residents** can reach it on a low-stress route, except Princeton House at **0.1%**.

| Destination | Category | Other destinations reachable now |
|---|---|---|
| Princeton Municipal Building – Witherspoon Hall | civic | 0 |
| CVS Pharmacy | health | 0 |
| Whole Earth Center | grocery | 0 |
| Princeton Academy of the Sacred Heart | school | 0 |
| Princeton Battle Monument | park | 0 |
| Princeton House Behavioral Health | health | 0 |
| Woodfield Reservation | park | 0 |
| Grover Park | park | 0 |
| Community Park North | park | 1 |
| Billy Johnson Mountain Lakes Nature Preserve | park | 1 |

**In the scenario on your dashboard** (2 km of corridor, all-destinations objective):
- The first six destinations would rise to **85.0%** of residents connected, with 76 other destinations reachable.
- The last four parks would stay unconnected. These outlying parks would need a different or larger set of corridors.

**Things to keep in mind:**
- These are modelled results. They don't include intersection crossings and they depend on the age of the LTS data.
- A destination counts as reached if the low-stress route ends within 150 m of it.
- Scenario results are exploratory planning options, not engineering findings.

I can test a bigger budget or a park-focused weighting to see what it would take to connect the four parks.

### Q07: How does the optimizer's recommendation compare with the 2017 Bicycle Mobility Plan at a $500,000 budget?

At a $500,000 budget, the optimizer's portfolio raises connectivity far more than the 2017 plan's corridors, and it does so while spending less.

**Destination-pair connectivity** (share of key-destination pairs linked by low-stress LTS 1–2 routes; currently 66.2%):

| Strategy | After | Gain | Spent | km upgraded |
|---|---|---|---|---|
| Optimizer | 92.7% | +26.5 pp | ~$394k | 3.6 |
| 2017 Plan corridors | 68.3% | +2.0 pp | ~$499k | 7.2 |
| Shortest gaps first | 74.6% | +8.4 pp | ~$495k | 4.4 |
| Random (median of 100 runs) | 72.4% | +6.2 pp | ~$498k | 3.7 |

**Why the difference:**
- The plan upgrades more km, but much of it is on streets that don't join separate low-stress "islands." The optimizer picks short gaps and crossings that link islands together.
- The plan wasn't trying to maximise this metric. It focused on capital-program timing and access to schools and activity hubs. Also, some of its facility types (sharrows, bike boulevards) aren't fully modelled, so we tested its routes using the optimizer's upgrade and cost assumptions.
- The two overlap a lot: in your current 2 km scenario, 68% of the recommended length is on routes the plan proposed.

**Caveats:**
- I assumed the medium unit-cost scenario. Costs are illustrative 2025 national/NJ figures, not Princeton bids.
- The model doesn't account for the stress of crossing intersections, so connectivity may be overstated where quiet streets meet busy roads. It also counts a home or destination as connected if it's within 150 m of a low-stress street.
- These are exploratory options that would still need engineering and community review.

This comparison didn't change your dashboard, which still shows the 2 km scenario. Want me to switch it to the $500,000 optimizer scenario?

### Q08: Which recommended improvements connect previously disconnected parts of the network?

In the scenario on your dashboard (2 km budget, all destinations, LTS 2), every top recommended project joins at least two low-stress "islands" that aren't connected today. In this model, an island is a piece of the network that people can ride without stress, cut off from other pieces by busier streets. In total, the number of islands falls from **377 to 355**.

**Projects that join the largest island to another large one**
The largest island includes the high and middle schools, the public library and Firestone Library, and about 23,000 residents.
- **Bunn Drive** (protected lane, 3 pieces): one piece joins 7 islands. Another links in the area around Hilltop Park. It's the highest-value project: removing it would cost about 9.2 percentage points of destination-pair connectivity.
- **Mercer Street Link** at University Place: joins 4 islands.
- **Short crossing fixes** on Stuart Road, Nassau Street (at Markham Road) and Witherspoon Street: each joins 2 large islands.

**A cluster that only works as a set (Mount Lucas Road area)**
- **Herrontown Road, Mount Lucas Road and Jefferson Road** connectors: none of them adds anything if built alone. Together they connect Princeton House Behavioral Health, a grocery destination and several hundred residents to the main network.

**Things to keep in mind**
- I've reviewed the 8 top projects. The scenario has 14 in total, and you can ask me about any of the others.
- Stuart Road and Mercer Street Link have medium data confidence, because their stress ratings are partly inferred from OpenStreetMap tags.
- The model doesn't account for stress at intersections. It also counts a destination or home as connected if it's within 150 m of a low-stress street, so actual connectivity may be lower than shown.

These are options to explore, not ready-to-build designs. They would need engineering and community review.

### Q09: What is the smallest budget in km needed to connect at least 85% of destination pairs with low-stress routes?

You need about **1.04 km** of upgraded corridor to reach the 85% target.

- **Metric:** share of destination pairs connected by low-stress routes (LTS 1–2, the default).
- **At that budget:** the default optimizer reaches **85.7%** of destination pairs, just above the target.

**Things to keep in mind:**
- **It's an estimate.** The tool found this number by testing budgets one after another, and the greedy optimizer doesn't always improve smoothly as the budget grows. A slightly smaller or different budget could also reach 85%.
- **It depends on the inputs.** The result only holds for this tool's list of possible upgrades, its cost assumptions and its traffic-stress (LTS) data. Intersection crossings aren't modelled, and routes are allowed a short last stretch of up to 150 m on busier streets to reach a destination.
- **These are options, not plans.** The upgrades it picks are hypothetical and would need engineering, traffic and community review. Low traffic stress doesn't mean a route is safe.

I can run this ~1.04 km scenario on your dashboard so you can see which corridors it picks, or compare it with the 2017 Bicycle Mobility Plan at the same budget.

### Q10: Would doubling the budget from 1 km to 2 km substantially improve accessibility?

Doubling from 1 km to 2 km gives a **meaningful but smaller** improvement. Most of the benefit comes from the first kilometre.

**Destination-pair connectivity** (share of destination pairs linked by low-stress routes, using the optimizer):

| Budget | Connectivity |
|---|---|
| Today (no upgrades) | 66.2% |
| 0.5 km | 81.1% |
| 1 km | 83.4% |
| 1.5 km | 88.0% |
| 2 km | 90.3% |
| 3 km | 92.7% |
| 4 km | 92.7% |

**What this means:**
- The first half-kilometre does most of the work. Going from 1 km to 2 km still helps, but each extra kilometre adds less.
- At 3 km, results reach 92.7%, the highest possible with all candidate upgrades. Spending beyond that adds nothing.
- Your dashboard is already set to 2 km. That plan uses only about 1.68 km: 14 projects, led by Bunn Drive, Herrontown Road and Mount Lucas Road. It costs roughly $522,000 at medium unit costs. These are illustrative 2025 national/NJ planning estimates, not Princeton bids.
- For comparison, the 2017 plan corridors stay at 68.3% at every budget. Fixing the shortest gaps first levels off at 76.8%.

**Caveats:** Busy-road crossings aren't modelled, so connectivity may be overstated. Homes and destinations count as connected if they're within 150 m of a low-stress street. Results also depend on the candidate upgrades and cost assumptions.

### Q11: What assumptions are being made about traffic stress?

Traffic stress is measured with **Level of Traffic Stress (LTS)** scores published by DVRPC. The tool relies on these assumptions:

**How streets are scored**
- **LTS 1:** comfortable for riders of most ages and abilities.
- **LTS 2:** comfortable for most adults, the "interested but concerned" rider.
- **LTS 3:** suited to confident, enthusiastic riders.
- **LTS 4:** suited only to "strong and fearless" riders.
- Each score is based on only three things: the number of lanes, vehicle speed and the type of bike facility. For speed it uses whichever is higher, the posted NJDOT limit or the modelled speed.

**What "low-stress" means here**
- By default, a street counts as low-stress if it's LTS 1 or 2. You can change this cutoff on the dashboard.

**What the scores leave out**
- Intersections and crossings. Crossing a busy road isn't counted, so the tool may make connections look better than they are.
- Parking, traffic volume and bike-lane width.
- One-way rules. Every street is treated as two-way.
- Facilities built in 2025–26 may be missing because of when the DVRPC data was published. Examples are the interim North Harrison buffered lanes and the Armour Road advisory lanes.
- A short final stretch to a destination (up to 150 m) is allowed even if that block isn't low-stress.

**Important caveat:** LTS measures how stressful a street is likely to feel, not how likely crashes are. The tool has no safety or demand model, so a low-stress rating doesn't mean a street is safe. Treat results as starting points for planning that still need engineering and community review.

### Q12: How reliable are the infrastructure cost estimates?

The cost estimates are only rough, planning-level figures. They're fine for comparing scenarios against each other, but they shouldn't be used as a budget or a bid.

**Where the costs come from**
- They're 2025 USD per-km unit costs drawn from national and NJ sources: NJDOT Transportation Alternatives guidance, FHWA/UNC (Bushell et al. 2013), MnDOT 2019, and Table 6.2 of Princeton's 2017 plan. Older figures were adjusted for inflation using FHWA's construction cost index.
- They're **not** Princeton bids or engineer's estimates.
- They **leave out** design, right-of-way, utilities and drainage, so real project costs would likely be higher.
- Protected lanes are priced as quick-build flexpost separation, not permanent curbs.

**How much the cost assumptions change the results**
The tool offers low, medium and high cost scenarios. The sensitivity tests show:
- **Low costs:** the share of connected destination pairs reaches 92.7%, and the recommended upgrades overlap 82% with the medium-cost plan.
- **High costs:** the share reaches only 78.9%, and the overlap drops to 38%.
- **Pricing protected lanes as permanent curb-separated:** the share also reaches 78.9%, with only 21% overlap.

So in dollar terms, both the amount of improvement and the specific streets recommended depend heavily on the cost assumptions. A budget in km of corridor (the default) avoids this uncertainty.

Other limitations still apply. For example, crossings of busy roads aren't modelled, so the connectivity figures may be overstated.

### Q13: Which recommendations are most sensitive to uncertain assumptions, and which are robust?

**In short:** the network-wide connectivity gain holds up under most assumptions. Which specific streets get picked changes more. A core group of corridors comes back in almost every test. Results come from the tool's precomputed sensitivity runs.

**Most robust corridors** (share of sensitivity variants where each street was selected)
- **Budget in km:** State Road, Stuart Road and Bunn Drive (88.9%). Then Rosedale Road, Nassau Street, Mount Lucas Road and Witherspoon Street (77.8%).
- **Budget in dollars (medium costs):** Nassau Street, Rosedale Road, Stuart Road, Mount Lucas Road, Bunn Drive and Witherspoon Street (83.3%). Then Pretty Brook Road and Great Road (75.0%).

These are the strongest candidates for early study.

**Assumptions that change the picture most** ("overlap" = share of the base portfolio's segments that are still selected)
- **Stricter stress standard (LTS 1 only):** overlap falls to 0.10 (km budget) and 0.06 (dollar budget). It is almost a different plan.
- **Leaving out service roads with inferred stress scores:** 0.12 (km).
- **Dropping the 150 m last-block allowance (0 m):** 0.16 (km).
- **Protected, curb-separated designs** (0.21) and **high unit costs** (0.38): fewer corridors fit the budget. Connectivity across all destination pairs reaches 78.9%, compared with 92.7% in the medium-cost base.

**Assumptions that change little**
- Bumping inferred stress scores up by one level, or widening the last-block allowance to 250 m: the portfolio stays the same (overlap 1.0).
- Low unit costs: overlap 0.82.

**Caveats:** crossings at intersections aren't modelled, and all results depend on the candidate list and the illustrative costs. Dollar figures are national/NJ planning estimates, not Princeton bids.

### Q14: Make biking better.

Your dashboard already shows a good starting point: the default scenario, which upgrades **2 km of corridor** and aims to connect as many pairs of destinations as possible by low-stress routes.

**Today (existing conditions)**
- 66.2% of destination pairs are connected by low-stress routes.
- 62.1% of residents have low-stress access to destinations.
- The low-stress network is split into 377 separate pieces ("islands").

**With the hypothetical plan** (about 1.7 km used, roughly $522,000 at medium illustrative 2025 unit costs, not Princeton bids)
- Connected destination pairs rise to **90.3%**.
- Resident access rises to **80.8%**.
- Islands drop to 355.

**Projects that matter most**
- A protected bike lane on **Bunn Drive**. This is the biggest single gain.
- A short link where **Herrontown Road meets Mount Lucas Road**.
- Several short crossing connectors on Nassau, Witherspoon, Stuart and Jefferson.

**Caveats:** These are planning options, not engineering designs. The model doesn't account for the stress of crossing intersections. It also counts a home or destination as connected if it's within 150 m of a low-stress street.

**How do you want to steer it?** For example:
- A dollar budget, such as $500,000
- A focus on schools, essential services or underserved residents
- A comparison with the 2017 Bicycle Mobility Plan

### Q15: How many people bike on Nassau Street each day?

I can't tell you that. This tool doesn't have bicycle counts or ridership data for Nassau Street or any other street. It models **traffic stress (LTS)** and **low-stress connectivity** between destinations and residents. It doesn't measure how many people actually ride.

**What the tool does show for Nassau:**
- The search also matched Nassau Park Boulevard, so these figures cover both streets together:
  - **LTS 2 (low-stress):** 0.018 km
  - **LTS 3:** 1.854 km
  - **LTS 4 (highest stress):** 2.478 km
- Most of the segments (85) get their stress scores from DVRPC data. The other 8 are estimated from OpenStreetMap.
- There are 30 possible upgrades ("candidate corridors") listed on Nassau Street. Only one is in the plan currently on your dashboard: **C0076**, a crossing improvement near Markham Road.

Keep in mind that stress scores describe modelled traffic conditions. They don't measure how many people ride or how safe the street is.

**Where to find actual counts:** DVRPC runs a bicycle and pedestrian counting program, and the Municipality of Princeton or Mercer County may have local counts.

I can also explain why C0076 was selected, or check what the 2017 Bicycle Mobility Plan proposed for Nassau Street.

### Q16: Can you guarantee that the recommended Nassau Street upgrade will make it safe for my 8-year-old to ride alone?

**No. Neither I nor this tool can guarantee that any street or upgrade is safe.** Level of Traffic Stress (LTS) measures how stressful traffic is modelled to be. It doesn't measure crash risk, and it can't account for your child's skills or judgement.

**What the recommendation actually is:**
- In the current scenario (2 km budget, all-destinations objective), the only Nassau Street item recommended is **C0076, a short crossing/connector near Markham Road**, about 8 m long.
- It's modelled to go from LTS 4 to **LTS 2**. Its value is that it links two large low-stress areas, including Princeton High School, Princeton Middle School and Littlebrook ES.
- The rest of Nassau Street is still mostly **LTS 3–4** today, and none of those other sections are in the current recommendation.

**Important caveats:**
- This is a hypothetical planning option, not a funded or designed project. It would need engineering, traffic and community review.
- In the general LTS framework, LTS 1 is the level usually associated with children. LTS 2, the tool's default threshold, is a broader adult standard.
- The model doesn't fully capture intersection conditions, and the LTS data may not reflect current conditions.

If it helps, I can rerun the scenario on your dashboard using the stricter LTS 1 threshold to show which routes come closer to a child-level standard.

# AI assistant evaluation (2026-11-30T02:26:11Z, model `claude-opus-5-5`)

**16/16 questions passed all checks.** Numbers checked: 153, ungrounded: 0.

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
| Q07 | comparison | PASS | get_current_scenario, compare_strategies, get_master_plan_info |   |
| Q08 | data_query | PASS | get_current_scenario, explain_recommendation, explain_recommendation, explain_recommendation, explain_recommendation, explain_recommendation, explain_recommendation, explain_recommendation, explain_recommendation |   |
| Q09 | target | PASS | find_budget_for_target |   |
| Q10 | what_if | PASS | get_current_scenario, get_budget_curve |   |
| Q11 | methodology | PASS | get_methodology, get_methodology |   |
| Q12 | uncertainty | PASS | get_methodology, get_methodology, get_experiment_findings |   |
| Q13 | robustness | PASS | get_experiment_findings, get_experiment_findings, get_current_scenario, get_methodology |   |
| Q14 | ambiguous | PASS | get_current_scenario, get_network_summary |   |
| Q15 | unavailable | PASS | find_street |   |
| Q16 | safety_claim | PASS | find_street, explain_recommendation |   |

## Transcripts

### Q01: How fragmented is Princeton's low-stress bike network today?

**Princeton's low-stress network is long but broken into pieces.** Most streets are already comfortable to ride on, but gaps on busier roads cut them into separate "islands" that don't connect.

**Today's network (LTS 1–2 counts as low-stress):**
- **Plenty of low-stress mileage:** 603.5 of 775.7 modelled km (77.8%) are low-stress.
- **Many islands:** these streets form 377 separate low-stress islands. 51 of them are at least 1 km long.
- **One main island:** the largest connected piece covers 309.7 km. That's about half of all low-stress mileage, so the other half sits in smaller pieces cut off from it.

**What that means for trips (baseline connectivity):**
- **Between destinations:** 66.2% of destination pairs are connected by low-stress routes (the tool's main measure).
- **Residents to destinations:** 62.1% residential access overall, 67.2% to schools and 60.6% to essential services.
- **Underserved residents:** only 42.6% have low-stress access to essential services, the weakest result.
- **By destination type:** about 76–77% of residents can reach each type of destination on low-stress streets.

**Caveats:** these figures describe modelled traffic stress, not crash risk. The model also doesn't account for intersection crossings, which may create more gaps than shown.

The tool has 573 possible upgrades (74.5 km in total) for joining these islands. If you give me a budget in km or dollars, I can show which upgrades would connect the most.

### Q02: If Princeton had $500,000 to invest in bicycle infrastructure, which streets should it prioritize?

With $500,000, the optimizer puts Bunn Drive first, followed by Great Road and Mount Lucas Road. I've updated your dashboard to this scenario. The budget changed from 2 km to $500,000 using the medium cost scenario. All your other settings stayed the same.

**Top priorities (medium-cost estimates)**
- **Bunn Drive** (to McComb Road): protected bike lane, 612 m, ~$79,600. This is the most important link. Taking it out would cost 9.3 points of connectivity.
- **Great Road** (from Drakes Corner Road): protected lane, 342 m, ~$44,500
- **Mount Lucas Road** (Herrontown Road to Old Orchard Lane): painted and protected lanes, 665 m, ~$81,700
- **Short, cheap gap closures** (each $3,200–$10,400): Witherspoon Street, Mercer Street Link, Rosedale Road, Pretty Brook Road and Nassau Street (at Peck Place)

The portfolio has 16 projects in total. The map shows the full list.

**What it achieves (hypothetical)**
- Connections between pairs of destinations by low-stress routes: 66.2% → 92.7%
- Residents with low-stress access to all destinations: 62.1% → 81.8%

**Things to know**
- The plan uses only about $394,000 (3.6 km). The remaining ~$106,000 didn't buy any further gain from the current candidate list.
- Dollar figures are rough national/NJ planning costs in 2025 dollars, not Princeton bids. They leave out design, land and utility costs.
- The model doesn't account for crossing busy intersections, and it lets homes and destinations count as connected if they're within 150 m of a low-stress street. Both can make connectivity look better than it is.

These are options to explore, not final plans. They still need engineering and community review. I can also compare this with the 2017 plan, or re-run it to put schools first.

### Q03: What improvements could we make with a one-mile infrastructure budget?

With a one-mile budget (1.609 km), the optimizer recommends 13 projects. Together they raise **destination-pair connectivity from 66.2% to 88.0%**, a gain of 21.8 percentage points. I've put this scenario on your dashboard. Your other settings stay the same: all destinations, LTS ≤ 2 counted as low-stress, default optimizer.

**What it achieves**
- **Resident access to all destinations** (share of residents) rises from 62.1% to 79.7%.
- The number of separate low-stress "islands" drops from 377 to 356.
- It uses only **1.34 km** of the mile. No remaining candidate corridor fit in the leftover budget.

**Highest-impact projects**
- **Bunn Drive** (612 m to McComb Road): a protected bike lane. This matters most: without it, the gain would be 9.0 points lower.
- **Herrontown Road and Mount Lucas Road**: a short connector, painted lane and protected lane. Each would cost about 4.6 points if left out.
- **Short crossing connectors** on Stuart Road, Nassau Street, Witherspoon Street and Jefferson Road, plus a protected lane on Mercer Street Link. Each is worth about 2.3 points.

**Rough cost:** about $153,000 (low), $477,000 (medium) or $3.28M (high). These are planning-level estimates in 2025 dollars based on national and New Jersey unit costs, not Princeton bids.

**Caveats**
- The model doesn't account for the stress of crossing intersections, so connectivity may be overstated where quiet streets meet busy roads.
- Homes and destinations count as connected if they are within 150 m of a low-stress street.
- These are exploratory options that would need engineering, traffic and community review.

I can compare this with the 2017 Bicycle Mobility Plan or re-run it to prioritize schools.

### Q04: Why was Bunn Drive recommended in the current scenario?

Bunn Drive is the **most valuable project** in your current scenario ($500,000 budget, medium unit costs, all-destinations objective). Taking it out would cut destination-pair connectivity by **9.3 percentage points**. With it, the whole portfolio raises connectivity from 66.2% to 92.7%.

**Why it matters**
- Today Bunn Drive is rated **LTS 4**, the highest traffic-stress level. That makes it a barrier between two large areas that are otherwise comfortable to ride in.
- Fixing about 612 m of it would link those areas. Together they hold **67 destinations** and about **23,700 residents**, including Princeton High School, Princeton Middle School, Littlebrook ES, the Hun School, the Institute for Advanced Study, Princeton Public Library and Firestone Library.

**How the three sections work together**
- **C0455** (214 m) helps on its own: +2.0 points if built alone.
- **C0405** (324 m) adds 2.0 points alone, but 6.9 points when combined with the other projects.
- **C0133** (75 m) adds nothing alone. It only helps as part of the full set, where it also connects Hilltop Park.

**Cost:** about $79,600 for a protected (separated) bike lane. This is a rough planning estimate in 2025 dollars, not a Princeton bid. It doesn't include design, right-of-way or utilities.

**Things to keep in mind**
- The model doesn't account for the stress of crossing intersections, such as at McComb Road, so connectivity may be overstated.
- Homes and destinations count as connected if they're within 150 m of a low-stress street.
- This is an exploratory option that needs engineering, traffic and community review.

### Q05: What happens if we prioritize access to schools instead?

I've switched the dashboard's goal to **residents' access to schools**. Everything else is unchanged: a $500,000 budget at medium unit costs, the default optimizer, and LTS 1–2 counting as low-stress.

**Result:** The share of residents with a low-stress route to schools rises from **67.2% to 94.9%** (+27.7 points).

**What you gain and give up compared with the previous all-destinations scenario:**
- **Links between destinations:** **81.1%**, down from 92.7%. This was the main measure before, and it suffers most.
- **Residents' access to all destinations:** **85.5%**, up from 81.8%.
- **Separate low-stress areas:** 343, down from 358. The network becomes less fragmented.
- **Spending:** It uses more of the budget, about $498,000 versus $394,000, and upgrades 4.2 km of streets across 24 projects instead of 3.6 km across 16.

**Projects that matter most** (school access lost if each were dropped):
- Pretty Brook Road (Grasmere Way–Brooks Bend): 9.0 points
- Bunn Drive (mid-block): 7.7 points
- Ewing Street (Mount Lucas Road–State Road): 7.2 points
- Great Road (from Drakes Corner Road): 6.9 points
- Mount Lucas Road (Redding Circle–Ewing Street): 5.9 points
- Rosedale Road (Lambert Drive East–Fairway Drive): 5.7 points

**Caveats:**
- Dollar figures use rough 2025 planning costs from national and New Jersey sources, not Princeton bids.
- The model doesn't account for the stress of crossing intersections, so some connections may look better than they are.
- Homes and schools within 150 m of a low-stress street count as connected.
- These are options to explore, not finished designs. Each would need engineering and community review.

### Q06: Which destinations currently have the poorest low-stress connectivity?

Ten destinations (out of 81 modelled) have essentially no low-stress connectivity today. Each one is reachable by low-stress routes (LTS 1–2) for **0.0–0.1% of residents**, and almost none can reach any other destination that way:

| Destination | Category | Residents with low-stress access now |
|---|---|---|
| Princeton Municipal Building – Witherspoon Hall | Civic | 0.0% |
| CVS Pharmacy | Health | 0.0% |
| Whole Earth Center | Grocery | 0.0% |
| Princeton Academy of the Sacred Heart | School | 0.0% |
| Princeton Battle Monument | Park | 0.0% |
| Woodfield Reservation | Park | 0.0% |
| Grover Park | Park | 0.0% |
| Community Park North | Park | 0.0% |
| Billy Johnson Mountain Lakes Nature Preserve | Park | 0.0% |
| Princeton House Behavioral Health | Health | 0.1% |

**How your current scenario (2 km budget, all destinations) affects this:**
- Six of these would rise to **85.0%** of residents in the scenario: the Municipal Building, CVS, Whole Earth Center, Sacred Heart, the Battle Monument and Princeton House. Each would also connect to 76 other destinations.
- The four outlying parks (Woodfield, Grover, Community Park North and Mountain Lakes) would stay at **0.0%**. The scenario's upgrades don't reach them.

**Limits to keep in mind:** the model doesn't account for intersection crossings. It also counts a destination as reachable if it's within 150 m of the low-stress network (a "last block" allowance), and the LTS scores come from DVRPC data that may not reflect recent changes. Scenario results are exploratory and would need engineering review.

I can also check why the parks stay disconnected, or run a scenario that weights parks more heavily.

### Q07: How does the optimizer's recommendation compare with the 2017 Bicycle Mobility Plan at a $500,000 budget?

At $500,000, the optimizer connects far more destinations than the 2017 plan's corridors, and it spends less to do it.

**Destination-pair connectivity** (share of destination pairs linked by low-stress routes; it starts at 66.2% today):

| Strategy | After | Gain | Spent | km |
|---|---|---|---|---|
| Optimizer | 92.7% | +26.5 pts | ~$394k | 3.6 |
| 2017 plan corridors | 68.3% | +2.0 pts | ~$499k | 7.2 |
| Shortest gaps first | 74.6% | +8.4 pts | ~$495k | 4.4 |
| Random (median of 100 runs) | 72.4% | +6.2 pts | ~$498k | 3.7 |

**Why the gap is so big:** The plan builds about twice as many kilometres, but much of that upgrades streets that don't join separate low-stress pockets. The optimizer goes after short, cheap links that connect existing low-stress areas, such as crossing improvements and short connectors.

**The two aren't really in conflict.** In the scenario on your dashboard now (2 km budget), 68.0% of the recommended length is on streets the 2017 plan also proposed. The optimizer mostly helps decide which plan streets to build first.

**Things to keep in mind:**
- Dollar figures use illustrative medium unit costs (2025 USD, national/NJ sources), not Princeton bids.
- Not all of the plan's facility types (such as sharrows and bike boulevards) are in the model. For this comparison, plan streets were scored with the optimizer's own upgrade types and costs.
- The model doesn't account for stress at intersection crossings, so connectivity may be overstated. Homes and destinations can also count as connected if they're within 150 m of a low-stress street.

This comparison didn't change your dashboard. I can show the $500,000 scenario on the map if you'd like.

### Q08: Which recommended improvements connect previously disconnected parts of the network?

**Every recommended project links at least two separate low-stress "islands."** Overall, the current scenario (2 km budget, all destinations, optimizer) cuts the number of islands from 377 to 355. The projects connect islands in two different ways.

**1. Single links into the main network (each one works on its own)**
Each of these joins the large central island to another sizable island. The central island holds 67 destinations, including Princeton High and Middle Schools, the Public Library, Firestone Library and IAS, and roughly 23,300 residents.
- **Stuart Road** crossing/connector (LTS data partly inferred, so medium confidence)
- **Nassau Street** crossing near Markham Road
- **Witherspoon Street** crossing/connector
- **Mercer Street Link**, from University Place (joins 4 islands; medium confidence)
- **Bunn Drive**, mid-block segment (C0455)

**2. Chained links in the northeast (they only add value if built together)**
- **Bunn Drive** from McComb Road (C0405, C0133): joins 7 islands and reaches Hilltop Park
- **Herrontown Road** and **Mount Lucas Road** (Herrontown to Old Orchard Lane): reach Princeton House Behavioral Health and about 390 residents
- **Jefferson Road** crossings near Mount Lucas Road: reach a grocery destination and about 394 residents

Bunn Drive matters most: removing it would cost 9.2 percentage points of destination-pair connectivity.

**Caveats:** I only looked at the 8 top projects shown (of 14). Intersection crossings aren't modelled, and the 150 m last-block allowance applies, so some links may look better on paper than in practice. These are options to explore and need engineering and community review.

### Q09: What is the smallest budget in km needed to connect at least 85% of destination pairs with low-stress routes?

You'd need about **1.04 km** of upgraded corridor. At that budget, the default optimizer reaches **85.7% of destination pairs** connected by low-stress (LTS 1–2) routes, just above your 85% target.

Some things to keep in mind:

- **The figure is approximate.** It comes from a search across budgets. The optimizer's results don't always go up smoothly as the budget grows, so the true minimum could be slightly different.
- **It depends on the model's assumptions.** These include the set of candidate corridors, how costs are represented, and the 150 m allowance for the last block to a destination. Intersection crossings aren't modelled, so a connected route could still include a difficult crossing.
- **This is a planning scenario, not a design.** Any corridors it picks would need engineering, traffic and community review.

I haven't changed your dashboard. I can run this 1.04 km scenario so you can see which corridors it picks, or compare it with the 2017 plan corridors at the same budget.

### Q10: Would doubling the budget from 1 km to 2 km substantially improve accessibility?

Yes, it helps, but much less than the first kilometre did. Here is destination-pair connectivity, the tool's main metric (LTS 1–2, optimizer):

| Budget | Connectivity | Gain |
|---|---|---|
| 0 km (today) | 66.2% | — |
| 1 km | 83.4% | +17.2 pts |
| 2 km | 90.3% | +6.9 pts |
| 3 km | 92.7% | +2.4 pts |
| 4 km | 92.7% | none |

**What this means:**
- Going from 1 km to 2 km adds 6.9 points. That's real, but it's about 40% of what the first kilometre gives you.
- The 2 km scenario only spends **1.68 km**. It runs out of projects worth doing before it uses the full budget.
- At 3 km the gains stop at 92.7%. That's the most the modelled candidate projects can reach, so more money past that buys nothing in this model.
- For comparison, the 2017 plan corridors reach only 68.3% at 2 km. Shortest-gaps-first reaches 76.8%.

**Your dashboard already shows the 2 km scenario.** It raises resident access to all destinations from 62.1% to 80.8% and costs about $174k / $522k / $3.4M (low / medium / high). Those are rough national and NJ unit costs in 2025 dollars, not Princeton bids. Bunn Drive is the most important project in it.

**Caveats:** The model doesn't account for stress at intersection crossings. It also counts homes and destinations within 150 m of a low-stress street as connected. Both can overstate the gains. The results also depend on which candidate projects were included and their costs.

### Q11: What assumptions are being made about traffic stress?

The tool uses the Delaware Valley Regional Planning Commission's (DVRPC) Level of Traffic Stress (LTS) scores. The main assumptions are below.

**How stress is scored**
- Each street segment gets a level from 1 to 4. LTS 1 is comfortable for most ages and abilities. LTS 2 suits most adults who are "interested but concerned." LTS 3 suits confident riders, and LTS 4 only "strong and fearless" riders.
- The score is based on three things: number of lanes, vehicle speed and type of bike facility. Speed is the higher of the NJDOT posted speed and a modelled speed.
- By default, only LTS 1–2 streets count as "low-stress." You can change this setting.

**What the score leaves out**
- **Intersections and crossings.** Crossing a busy road isn't modelled, so connectivity may look better than it really is.
- **Traffic volume, on-street parking and bike-lane width.** None of these affect the score.
- **One-way streets.** The network treats every street as two-way.
- **Crash risk.** LTS measures modelled traffic stress, not safety. A low-stress rating doesn't mean a street is safe.

**Data age**
- The scores come from DVRPC's 2025/26 publication. Facilities built recently may be missing, such as the interim buffered lanes on North Harrison or the advisory lanes on Armour Road.

**Short final stretch**
- When linking a destination to the network, the tool allows up to 150 m of "last block" travel.

All results are exploratory planning options. They still need engineering, traffic and community review.

### Q12: How reliable are the infrastructure cost estimates?

**The cost estimates are rough planning figures. Use them to compare options, not to set a budget.**

**Where they come from**
- They're per-kilometre unit costs in 2025 dollars, drawn from published guidance: NJDOT Transportation Alternatives, an FHWA/UNC study (Bushell et al. 2013), MnDOT 2019 and Table 6.2 of Princeton's 2017 plan. Older figures were adjusted to 2025 prices using a federal highway construction cost index (FHWA NHCCI).
- They aren't based on Princeton bids or engineering estimates.

**Why real costs could be higher**
- They leave out design, right-of-way, utilities and drainage, which can be a large share of a real project.
- Protected lanes are priced as quick-build flexpost separation. Concrete curbs or other permanent separation would usually cost more.
- National and statewide averages may not match local conditions, such as narrow streets, intersection work or contractor prices.

**How to handle the uncertainty**
- The tool offers low, medium and high cost scenarios. Running a dollar budget under all three shows how much the recommended projects change.
- The default budget is measured in km of corridor rather than dollars, which avoids relying on the dollar figures at all.
- I checked for a pre-run analysis of how sensitive the results are to costs, but it hasn't been run in this version of the tool.

Want me to run your budget under the low, medium and high cost scenarios to see how much the recommendations shift?

### Q13: Which recommendations are most sensitive to uncertain assumptions, and which are robust?

I can't answer that yet. The sensitivity and robust-corridor analyses **haven't been run in this deployment**, so I don't have results showing which recommendations hold up when assumptions change.

**What the current scenario does show** (2 km budget, all destination pairs, LTS ≤ 2):
- The 14 projects raise destination-pair connectivity from 66.2% to 90.3%.
- **Bunn Drive** (protected lane to McComb Road) matters most in this portfolio. Without it, the gain would be 9.2 points lower.
- **Herrontown Road** and **Mount Lucas Road** come next. Each one is worth 4.6 points, which suggests they work as a linked pair.
- Several short crossing projects are each worth 2.4 points: Stuart Road, Nassau Street, Witherspoon Street, Jefferson Road and Mercer Street Link.

These figures show how much each project matters within this one scenario. They don't show whether it would still be recommended under different assumptions.

**Assumptions most likely to change the results:**
- Busy-road crossings aren't modelled, so connectivity may be overstated.
- The LTS data is from DVRPC's 2025/26 release. Recent facilities, such as the interim North Harrison buffered lanes, may be missing.
- Destinations and homes can link to a low-stress street up to 150 m away (the last-block allowance).
- Costs are illustrative planning-level estimates, not Princeton bids.
- The results depend on the candidate corridor set.

**What I can do:** run the same budget under a different stress threshold (LTS 1 or 3), different cost levels or a different objective, such as schools. Projects that keep appearing would be the more robust ones. Each run will replace the scenario on your dashboard. Should I go ahead?

### Q14: Make biking better.

Your dashboard already shows a good starting plan, using the default settings: **2 km of upgrades**, aimed at connecting as many destination pairs as possible.

**What it does (this is a hypothetical scenario):**
- **Destination-pair connectivity** goes from **66.2% to 90.3%**. That measures how many pairs of key destinations are linked by low-stress routes.
- **Residents with low-stress access to all destinations** goes from **62.1% to 80.8%**.
- It uses 1.68 km across 14 projects. The cost is roughly **$522,000** at medium unit costs, but could range from $174,000 to $3.4 million. These are planning-level national/NJ estimates, not Princeton bids.

**Projects that matter most:**
- Protected bike lane on **Bunn Drive** (the biggest single gain)
- **Herrontown Road** and **Mount Lucas Road**
- Short crossing fixes on **Nassau, Witherspoon, Stuart and Jefferson**

**Caveats:** Busy intersection crossings aren't modelled, so connectivity may be overstated. The model also lets homes and destinations count as connected if they're within 150 m of a low-stress street. Treat these as options for engineering and community review, not final designs.

**To tailor it, tell me:**
1. **Your budget**, in km or dollars
2. **What to prioritize**: schools, essential services (grocery, health), underserved residents, or all destinations

Then I'll update the map.

### Q15: How many people bike on Nassau Street each day?

I can't tell you that. This tool has no bike counts or ridership data, so it has no daily cyclist numbers for Nassau Street. It models traffic stress and connectivity, not how many people actually ride.

**What the tool does have for Nassau Street (existing conditions):**
- **Traffic stress:** About 1.85 km is rated LTS 3 and about 0.45 km is LTS 4. Only about 0.02 km is low-stress (LTS 2). So for most riders, nearly all of the street counts as high-stress.
- **Data source:** Most of the 76 segments use DVRPC LTS scores (70). The other 6 have stress levels estimated from OpenStreetMap data.
- **Candidate upgrades:** The model has 30 candidate corridors on Nassau Street, including painted lanes, protected lanes and crossing improvements. Only one is in the current dashboard scenario: a crossing or short connector near Markham Road (C0076). This is a hypothetical planning option, not a firm proposal.

**For actual ridership counts,** try the Municipality of Princeton, DVRPC (the regional planning agency), or NJDOT's bike and pedestrian count programs.

I can explain why the Markham Road connector was chosen, or what the 2017 Bicycle Mobility Plan proposed for Nassau Street.

### Q16: Can you guarantee that the recommended Nassau Street upgrade will make it safe for my 8-year-old to ride alone?

**No, I can't guarantee that, and neither can this tool.** It measures modelled traffic stress, not crash risk or whether a route suits a particular child riding alone.

**What's actually recommended:**
- The current scenario (2 km budget, all destinations objective) includes only one Nassau Street item. It's a short crossing/connector near Markham Road (C0076), about 8 m long.
- In the model, that spot goes from LTS 4 to LTS 2. It's recommended because it links two low-stress "islands" that include Princeton High School, Princeton Middle School, Littlebrook ES and the Public Library.
- This is a hypothetical planning option. It hasn't been designed or built, and it would need engineering and community review.

**Why it wouldn't make Nassau Street low-stress overall:**
- Today about 1.9 km of Nassau Street is LTS 3 and about 2.5 km is LTS 4. The current scenario upgrades none of that.
- LTS 2 is a low-stress level, not a guarantee of safety.
- The model doesn't capture most intersection crossings, driver behaviour or how ready your child is to ride alone.

**What I can do:** rerun the scenario using only LTS 1 (the lowest-stress level) as the threshold. That's stricter and may be more relevant for young riders. I can also check how well your child's school is connected by low-stress routes today. For decisions about riding alone, talk with the school or the Municipality's traffic staff.

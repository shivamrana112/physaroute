export function methodology() {
  return `
<header class="view-head"><h1>Methodology</h1>
<p class="lede">How the organism behaves, the equations that model it, what we changed, and where this sits in the literature.</p></header>
<article class="prose">
<h2>The organism</h2>
<p><i>Physarum polycephalum</i> is a single-celled slime mould whose plasmodium is a network of tubes. Cytoplasm shuttles back and forth through the tubes. Tubes that carry more flow thicken and tubes that carry little thin out and disappear. Given food sources, the plasmodium first spreads out to forage, then prunes itself to a network that balances length, transport distance and tolerance to damage. It finds shortest paths through mazes (Nakagaki et al., 2000) and, with oat flakes placed at the positions of cities around Tokyo, it grows networks comparable to the Tokyo rail system (Tero et al., 2010).</p>
<p>Three further behaviours matter for this project:</p>
<ul>
<li>The plasmodium avoids light and salt, so the environment shapes where tubes grow.</li>
<li>The diameter pattern of its tubes keeps an imprint of past stimuli (Kramar &amp; Alim, 2021), so it does not start from scratch after a disturbance.</li>
<li>When a tube is cut, flow re-routes through surviving tubes, and thin tubes nearby can regrow.</li>
</ul>

<h2>Baseline A: the original SlimeMould repository</h2>
<p>The MoeBuTa/SlimeMould code is a lattice cellular automaton. Each slime cell holds a pheromone value. It moves one cell per step toward the food chosen as the current target and spawns copies into neighbouring cells while its pheromone exceeds a threshold. When the mould reaches a food, that food is joined to the nearest food already reached.</p>
<p>Its network is therefore a greedy nearest-reached-food tree in Euclidean space. The code defines no tube conductance, flow, reinforcement or pruning step, and <code>remove_slime_cell</code> is never called.</p>
<p>We run this code unmodified, imported from the cloned repository, on the same terminals of each Indian city on a 1/1000-degree lattice. We then route each of its food-to-food links along the shortest road path so it can be scored on the road graph. In the earlier Nanjing study every run stopped gaining foods well before its step limit, so experiment runs end once 200 consecutive steps add no new food (the live view can run on indefinitely).</p>

<h2>Baseline B: the Tero 2010 flow-conductance model</h2>
<p>Tubes are road links <i>e</i> = (<i>i</i>, <i>j</i>) with length <i>L<sub>e</sub></i> and conductance <i>D<sub>e</sub></i>. Each step, a source and a sink are drawn at random from the terminals. The model then solves Kirchhoff's law for the node pressures <i>p</i>:</p>
<div class="eq"><math display="block"><mrow><munder><mo>∑</mo><mi>j</mi></munder><mfrac><msub><mi>D</mi><mi>ij</mi></msub><msub><mi>L</mi><mi>ij</mi></msub></mfrac><mo>(</mo><msub><mi>p</mi><mi>i</mi></msub><mo>−</mo><msub><mi>p</mi><mi>j</mi></msub><mo>)</mo><mo>=</mo><msub><mi>b</mi><mi>i</mi></msub><mo>,</mo><mspace width="1em"/><msub><mi>b</mi><mi>source</mi></msub><mo>=</mo><msub><mi>I</mi><mn>0</mn></msub><mo>,</mo><mspace width="0.5em"/><msub><mi>b</mi><mi>sink</mi></msub><mo>=</mo><mo>−</mo><msub><mi>I</mi><mn>0</mn></msub></mrow></math></div>
<p>The flux through each tube drives its conductance:</p>
<div class="eq"><math display="block"><mrow><msub><mi>Q</mi><mi>ij</mi></msub><mo>=</mo><mfrac><msub><mi>D</mi><mi>ij</mi></msub><msub><mi>L</mi><mi>ij</mi></msub></mfrac><mo>(</mo><msub><mi>p</mi><mi>i</mi></msub><mo>−</mo><msub><mi>p</mi><mi>j</mi></msub><mo>)</mo><mo>,</mo><mspace width="1.5em"/><mfrac><mrow><mi>d</mi><msub><mi>D</mi><mi>ij</mi></msub></mrow><mrow><mi>d</mi><mi>t</mi></mrow></mfrac><mo>=</mo><mfrac><msup><mrow><mo>|</mo><msub><mi>Q</mi><mi>ij</mi></msub><mo>|</mo></mrow><mi>μ</mi></msup><mrow><mn>1</mn><mo>+</mo><msup><mrow><mo>|</mo><msub><mi>Q</mi><mi>ij</mi></msub><mo>|</mo></mrow><mi>μ</mi></msup></mrow></mfrac><mo>−</mo><mi>γ</mi><msub><mi>D</mi><mi>ij</mi></msub></mrow></math></div>
<p>We integrate this with forward Euler, step Δ<i>t</i> = 0.05, for 1,200 iterations from <i>D</i> = 1, using μ = 1.8, I₀ = 2 and γ = 1 (μ and I₀ are values Tero et al. report). Each step solves the Laplacian system by sparse LU factorisation, with a 10⁻⁹ diagonal shift so the matrix stays invertible when flooding splits the graph. With μ &gt; 1 the model selects a single path between two terminals, which our unit tests check; with μ = 1 and this saturating <i>f</i> it keeps parallel routes.</p>
<p><b>Reading out a network.</b> A road link belongs to the network when <i>D</i> &gt; 0.01. With a few hundred terminals and one random pair per step, a peripheral terminal is sampled rarely, so its tube can sit below the threshold although it still carries flow when its turn comes. Thresholding alone left most variants with 40–60% of terminal pairs connected in our calibration runs. Every Physarum variant therefore uses the same readout: keep the tubes above threshold, then reattach each cut-off terminal along its minimum-resistance path (weight <i>L′</i>/<i>D</i>) through tubes that still exist (<i>D</i> ≥ 10⁻⁴). Tubes that have decayed to the numerical floor do not count, so a terminal the organism has abandoned stays disconnected. Dangling branches that end away from a terminal are then pruned. The dynamic experiment also reports the threshold-only "thick tube" service.</p>

<h2>Proposed: HARP (hazard-aware resilient Physarum)</h2>
<p>HARP keeps the Tero dynamics and adds four mechanisms, each tied to a behaviour of the organism and each removed one at a time in the ablation study.</p>
<ol>
<li><b>Hazard aversion (photo-avoidance analogue).</b> Tubes see an effective length that grows with flood exposure, so low-lying roads cost more to keep, much as the plasmodium avoids light:
<div class="eq"><math display="block"><mrow><msubsup><mi>L</mi><mi>e</mi><mo>′</mo></msubsup><mo>=</mo><msub><mi>L</mi><mi>e</mi></msub><mo>(</mo><mn>1</mn><mo>+</mo><mi>α</mi><msub><mi>h</mi><mi>e</mi></msub><mo>)</mo><mo>,</mo><mspace width="1em"/><msub><mi>h</mi><mi>e</mi></msub><mo>=</mo><mtext>clip</mtext><mo>(</mo><mfrac><mrow><msub><mi>W</mi><mi>hi</mi></msub><mo>−</mo><msub><mi>w</mi><mi>e</mi></msub></mrow><mrow><msub><mi>W</mi><mi>hi</mi></msub><mo>−</mo><msub><mi>W</mi><mi>lo</mi></msub></mrow></mfrac><mo>,</mo><mn>0</mn><mo>,</mo><mn>1</mn><mo>)</mo></mrow></math></div>
Here <i>w<sub>e</sub></i> is the water level at which link <i>e</i> first floods. <i>W<sub>lo</sub></i> and <i>W<sub>hi</sub></i> are the 5th and 50th percentiles of <i>w<sub>e</sub></i> across all road links. The default is α = 3.</li>
<li><b>Demand-to-hospital flow (food-quality weighting).</b> Instead of random terminal pairs, sources are metro stations drawn in proportion to how many lines serve them. Sinks are all hospitals, sharing the outflow by a gravity rule: <math><mrow><msub><mi>s</mi><mi>h</mi></msub><mo>∝</mo><msub><mi>c</mi><mi>h</mi></msub><msup><mi>e</mi><mrow><mo>−</mo><msub><mi>d</mi><mi>sh</mi></msub><mo>/</mo><mi>λ</mi></mrow></msup></mrow></math>, with capacity <i>c<sub>h</sub></i> taken from OSM bed counts where tagged (otherwise equal) and λ = 6 km. With probability 0.2 a hospital-to-hospital transfer pattern is drawn instead, which keeps hospitals linked to each other.</li>
<li><b>Multi-pattern averaging.</b> Each step draws <i>k</i> = 4 flow patterns and applies the mean of <i>f</i>(|<i>Q</i>|) across them. This is a Monte-Carlo estimate of the expected update over the source distribution. A single factorisation serves all <i>k</i> right-hand sides, so the extra cost is small.</li>
<li><b>Memory with local re-growth.</b> When roads flood they are removed and their conductance is set to zero, but every surviving tube keeps its conductance (warm start, the analogue of tube-diameter memory). Surviving road links within 3 km of the damage are raised once to at least <i>D</i> = 0.005, the analogue of thin exploratory tubes sprouting near a wound. This is deliberately below the 0.01 network threshold, so a kicked tube only counts as part of the network once re-routed flow has thickened it. From then on they follow the normal dynamics, so they persist only if the re-routed flow uses them. The comparison strategies are plain continuation (Tero) and a cold restart that resets all surviving tubes to <i>D</i> = 1.</li>
</ol>

<h2>Study areas and data</h2>
<p>Five Indian metro cities with recent, well-documented urban floods: Delhi (Yamuna, record 208.66 m at the Old Railway Bridge on 13 July 2023), Mumbai (944 mm of rain at Santacruz on 26 July 2005), Bengaluru (lake overflows along the Outer Ring Road, September 2022), Hyderabad (Musi floods, October 2020) and Chennai (Adyar floods, December 2015). Each study area is a box of about 25–45 km around the metro-served core.</p>
<ul>
<li><b>Roads:</b> OpenStreetMap motorway to secondary, split at junctions, largest connected component, degree-2 nodes contracted.</li>
<li><b>Demand:</b> metro, light-rail and monorail station nodes from OpenStreetMap, merged within 250 m, weighted by the number of lines whose stops lie within 300 m.</li>
<li><b>Hospitals:</b> OpenStreetMap <code>amenity=hospital</code> records filtered to likely major hospitals (mapped as a campus polygon, ≥ 50 beds, or <code>emergency=yes</code>) and merged within 800 m. Indian OSM has many small clinics tagged as hospitals; without this filter several cities would have 300–1,000 sinks.</li>
<li><b>Elevation:</b> void-filled SRTM 90 m via the OpenTopoData API, on a 64 × 64 grid (roughly 450–700 m spacing). Sea cells read 0 m.</li>
</ul>

<h2>Flood model</h2>
<p>A priority-flood pass (Barnes et al., 2014) starts from the lowest 2% of DEM cells: the Yamuna floodplain in Delhi, the sea and creeks in Mumbai and Chennai, the Musi valley in Hyderabad and the valley floors in Bengaluru. For every cell it computes the lowest water level at which the cell joins that low ground through a connected path. This is a connected bathtub model: an isolated hollow is not flooded until water can reach it.</p>
<p>A road link floods at the lowest such level along its geometry. Like every bathtub model, this one ignores levees, drainage, rainfall intensity, flow dynamics and timing, and the grid is coarse. In Mumbai, Bengaluru, Hyderabad and Chennai the real floods were largely rain-driven, so the model ranks roads by how low and how hydraulically connected they are rather than reproducing any event. The flood levels are therefore stress-test scenarios rather than forecasts.</p>

<h2>Metrics</h2>
<p>We score every network <i>S</i> on the road graph after pruning:</p>
<ul>
<li><b>TL</b> is the total length.</li>
<li><b>Access stretch</b> is the demand-weighted mean network distance from each station to its nearest hospital, divided by the same quantity on the full road graph.</li>
<li><b>Pair stretch</b> is the mean distance over all terminal pairs, likewise normalised.</li>
<li><b>Fault tolerance</b> is the share of network length that is not a bridge. Following Tero et al. (2010), it reflects the chance that one random cut leaves every terminal connected.</li>
<li><b>Exposure</b> is the length-weighted mean hazard.</li>
<li><b>Resilience index</b> averages, over 24 water levels, the share of demand still reaching a hospital through <i>S</i>. It is taken relative to the full road graph under the same flood.</li>
</ul>
<p>The dynamic experiment raises the water in five stages. Physarum models first grow for 1,200 iterations, then adapt for 200 iterations after each stage, and we record service every 8 iterations.</p>

<h2>Conventional baselines</h2>
<ul>
<li>Steiner tree on the road graph, using the Mehlhorn 2-approximation (minimum length).</li>
<li>The same tree with hazard-weighted lengths.</li>
<li>The Steiner tree augmented with alternative shortest paths until no bridge can be removed (a 2-edge-connectivity heuristic).</li>
<li>The minimum spanning tree of the terminals' metric closure.</li>
<li>The union of Dijkstra shortest paths from each station to its nearest hospital.</li>
<li>The union of all-pairs Dijkstra shortest paths (maximum redundancy).</li>
<li>For the dynamic test only, a Steiner tree re-solved from scratch after every flood stage. This is an oracle with full knowledge of which roads have flooded.</li>
</ul>

<h2>Architecture</h2>
<div class="arch">
<div><b>Data pipeline</b>City registry, Overpass and elevation fetchers with caching and retries, graph construction, OSM metro and hospital extraction, terminal snapping, priority-flood hazard</div>
<div><b>Models</b>Unmodified original CA adapter, Physarum solver (Tero and HARP share one engine), conventional baselines</div>
<div><b>Evaluation</b>Metrics, flood stress curves, dynamic recovery traces, Wilcoxon tests, figure and table generation</div>
<div><b>Service</b>FastAPI with a city parameter on every endpoint, live simulation sessions, batch jobs, per-city hash-keyed run store, CSV, JSON and GeoJSON export; canvas and SVG front end with a city switcher</div>
</div>

<h2>Research gap and contribution</h2>
<p>Physarum models have been used for risk-aware evacuation routes in Tokyo (Nagi et al., 2020), for emergency relief networks under uncertainty (Kropat &amp; Meyer-Nieberg, 2014), and for highway and supply-chain design (Zhang et al., 2015; 2017). Living slime mould has also been grown on maps with flooded regions (Adamatzky et al., 2013). Dynamic Physarum solvers reuse earlier state, but only for single-source shortest paths.</p>
<p>Within our search of web and arXiv sources, which was not a systematic database review, we found no work that combines all of the following:</p>
<ul>
<li>a Tero-type conductance model on real urban road graphs of several Indian cities;</li>
<li>flood-exposure-weighted tube costs derived from elevation;</li>
<li>progressive flood failures with warm-start recovery from retained conductance;</li>
<li>benchmarking against the original agent model and against Steiner, MST and Dijkstra baselines, with tests pooled across cities.</li>
</ul>
<p>Earlier slime-mould studies of national motorway networks (Adamatzky et al., 2013) and the Wuhan hospital "life channel" study (Tan et al., 2023) are the closest relatives; the first is about inter-city motorways and the second uses a living mould on a map without a flood model.</p>
<p>The individual ingredients exist separately, and our contribution is their integration, evaluation and ablation. We do not claim a new optimisation algorithm in the theoretical sense.</p>

<h2>Limitations</h2>
<ul>
<li>The road graph includes only secondary roads and above, and it treats one-way streets as two-way.</li>
<li>Demand is proxied by metro stations weighted by the number of lines serving them, not by population. Many Indian trips use buses and suburban rail (Mumbai's suburban railway is not counted as metro here).</li>
<li>Hospital capacity comes from very incomplete OSM bed tags, so most hospitals get equal weight, and the major-hospital filter depends on how well each city is mapped.</li>
<li>The flood model is a coarse connected bathtub on a 90 m DEM and does not model rainfall, drains or tides.</li>
<li>HARP's parameters were fixed on an earlier calibration city (Nanjing) and are not retuned per Indian city; the sensitivity study is run on Delhi only.</li>
</ul>

<h2>References</h2>
<ol class="refs">
<li>Nakagaki, T., Yamada, H., Tóth, Á. (2000). Maze-solving by an amoeboid organism. <i>Nature</i> 407, 470. doi:10.1038/35035159</li>
<li>Tero, A., Kobayashi, R., Nakagaki, T. (2007). A mathematical model for adaptive transport network in path finding by true slime mold. <i>J. Theor. Biol.</i> 244, 553–564. doi:10.1016/j.jtbi.2006.07.015</li>
<li>Tero, A. et al. (2010). Rules for biologically inspired adaptive network design. <i>Science</i> 327, 439–442. doi:10.1126/science.1177894</li>
<li>Jones, J. (2010). Characteristics of pattern formation and evolution in approximations of Physarum transport networks. <i>Artificial Life</i> 16(2), 127–153. doi:10.1162/artl.2010.16.2.16202</li>
<li>Bonifaci, V., Mehlhorn, K., Varma, G. (2012). Physarum can compute shortest paths. <i>J. Theor. Biol.</i> 309, 121–133. doi:10.1016/j.jtbi.2012.06.017</li>
<li>Adamatzky, A. (2010). <i>Physarum Machines: Computers from Slime Mould</i>. World Scientific. doi:10.1142/7968</li>
<li>Adamatzky, A. et al. (2013). Are motorways rational from slime mould's point of view? <i>Int. J. Parallel, Emergent and Distributed Systems</i> 28(3), 230–248. doi:10.1080/17445760.2012.685884</li>
<li>Kramar, M., Alim, K. (2021). Encoding memory in tube diameter hierarchy of living flow network. <i>PNAS</i> 118(10), e2007815118. doi:10.1073/pnas.2007815118</li>
<li>Reid, C. R., Latty, T., Dussutour, A., Beekman, M. (2012). Slime mold uses an externalized spatial "memory" to navigate in complex environments. <i>PNAS</i> 109(43), 17490–17494. doi:10.1073/pnas.1215037109</li>
<li>Liu, L. et al. (2015). Physarum optimization: a biology-inspired algorithm for the Steiner tree problem in networks. <i>IEEE Trans. Computers</i> 64(3), 818–832. doi:10.1109/TC.2013.229</li>
<li>Nagi, Y., Abe, S., Yamamoto, K. (2020). Method for deriving evacuation routes considering disaster risk. <i>J. Information Processing</i> 28, 1065–1072. doi:10.2197/ipsjjip.28.1065</li>
<li>Kropat, E., Meyer-Nieberg, S. (2014). Slime mold inspired evolving networks under uncertainty (SLIMO). <i>Proc. HICSS 2014</i>, 1153–1161.</li>
<li>Zhang, X. et al. (2015). A biologically inspired network design model. <i>Sci. Rep.</i> 5, 10794. doi:10.1038/srep10794</li>
<li>Zhang, X. et al. (2017). Physarum solver: a bio-inspired method for sustainable supply chain network design problem. <i>Ann. Oper. Res.</i> 254, 533–552. doi:10.1007/s10479-017-2410-x</li>
<li>Tan, G. et al. (2023). Biomimetic method of emergency life channel urban planning in Wuhan using slime mold networks. <i>Heliyon</i> 9, e17042. doi:10.1016/j.heliyon.2023.e17042</li>
<li>Barnes, R., Lehman, C., Mulla, D. (2014). Priority-flood: an optimal depression-filling and watershed-labeling algorithm for digital elevation models. <i>Computers &amp; Geosciences</i> 62, 117–127. doi:10.1016/j.cageo.2013.04.024</li>
<li>Kasmalkar, I. et al. (2024). Flow-tub model: a modified bathtub flood model with hydraulic connectivity and path-based attenuation. <i>MethodsX</i> 12, 102524. doi:10.1016/j.mex.2023.102524</li>
<li>Mehlhorn, K. (1988). A faster approximation algorithm for the Steiner problem in graphs. <i>Inf. Process. Lett.</i> 27(3), 125–128. doi:10.1016/0020-0190(88)90066-X</li>
<li>Zhang, W. (2022). SlimeMould (CITS4403 project), GitHub repository MoeBuTa/SlimeMould. Baseline cellular automaton.</li>
<li>OpenStreetMap contributors. Road, hospital and metro data via the Overpass API, ODbL.</li>
<li>NASA/USGS Shuttle Radar Topography Mission (SRTM) 90 m elevation, public domain, via the OpenTopoData API.</li>
</ol>
</article>`;
}

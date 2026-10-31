# # # """
# # # Column 6: HISTOGRAM - Beginner-Friendly Educational Version

# # # Explains everything from scratch for someone with NO domain knowledge:
# # # - What is stress? What is a cycle?
# # # - Why does this matter for cracks?
# # # - What does the data look like?
# # # - How do we process it?
# # # """

# # # from typing import Dict, Any, Tuple
# # # from .layout import (
# # #     INPUT_COL6_X, INPUT_COL_WIDTH_NEW, INPUT_CONTENT_Y,
# # #     GAP, CORNER_R, CONN_R, ARROW_H, PAD, PAD_SM,
# # #     HEADER_HEIGHT, Bounds, DiamondBounds,
# # # )
# # # from .flow import (
# # #     Layers,
# # #     line_v, line_h, arrow_down, corner_dr, corner_dl,
# # #     AMBER, CYAN, BLUE, GREEN, GRAY, RED, PURPLE,
# # # )


# # # def add_dot(layers: Layers, x: int, y: int, color: str):
# # #     layers.dots.append(f'<circle cx="{x}" cy="{y}" r="{CONN_R}" fill="{color}"/>')

# # # def conn_arrow(layers: Layers, x: int, y1: int, y2: int, color: str):
# # #     add_dot(layers, x, y1, color)
# # #     layers.add_conn('\n'.join([
# # #         line_v(x, y1 + CONN_R, y2 - ARROW_H, color),
# # #         arrow_down(x, y2, color),
# # #     ]), True)


# # # def render_what_is_stress_cycle(cx: int, y: int, w: int, h: int, color: str) -> Tuple[str, Bounds]:
# # #     """Explains stress and cycles with simple visual."""
# # #     x = cx - w // 2
# # #     b = Bounds(x, y, w, h)
    
# # #     svg = f'''<g transform="translate({x},{y})">
# # # <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

# # # <!-- Header -->
# # # <rect width="{w}" height="18" rx="8" fill="{color}"/>
# # # <rect y="12" width="{w}" height="6" fill="{color}"/>
# # # <text x="{w//2}" y="13" fill="white" font-size="7" text-anchor="middle" font-weight="600">What happens to the riser?</text>

# # # <!-- Pipe being bent back and forth -->
# # # <g transform="translate(12, 28)">
# # # <!-- Straight pipe -->
# # # <rect x="0" y="8" width="40" height="8" rx="2" fill="#94a3b8"/>
# # # <text x="20" y="28" fill="#64748b" font-size="5" text-anchor="middle">pipe at rest</text>

# # # <!-- Arrow -->
# # # <text x="48" y="14" fill="{color}" font-size="8">-></text>

# # # <!-- Bent pipe up -->
# # # <path d="M 58 16 Q 78 4, 98 16" stroke="#94a3b8" stroke-width="8" fill="none" stroke-linecap="round"/>
# # # <text x="78" y="28" fill="#64748b" font-size="5" text-anchor="middle">bent by wave</text>

# # # <!-- Arrow -->
# # # <text x="106" y="14" fill="{color}" font-size="8">-></text>

# # # <!-- Bent pipe down -->
# # # <path d="M 116 8 Q 136 20, 156 8" stroke="#94a3b8" stroke-width="8" fill="none" stroke-linecap="round"/>
# # # <text x="136" y="28" fill="#64748b" font-size="5" text-anchor="middle">bent other way</text>
# # # </g>

# # # <!-- Explanation -->
# # # <rect x="8" y="62" width="{w-16}" height="44" rx="4" fill="#fef3c7"/>
# # # <text x="14" y="74" fill="#92400e" font-size="6" font-weight="700">σ (sigma) = Stress</text>
# # # <text x="14" y="84" fill="#78350f" font-size="5.5">How hard the pipe is being bent</text>
# # # <text x="14" y="94" fill="#78350f" font-size="5.5">Measured in MPa (force per area)</text>
# # # <text x="14" y="104" fill="#78350f" font-size="5.5">Higher σ = more strain on the metal</text>

# # # <rect x="8" y="110" width="{w-16}" height="36" rx="4" fill="#dbeafe"/>
# # # <text x="14" y="122" fill="#1e40af" font-size="6" font-weight="700">N = Number of cycles</text>
# # # <text x="14" y="132" fill="#1e3a8a" font-size="5.5">How many times this bending happens</text>
# # # <text x="14" y="142" fill="#1e3a8a" font-size="5.5">per year (could be millions!)</text>

# # # </g>'''
# # #     return svg, b


# # # def render_why_matters(cx: int, y: int, w: int, h: int, color: str) -> Tuple[str, Bounds]:
# # #     """Explains why repeated cycles cause crack growth."""
# # #     x = cx - w // 2
# # #     b = Bounds(x, y, w, h)
    
# # #     svg = f'''<g transform="translate({x},{y})">
# # # <rect width="{w}" height="{h}" rx="8" fill="#fef2f2" stroke="{RED}" stroke-width="1.5"/>

# # # <text x="{w//2}" y="14" fill="{RED}" font-size="7" text-anchor="middle" font-weight="700">Why does this matter?</text>

# # # <!-- Crack growing visualization -->
# # # <g transform="translate(12, 22)">
# # # <!-- Small crack -->
# # # <rect x="0" y="0" width="35" height="18" rx="2" fill="#d1d5db"/>
# # # <path d="M 17 0 L 17 6" stroke="{RED}" stroke-width="1.5"/>
# # # <text x="17" y="28" fill="#64748b" font-size="4" text-anchor="middle">small crack</text>

# # # <!-- Arrow with cycles -->
# # # <text x="44" y="10" fill="{color}" font-size="6">1000×</text>
# # # <text x="52" y="18" fill="{color}" font-size="6">-></text>

# # # <!-- Medium crack -->
# # # <rect x="70" y="0" width="35" height="18" rx="2" fill="#d1d5db"/>
# # # <path d="M 87 0 L 87 9" stroke="{RED}" stroke-width="1.5"/>
# # # <text x="87" y="28" fill="#64748b" font-size="4" text-anchor="middle">bigger</text>

# # # <!-- Arrow -->
# # # <text x="114" y="10" fill="{color}" font-size="6">1000×</text>
# # # <text x="122" y="18" fill="{color}" font-size="6">-></text>

# # # <!-- Large crack -->
# # # <rect x="140" y="0" width="35" height="18" rx="2" fill="#d1d5db"/>
# # # <path d="M 157 0 L 157 14" stroke="{RED}" stroke-width="2"/>
# # # <text x="157" y="28" fill="{RED}" font-size="4" text-anchor="middle" font-weight="600">failure!</text>
# # # </g>

# # # <text x="12" y="62" fill="#7f1d1d" font-size="5.5">Each bend cycle grows the crack a tiny bit</text>
# # # <text x="12" y="72" fill="#7f1d1d" font-size="5.5">Higher stress (σ) = faster crack growth</text>
# # # <text x="12" y="82" fill="#7f1d1d" font-size="5.5">More cycles (N) = more total growth</text>

# # # </g>'''
# # #     return svg, b


# # # def render_data_sources(cx: int, y: int, w: int, h: int, color: str) -> Tuple[str, Bounds]:
# # #     """Shows where loading data comes from."""
# # #     x = cx - w // 2
# # #     b = Bounds(x, y, w, h)
    
# # #     svg = f'''<g transform="translate({x},{y})">
# # # <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

# # # <text x="{w//2}" y="14" fill="{color}" font-size="7" text-anchor="middle" font-weight="700">Two sources of loading data</text>

# # # <!-- VIV -->
# # # <rect x="8" y="22" width="78" height="50" rx="4" fill="{CYAN}10" stroke="{CYAN}"/>
# # # <text x="47" y="34" fill="{CYAN}" font-size="6" text-anchor="middle" font-weight="700">VIV</text>
# # # <text x="47" y="44" fill="#64748b" font-size="4.5" text-anchor="middle">Ocean currents make</text>
# # # <text x="47" y="52" fill="#64748b" font-size="4.5" text-anchor="middle">pipe vibrate</text>
# # # <text x="47" y="62" fill="{CYAN}" font-size="4.5" text-anchor="middle">High frequency</text>
# # # <text x="47" y="70" fill="{CYAN}" font-size="4.5" text-anchor="middle">Low stress</text>

# # # <!-- WM -->
# # # <rect x="92" y="22" width="78" height="50" rx="4" fill="{BLUE}10" stroke="{BLUE}"/>
# # # <text x="131" y="34" fill="{BLUE}" font-size="6" text-anchor="middle" font-weight="700">Wave Motion</text>
# # # <text x="131" y="44" fill="#64748b" font-size="4.5" text-anchor="middle">Surface waves bend</text>
# # # <text x="131" y="52" fill="#64748b" font-size="4.5" text-anchor="middle">the riser</text>
# # # <text x="131" y="62" fill="{BLUE}" font-size="4.5" text-anchor="middle">Low frequency</text>
# # # <text x="131" y="70" fill="{BLUE}" font-size="4.5" text-anchor="middle">High stress</text>

# # # <!-- Combined -->
# # # <text x="{w//2}" y="86" fill="#64748b" font-size="5" text-anchor="middle">Both are combined for analysis</text>

# # # </g>'''
# # #     return svg, b


# # # def render_raw_data_format(cx: int, y: int, w: int, h: int, color: str) -> Tuple[str, Bounds]:
# # #     """Shows what the raw CSV data looks like."""
# # #     x = cx - w // 2
# # #     b = Bounds(x, y, w, h)
    
# # #     svg = f'''<g transform="translate({x},{y})">
# # # <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

# # # <text x="{w//2}" y="14" fill="{color}" font-size="7" text-anchor="middle" font-weight="700">Raw data format (CSV file)</text>

# # # <!-- Example table -->
# # # <rect x="20" y="22" width="{w-40}" height="58" rx="4" fill="#f8fafc" stroke="#e2e8f0"/>

# # # <!-- Headers -->
# # # <text x="50" y="36" fill="{color}" font-size="6" font-weight="700">σ (MPa)</text>
# # # <text x="115" y="36" fill="{color}" font-size="6" font-weight="700">N</text>
# # # <line x1="20" y1="40" x2="{w-20}" y2="40" stroke="#e2e8f0"/>

# # # <!-- Data rows -->
# # # <text x="50" y="52" fill="#374151" font-size="6" text-anchor="middle">50</text>
# # # <text x="115" y="52" fill="#374151" font-size="6" text-anchor="middle">1,200,000</text>

# # # <text x="50" y="64" fill="#374151" font-size="6" text-anchor="middle">150</text>
# # # <text x="115" y="64" fill="#374151" font-size="6" text-anchor="middle">45,000</text>

# # # <text x="50" y="76" fill="#374151" font-size="6" text-anchor="middle">280</text>
# # # <text x="115" y="76" fill="#374151" font-size="6" text-anchor="middle">890</text>

# # # <!-- Annotations -->
# # # <path d="M 30 52 L 20 52 L 20 76 L 30 76" stroke="{color}" stroke-width="1" fill="none"/>
# # # <text x="8" y="66" fill="{color}" font-size="4" text-anchor="middle" transform="rotate(-90, 8, 66)">stress levels</text>

# # # <path d="M 135 52 L 145 52 L 145 76 L 135 76" stroke="{color}" stroke-width="1" fill="none"/>
# # # <text x="157" y="66" fill="{color}" font-size="4" text-anchor="middle" transform="rotate(90, 157, 66)">cycles/year</text>

# # # <!-- Insight callout -->
# # # <rect x="10" y="86" width="{w-20}" height="28" rx="4" fill="#ecfdf5" stroke="#10b981"/>
# # # <text x="16" y="98" fill="#065f46" font-size="5" font-weight="600">💡 Notice: Low stress happens millions of times</text>
# # # <text x="16" y="108" fill="#047857" font-size="5">High stress only happens hundreds of times</text>

# # # </g>'''
# # #     return svg, b


# # # def render_binning_explanation(cx: int, y: int, w: int, h: int, color: str) -> Tuple[str, Bounds]:
# # #     """Explains binning with visual example."""
# # #     x = cx - w // 2
# # #     b = Bounds(x, y, w, h)
    
# # #     svg = f'''<g transform="translate({x},{y})">
# # # <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

# # # <text x="{w//2}" y="14" fill="{color}" font-size="7" text-anchor="middle" font-weight="700">Organizing into "bins"</text>

# # # <!-- Why bins? -->
# # # <text x="10" y="28" fill="#64748b" font-size="5">Raw data has many different σ values (52, 53, 54...)</text>
# # # <text x="10" y="38" fill="#64748b" font-size="5">We group similar values together for easier calculation</text>

# # # <!-- Visual: stress range divided into bins -->
# # # <g transform="translate(10, 46)">
# # # <!-- Axis -->
# # # <line x1="0" y1="30" x2="158" y2="30" stroke="#94a3b8" stroke-width="1"/>
# # # <text x="0" y="42" fill="#64748b" font-size="4">0</text>
# # # <text x="75" y="42" fill="#64748b" font-size="4">150</text>
# # # <text x="150" y="42" fill="#64748b" font-size="4">300 MPa</text>

# # # <!-- Bins with bars -->
# # # <rect x="2" y="6" width="30" height="24" rx="2" fill="{color}" opacity="0.8"/>
# # # <rect x="34" y="12" width="30" height="18" rx="2" fill="{color}" opacity="0.6"/>
# # # <rect x="66" y="18" width="30" height="12" rx="2" fill="{color}" opacity="0.45"/>
# # # <rect x="98" y="22" width="30" height="8" rx="2" fill="{color}" opacity="0.3"/>
# # # <rect x="130" y="26" width="28" height="4" rx="2" fill="{color}" opacity="0.2"/>

# # # <!-- Bin labels -->
# # # <text x="17" y="4" fill="{color}" font-size="4" text-anchor="middle">bin 1</text>
# # # <text x="49" y="10" fill="{color}" font-size="4" text-anchor="middle">bin 2</text>
# # # <text x="145" y="24" fill="{color}" font-size="4" text-anchor="middle">bin n</text>
# # # </g>

# # # <!-- Explanation -->
# # # <text x="10" y="100" fill="#374151" font-size="5.5">Each bin covers a stress range (e.g., 0-50 MPa)</text>
# # # <text x="10" y="112" fill="#374151" font-size="5.5">Bar height = total cycles in that range</text>
# # # <text x="10" y="124" fill="#374151" font-size="5.5">Tall bars on left = many low-stress cycles</text>
# # # <text x="10" y="136" fill="#374151" font-size="5.5">Short bars on right = few high-stress cycles</text>

# # # </g>'''
# # #     return svg, b


# # # def render_how_used(cx: int, y: int, w: int, h: int, color: str, 
# # #                     cycles: float, n_bins: int, max_stress: float) -> Tuple[str, Bounds]:
# # #     """Shows how the histogram feeds into crack growth."""
# # #     x = cx - w // 2
# # #     b = Bounds(x, y, w, h)
    
# # #     cycles_str = f"{cycles:.1e}" if cycles > 0 else "-"
    
# # #     svg = f'''<g transform="translate({x},{y})">
# # # <rect width="{w}" height="{h}" rx="8" fill="{color}10" stroke="{color}" stroke-width="2"/>

# # # <text x="{w//2}" y="14" fill="{color}" font-size="7" text-anchor="middle" font-weight="700">How is this used for crack growth?</text>

# # # <!-- Process flow -->
# # # <g transform="translate(10, 24)">

# # # <!-- Step 1: Take each bin -->
# # # <rect x="0" y="0" width="50" height="24" rx="3" fill="white" stroke="{color}"/>
# # # <text x="25" y="10" fill="{color}" font-size="5" text-anchor="middle" font-weight="600">Each bin</text>
# # # <text x="25" y="18" fill="#64748b" font-size="4" text-anchor="middle">σ=100, N=50k</text>

# # # <text x="56" y="14" fill="{color}" font-size="8">-></text>

# # # <!-- Step 2: Calculate ΔK -->
# # # <rect x="66" y="0" width="50" height="24" rx="3" fill="white" stroke="{color}"/>
# # # <text x="91" y="10" fill="{color}" font-size="5" text-anchor="middle" font-weight="600">Get ΔK</text>
# # # <text x="91" y="18" fill="#64748b" font-size="4" text-anchor="middle">stress intensity</text>

# # # <text x="122" y="14" fill="{color}" font-size="8">-></text>

# # # <!-- Step 3: Crack growth -->
# # # <rect x="132" y="0" width="50" height="24" rx="3" fill="{GREEN}20" stroke="{GREEN}"/>
# # # <text x="157" y="10" fill="{GREEN}" font-size="5" text-anchor="middle" font-weight="600">Δa</text>
# # # <text x="157" y="18" fill="#64748b" font-size="4" text-anchor="middle">crack grows</text>

# # # </g>

# # # <!-- Explanation -->
# # # <text x="10" y="62" fill="#374151" font-size="5">For each of the {n_bins} bins:</text>
# # # <text x="14" y="74" fill="#374151" font-size="5">1. Convert stress (σ) -> stress intensity (ΔK)</text>
# # # <text x="14" y="86" fill="#374151" font-size="5">2. Calculate crack growth per cycle</text>
# # # <text x="14" y="98" fill="#374151" font-size="5">3. Multiply by N cycles in that bin</text>
# # # <text x="14" y="110" fill="#374151" font-size="5">4. Sum all bins = total yearly growth</text>

# # # <!-- Key values -->
# # # <line x1="10" y1="118" x2="{w-10}" y2="118" stroke="#e2e8f0"/>
# # # <text x="10" y="132" fill="#64748b" font-size="5">Total cycles/year: <tspan fill="{color}" font-weight="700">{cycles_str}</tspan></text>
# # # <text x="10" y="144" fill="#64748b" font-size="5">Highest stress: <tspan fill="{color}" font-weight="700">{max_stress:.0f} MPa</tspan> (causes most damage)</text>

# # # </g>'''
# # #     return svg, b


# # # def render_zone_selector(cx: int, y: int, w: int, h: int, color: str,
# # #                           zone: str, depth: int) -> Tuple[str, Bounds]:
# # #     """Simple zone/depth selector."""
# # #     x = cx - w // 2
# # #     b = Bounds(x, y, w, h)
    
# # #     zones = ['1', '2', '3', '4', '5']
# # #     depths = [1000, 3000, 5000, 7000]
    
# # #     zone_pills = ''
# # #     for i, z in enumerate(zones):
# # #         px = 8 + i * 22
# # #         sel = str(z) == str(zone)
# # #         fill = color if sel else 'white'
# # #         tc = 'white' if sel else '#cbd5e1'
# # #         zone_pills += f'<rect x="{px}" y="16" width="18" height="14" rx="3" fill="{fill}" stroke="{color if sel else "#e2e8f0"}"/>'
# # #         zone_pills += f'<text x="{px + 9}" y="26" fill="{tc}" font-size="7" text-anchor="middle" font-weight="600">{z}</text>'
    
# # #     depth_pills = ''
# # #     for i, d in enumerate(depths):
# # #         px = 120 + i * 30
# # #         sel = d == depth
# # #         fill = color if sel else 'white'
# # #         tc = 'white' if sel else '#cbd5e1'
# # #         depth_pills += f'<rect x="{px}" y="16" width="26" height="14" rx="3" fill="{fill}" stroke="{color if sel else "#e2e8f0"}"/>'
# # #         depth_pills += f'<text x="{px + 13}" y="26" fill="{tc}" font-size="5" text-anchor="middle" font-weight="600">{d//1000}k\'</text>'
    
# # #     svg = f'''<g transform="translate({x},{y})">
# # # <rect width="{w}" height="{h}" rx="6" fill="white" stroke="{color}" stroke-width="1"/>
# # # <text x="8" y="10" fill="{color}" font-size="5" font-weight="600">Zone</text>
# # # <text x="120" y="10" fill="{color}" font-size="5" font-weight="600">Depth (ft)</text>
# # # {zone_pills}
# # # {depth_pills}
# # # </g>'''
# # #     return svg, b


# # # # =======================================================================
# # # # COLUMN RENDERER
# # # # =======================================================================

# # # def histogram_col_z0(data: Dict) -> str:
# # #     """Histogram column - fully educational version."""
# # #     layers = Layers()
# # #     cx = INPUT_COL_WIDTH_NEW // 2
    
# # #     zone = str(data.get('zone', '1'))
# # #     depth = data.get('depth', 5000)
# # #     cycles = data.get('total_cycles', 1.24e7)
# # #     n_bins = data.get('n_bins', 100)
# # #     max_stress = data.get('max_stress', 312)
    
# # #     header = f'''
# # # <text x="{cx}" y="0" fill="{AMBER}" font-size="11" font-weight="700" text-anchor="middle">⑥ LOADING DATA</text>
# # # <text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">What stresses does the riser see?</text>
# # # '''
    
# # #     y = 38
    
# # #     # Zone/depth selector
# # #     svg, sel = render_zone_selector(cx, y, 250, 36, AMBER, zone, depth)
# # #     layers.add_elem(svg)
# # #     y = sel.bottom + 22
    
# # #     # What is stress and cycles?
# # #     svg, stress = render_what_is_stress_cycle(cx, y, 180, 152, AMBER)
# # #     layers.add_elem(svg)
# # #     conn_arrow(layers, cx, sel.bottom, stress.top, AMBER)
# # #     y = stress.bottom + 20
    
# # #     # Why does this matter?
# # #     svg, why = render_why_matters(cx, y, 180, 90, RED)
# # #     layers.add_elem(svg)
# # #     conn_arrow(layers, cx, stress.bottom, why.top, AMBER)
# # #     y = why.bottom + 20
    
# # #     # Data sources (VIV + WM)
# # #     svg, sources = render_data_sources(cx, y, 180, 96, AMBER)
# # #     layers.add_elem(svg)
# # #     conn_arrow(layers, cx, why.bottom, sources.top, AMBER)
# # #     y = sources.bottom + 20
    
# # #     # Raw data format
# # #     svg, raw = render_raw_data_format(cx, y, 180, 120, AMBER)
# # #     layers.add_elem(svg)
# # #     conn_arrow(layers, cx, sources.bottom, raw.top, AMBER)
# # #     y = raw.bottom + 20
    
# # #     # Binning explanation
# # #     svg, bins = render_binning_explanation(cx, y, 180, 145, AMBER)
# # #     layers.add_elem(svg)
# # #     conn_arrow(layers, cx, raw.bottom, bins.top, AMBER)
# # #     y = bins.bottom + 20
    
# # #     # How it's used
# # #     svg, used = render_how_used(cx, y, 180, 155, GREEN, cycles, n_bins, max_stress)
# # #     layers.add_elem(svg)
# # #     conn_arrow(layers, cx, bins.bottom, used.top, GREEN)
    
# # #     # End arrow
# # #     end_y = used.bottom + 30
# # #     add_dot(layers, cx, used.bottom, GREEN)
# # #     layers.add_conn('\n'.join([
# # #         line_v(cx, used.bottom + CONN_R, end_y - ARROW_H, GREEN),
# # #         arrow_down(cx, end_y, GREEN),
# # #     ]), True)
# # #     layers.add_label(f'<text x="{cx + 12}" y="{end_y + 5}" fill="{GREEN}" font-size="8">-> next column</text>')
    
# # #     return header + layers.render()


# # # def histogram_col_z1(data: Dict) -> str:
# # #     return histogram_col_z0(data)


# # # def histogram_section(data: Dict[str, Any]) -> str:
# # #     """Generate histogram column."""
# # #     col_z0 = histogram_col_z0(data)
# # #     col_z1 = histogram_col_z1(data)
    
# # #     return f'''
# # # <g class="histogram-column" transform="translate({INPUT_COL6_X}, {INPUT_CONTENT_Y})">
# # #     <g class="zoom-1-only">{col_z0}</g>
# # #     <g class="zoom-2">{col_z1}</g>
# # # </g>
# # # '''



# # """
# # Column 6: HISTOGRAM - Beginner-Friendly Educational Version

# # Z0 = Compact overview
# # Z1 = Detailed with full explanations
# # """

# # from typing import Dict, Any, Tuple
# # from .layout import (
# #     INPUT_COL6_X, INPUT_COL_WIDTH_NEW, INPUT_CONTENT_Y,
# #     GAP, CORNER_R, CONN_R, ARROW_H, PAD, PAD_SM,
# #     HEADER_HEIGHT, Bounds, DiamondBounds,
# # )
# # from .flow import (
# #     Layers,
# #     line_v, line_h, arrow_down, corner_dr, corner_dl,
# #     AMBER, CYAN, BLUE, GREEN, GRAY, RED, PURPLE,
# # )


# # def add_dot(layers: Layers, x: int, y: int, color: str):
# #     layers.dots.append(f'<circle cx="{x}" cy="{y}" r="{CONN_R}" fill="{color}"/>')

# # def conn_arrow(layers: Layers, x: int, y1: int, y2: int, color: str):
# #     add_dot(layers, x, y1, color)
# #     layers.add_conn('\n'.join([
# #         line_v(x, y1 + CONN_R, y2 - ARROW_H, color),
# #         arrow_down(x, y2, color),
# #     ]), True)


# # # =======================================================================
# # # CARD 1: Zone/Depth Selector - Zones A-E on separate rows
# # # =======================================================================

# # def render_zone_depth_selector(cx: int, y: int, w: int, h: int, color: str,
# #                                 zone: str, depth: int) -> Tuple[str, Bounds]:
# #     """Zone A-E and Depth on separate rows."""
# #     x = cx - w // 2
# #     b = Bounds(x, y, w, h)
    
# #     zones = ['A', 'B', 'C', 'D', 'E']
# #     depths = [1000, 3000, 5000, 7000]
    
# #     # Zone pills - centered
# #     zone_pills = ''
# #     zone_pw = 28
# #     zone_gap = 4
# #     zone_total = len(zones) * zone_pw + (len(zones)-1) * zone_gap
# #     zone_start = (w - zone_total) // 2
# #     for i, z in enumerate(zones):
# #         px = zone_start + i * (zone_pw + zone_gap)
# #         sel = str(z).upper() == str(zone).upper()
# #         fill = color if sel else 'white'
# #         tc = 'white' if sel else '#94a3b8'
# #         stroke = color if sel else '#e2e8f0'
# #         zone_pills += f'<rect x="{px}" y="26" width="{zone_pw}" height="20" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
# #         zone_pills += f'<text x="{px + zone_pw//2}" y="40" fill="{tc}" font-size="10" text-anchor="middle" font-weight="600">{z}</text>'
    
# #     # Depth pills - centered
# #     depth_pills = ''
# #     depth_pw = 38
# #     depth_gap = 4
# #     depth_total = len(depths) * depth_pw + (len(depths)-1) * depth_gap
# #     depth_start = (w - depth_total) // 2
# #     for i, d in enumerate(depths):
# #         px = depth_start + i * (depth_pw + depth_gap)
# #         sel = d == depth
# #         fill = color if sel else 'white'
# #         tc = 'white' if sel else '#94a3b8'
# #         stroke = color if sel else '#e2e8f0'
# #         depth_pills += f'<rect x="{px}" y="70" width="{depth_pw}" height="20" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
# #         depth_pills += f'<text x="{px + depth_pw//2}" y="84" fill="{tc}" font-size="8" text-anchor="middle" font-weight="600">{d//1000}k\'</text>'
    
# #     svg = f'''<g transform="translate({x},{y})">
# # <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

# # <text x="{w//2}" y="16" fill="{color}" font-size="8" text-anchor="middle" font-weight="600">Fatigue Zone</text>
# # {zone_pills}

# # <text x="{w//2}" y="62" fill="{color}" font-size="8" text-anchor="middle" font-weight="600">Water Depth (ft)</text>
# # {depth_pills}

# # </g>'''
# #     return svg, b


# # # =======================================================================
# # # CARD 2: What is stress/cycle - Professional visuals
# # # =======================================================================

# # def render_what_is_stress_cycle(cx: int, y: int, w: int, h: int, color: str) -> Tuple[str, Bounds]:
# #     """Professional pipe bending visualization."""
# #     x = cx - w // 2
# #     b = Bounds(x, y, w, h)
    
# #     # Arrow marker definition
# #     arrow_def = f'''<defs>
# # <marker id="arrAmb" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">
# # <path d="M0,0 L6,3 L0,6 Z" fill="{color}"/>
# # </marker>
# # </defs>'''
    
# #     svg = f'''<g transform="translate({x},{y})">
# # {arrow_def}
# # <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

# # <!-- Header -->
# # <rect width="{w}" height="18" rx="8" fill="{color}"/>
# # <rect y="12" width="{w}" height="6" fill="{color}"/>
# # <text x="{w//2}" y="13" fill="white" font-size="7" text-anchor="middle" font-weight="600">What happens to the riser?</text>

# # <!-- Professional pipe bending diagram -->
# # <g transform="translate(8, 24)">
# # <!-- State 1: Rest -->
# # <g transform="translate(0, 0)">
# # <rect x="1" y="10" width="42" height="12" rx="4" fill="#cbd5e1" stroke="#94a3b8" stroke-width="1"/>
# # <line x1="22" y1="10" x2="22" y2="22" stroke="#94a3b8" stroke-width="1" stroke-dasharray="2,2"/>
# # <text x="22" y="42" fill="#64748b" font-size="5" text-anchor="middle">at rest</text>
# # </g>

# # <!-- Arrow 1 -->
# # <path d="M 50 16 L 60 16" stroke="{color}" stroke-width="1.5" marker-end="url(#arrAmb)"/>

# # <!-- State 2: Bent up -->
# # <g transform="translate(66, 0)">
# # <path d="M 1 20 Q 22 2, 43 20" stroke="#94a3b8" stroke-width="12" fill="none" stroke-linecap="round"/>
# # <path d="M 22 2 L 22 -6" stroke="{color}" stroke-width="1.5" marker-end="url(#arrAmb)"/>
# # <text x="22" y="42" fill="#64748b" font-size="5" text-anchor="middle">wave push</text>
# # </g>

# # <!-- Arrow 2 -->
# # <path d="M 116 16 L 126 16" stroke="{color}" stroke-width="1.5" marker-end="url(#arrAmb)"/>

# # <!-- State 3: Bent down -->
# # <g transform="translate(132, 0)">
# # <path d="M 1 12 Q 22 30, 43 12" stroke="#94a3b8" stroke-width="12" fill="none" stroke-linecap="round"/>
# # <path d="M 22 30 L 22 38" stroke="{color}" stroke-width="1.5" marker-end="url(#arrAmb)"/>
# # <text x="22" y="52" fill="#64748b" font-size="5" text-anchor="middle">wave pull</text>
# # </g>
# # </g>

# # <!-- Sigma definition -->
# # <rect x="8" y="80" width="{w-16}" height="34" rx="4" fill="#fef3c7"/>
# # <text x="14" y="92" fill="#92400e" font-size="6" font-weight="700">σ (sigma) = Stress</text>
# # <text x="14" y="102" fill="#78350f" font-size="5">How hard the pipe is being bent (MPa)</text>
# # <text x="14" y="112" fill="#78350f" font-size="5">Higher σ = more strain on the metal</text>

# # <!-- N definition -->
# # <rect x="8" y="118" width="{w-16}" height="28" rx="4" fill="#dbeafe"/>
# # <text x="14" y="130" fill="#1e40af" font-size="6" font-weight="700">N = Number of cycles</text>
# # <text x="14" y="140" fill="#1e3a8a" font-size="5">How many bends per year (can be millions!)</text>

# # </g>'''
# #     return svg, b


# # # =======================================================================
# # # CARD 3: Why matters - Compact crack visualization
# # # =======================================================================

# # def render_why_matters(cx: int, y: int, w: int, h: int, color: str) -> Tuple[str, Bounds]:
# #     """Compact crack growth visualization."""
# #     x = cx - w // 2
# #     b = Bounds(x, y, w, h)
    
# #     svg = f'''<g transform="translate({x},{y})">
# # <rect width="{w}" height="{h}" rx="8" fill="#fef2f2" stroke="{RED}" stroke-width="1.5"/>

# # <text x="{w//2}" y="14" fill="{RED}" font-size="7" text-anchor="middle" font-weight="700">Why does this matter?</text>

# # <!-- Compact crack growing visualization -->
# # <g transform="translate(10, 22)">
# # <!-- Small crack -->
# # <rect x="0" y="2" width="30" height="16" rx="2" fill="#d1d5db" stroke="#9ca3af" stroke-width="1"/>
# # <path d="M 15 2 L 15 7" stroke="{RED}" stroke-width="2" stroke-linecap="round"/>
# # <text x="15" y="28" fill="#64748b" font-size="5" text-anchor="middle">small</text>

# # <!-- Arrow with cycles -->
# # <text x="40" y="8" fill="{color}" font-size="6" font-weight="600">1000×</text>
# # <text x="44" y="16" fill="{color}" font-size="8">-></text>

# # <!-- Medium crack -->
# # <rect x="60" y="2" width="30" height="16" rx="2" fill="#d1d5db" stroke="#9ca3af" stroke-width="1"/>
# # <path d="M 75 2 L 75 10" stroke="{RED}" stroke-width="2" stroke-linecap="round"/>
# # <text x="75" y="28" fill="#64748b" font-size="5" text-anchor="middle">bigger</text>

# # <!-- Arrow -->
# # <text x="100" y="8" fill="{color}" font-size="6" font-weight="600">1000×</text>
# # <text x="104" y="16" fill="{color}" font-size="8">-></text>

# # <!-- Large crack / failure -->
# # <rect x="120" y="2" width="30" height="16" rx="2" fill="#fecaca" stroke="{RED}" stroke-width="1"/>
# # <path d="M 135 2 L 135 14" stroke="{RED}" stroke-width="2.5" stroke-linecap="round"/>
# # <text x="135" y="28" fill="{RED}" font-size="5" text-anchor="middle" font-weight="600">failure!</text>
# # </g>

# # <!-- Explanation text -->
# # <text x="10" y="58" fill="#7f1d1d" font-size="5.5">Each bend cycle grows the crack a tiny bit</text>
# # <text x="10" y="70" fill="#7f1d1d" font-size="5.5">Higher stress (σ) = faster crack growth</text>
# # <text x="10" y="82" fill="#7f1d1d" font-size="5.5">More cycles (N) = more total growth</text>

# # </g>'''
# #     return svg, b


# # # =======================================================================
# # # CARD 4: Data sources (unchanged)
# # # =======================================================================

# # def render_data_sources(cx: int, y: int, w: int, h: int, color: str) -> Tuple[str, Bounds]:
# #     """Shows where loading data comes from."""
# #     x = cx - w // 2
# #     b = Bounds(x, y, w, h)
    
# #     svg = f'''<g transform="translate({x},{y})">
# # <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

# # <text x="{w//2}" y="14" fill="{color}" font-size="7" text-anchor="middle" font-weight="700">Two sources of loading data</text>

# # <!-- VIV -->
# # <rect x="8" y="22" width="78" height="50" rx="4" fill="{CYAN}10" stroke="{CYAN}"/>
# # <text x="47" y="34" fill="{CYAN}" font-size="6" text-anchor="middle" font-weight="700">VIV</text>
# # <text x="47" y="44" fill="#64748b" font-size="4.5" text-anchor="middle">Ocean currents make</text>
# # <text x="47" y="52" fill="#64748b" font-size="4.5" text-anchor="middle">pipe vibrate</text>
# # <text x="47" y="62" fill="{CYAN}" font-size="4.5" text-anchor="middle">High frequency</text>
# # <text x="47" y="70" fill="{CYAN}" font-size="4.5" text-anchor="middle">Low stress</text>

# # <!-- WM -->
# # <rect x="92" y="22" width="78" height="50" rx="4" fill="{BLUE}10" stroke="{BLUE}"/>
# # <text x="131" y="34" fill="{BLUE}" font-size="6" text-anchor="middle" font-weight="700">Wave Motion</text>
# # <text x="131" y="44" fill="#64748b" font-size="4.5" text-anchor="middle">Surface waves bend</text>
# # <text x="131" y="52" fill="#64748b" font-size="4.5" text-anchor="middle">the riser</text>
# # <text x="131" y="62" fill="{BLUE}" font-size="4.5" text-anchor="middle">Low frequency</text>
# # <text x="131" y="70" fill="{BLUE}" font-size="4.5" text-anchor="middle">High stress</text>

# # <!-- Combined -->
# # <text x="{w//2}" y="86" fill="#64748b" font-size="5" text-anchor="middle">Both are combined for analysis</text>

# # </g>'''
# #     return svg, b


# # # =======================================================================
# # # CARD 5: Raw data format (unchanged)
# # # =======================================================================

# # def render_raw_data_format(cx: int, y: int, w: int, h: int, color: str) -> Tuple[str, Bounds]:
# #     """Shows what the raw CSV data looks like."""
# #     x = cx - w // 2
# #     b = Bounds(x, y, w, h)
    
# #     svg = f'''<g transform="translate({x},{y})">
# # <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

# # <text x="{w//2}" y="14" fill="{color}" font-size="7" text-anchor="middle" font-weight="700">Raw data format (CSV file)</text>

# # <!-- Example table -->
# # <rect x="20" y="22" width="{w-40}" height="58" rx="4" fill="#f8fafc" stroke="#e2e8f0"/>

# # <!-- Headers -->
# # <text x="50" y="36" fill="{color}" font-size="6" font-weight="700">σ (MPa)</text>
# # <text x="115" y="36" fill="{color}" font-size="6" font-weight="700">N</text>
# # <line x1="20" y1="40" x2="{w-20}" y2="40" stroke="#e2e8f0"/>

# # <!-- Data rows -->
# # <text x="50" y="52" fill="#374151" font-size="6" text-anchor="middle">50</text>
# # <text x="115" y="52" fill="#374151" font-size="6" text-anchor="middle">1,200,000</text>

# # <text x="50" y="64" fill="#374151" font-size="6" text-anchor="middle">150</text>
# # <text x="115" y="64" fill="#374151" font-size="6" text-anchor="middle">45,000</text>

# # <text x="50" y="76" fill="#374151" font-size="6" text-anchor="middle">280</text>
# # <text x="115" y="76" fill="#374151" font-size="6" text-anchor="middle">890</text>

# # <!-- Annotations -->
# # <path d="M 30 52 L 20 52 L 20 76 L 30 76" stroke="{color}" stroke-width="1" fill="none"/>
# # <text x="8" y="66" fill="{color}" font-size="4" text-anchor="middle" transform="rotate(-90, 8, 66)">stress levels</text>

# # <path d="M 135 52 L 145 52 L 145 76 L 135 76" stroke="{color}" stroke-width="1" fill="none"/>
# # <text x="157" y="66" fill="{color}" font-size="4" text-anchor="middle" transform="rotate(90, 157, 66)">cycles/year</text>

# # <!-- Insight callout -->
# # <rect x="10" y="86" width="{w-20}" height="28" rx="4" fill="#ecfdf5" stroke="#10b981"/>
# # <text x="16" y="98" fill="#065f46" font-size="5" font-weight="600">💡 Notice: Low stress happens millions of times</text>
# # <text x="16" y="108" fill="#047857" font-size="5">High stress only happens hundreds of times</text>

# # </g>'''
# #     return svg, b


# # # =======================================================================
# # # CARD 5b: Binning explanation (unchanged)
# # # =======================================================================

# # def render_binning_explanation(cx: int, y: int, w: int, h: int, color: str) -> Tuple[str, Bounds]:
# #     """Explains binning with visual example."""
# #     x = cx - w // 2
# #     b = Bounds(x, y, w, h)
    
# #     svg = f'''<g transform="translate({x},{y})">
# # <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

# # <text x="{w//2}" y="14" fill="{color}" font-size="7" text-anchor="middle" font-weight="700">Organizing into "bins"</text>

# # <!-- Why bins? -->
# # <text x="10" y="28" fill="#64748b" font-size="5">Raw data has many different σ values (52, 53, 54...)</text>
# # <text x="10" y="38" fill="#64748b" font-size="5">We group similar values together for easier calculation</text>

# # <!-- Visual: stress range divided into bins -->
# # <g transform="translate(10, 46)">
# # <!-- Axis -->
# # <line x1="0" y1="30" x2="158" y2="30" stroke="#94a3b8" stroke-width="1"/>
# # <text x="0" y="42" fill="#64748b" font-size="4">0</text>
# # <text x="75" y="42" fill="#64748b" font-size="4">150</text>
# # <text x="150" y="42" fill="#64748b" font-size="4">300 MPa</text>

# # <!-- Bins with bars -->
# # <rect x="2" y="6" width="30" height="24" rx="2" fill="{color}" opacity="0.8"/>
# # <rect x="34" y="12" width="30" height="18" rx="2" fill="{color}" opacity="0.6"/>
# # <rect x="66" y="18" width="30" height="12" rx="2" fill="{color}" opacity="0.45"/>
# # <rect x="98" y="22" width="30" height="8" rx="2" fill="{color}" opacity="0.3"/>
# # <rect x="130" y="26" width="28" height="4" rx="2" fill="{color}" opacity="0.2"/>

# # <!-- Bin labels -->
# # <text x="17" y="4" fill="{color}" font-size="4" text-anchor="middle">bin 1</text>
# # <text x="49" y="10" fill="{color}" font-size="4" text-anchor="middle">bin 2</text>
# # <text x="145" y="24" fill="{color}" font-size="4" text-anchor="middle">bin n</text>
# # </g>

# # <!-- Explanation -->
# # <text x="10" y="100" fill="#374151" font-size="5.5">Each bin covers a stress range (e.g., 0-50 MPa)</text>
# # <text x="10" y="112" fill="#374151" font-size="5.5">Bar height = total cycles in that range</text>
# # <text x="10" y="124" fill="#374151" font-size="5.5">Tall bars on left = many low-stress cycles</text>
# # <text x="10" y="136" fill="#374151" font-size="5.5">Short bars on right = few high-stress cycles</text>

# # </g>'''
# #     return svg, b


# # # =======================================================================
# # # CARD 6: How used - Fixed to fit within bounds
# # # =======================================================================

# # def render_how_used(cx: int, y: int, w: int, h: int, color: str, 
# #                     cycles: float, n_bins: int, max_stress: float) -> Tuple[str, Bounds]:
# #     """Shows how histogram feeds into crack growth - fits in card."""
# #     x = cx - w // 2
# #     b = Bounds(x, y, w, h)
    
# #     cycles_str = f"{cycles:.1e}" if cycles > 0 else "-"
    
# #     svg = f'''<g transform="translate({x},{y})">
# # <rect width="{w}" height="{h}" rx="8" fill="{color}10" stroke="{color}" stroke-width="2"/>

# # <text x="{w//2}" y="14" fill="{color}" font-size="7" text-anchor="middle" font-weight="700">How is this used for crack growth?</text>

# # <!-- Process flow - compact -->
# # <g transform="translate(8, 22)">
# # <rect x="0" y="0" width="48" height="22" rx="3" fill="white" stroke="{color}"/>
# # <text x="24" y="9" fill="{color}" font-size="5" text-anchor="middle" font-weight="600">Each bin</text>
# # <text x="24" y="17" fill="#64748b" font-size="4" text-anchor="middle">σ=100, N=50k</text>

# # <text x="52" y="12" fill="{color}" font-size="8">-></text>

# # <rect x="60" y="0" width="48" height="22" rx="3" fill="white" stroke="{color}"/>
# # <text x="84" y="9" fill="{color}" font-size="5" text-anchor="middle" font-weight="600">Get ΔK</text>
# # <text x="84" y="17" fill="#64748b" font-size="4" text-anchor="middle">stress intensity</text>

# # <text x="112" y="12" fill="{color}" font-size="8">-></text>

# # <rect x="120" y="0" width="48" height="22" rx="3" fill="{GREEN}20" stroke="{GREEN}"/>
# # <text x="144" y="9" fill="{GREEN}" font-size="5" text-anchor="middle" font-weight="600">Δa</text>
# # <text x="144" y="17" fill="#64748b" font-size="4" text-anchor="middle">crack grows</text>
# # </g>

# # <!-- Steps -->
# # <text x="10" y="54" fill="#374151" font-size="5">For each of the {n_bins} bins:</text>
# # <text x="14" y="65" fill="#374151" font-size="5">1. Convert stress (σ) -> stress intensity (ΔK)</text>
# # <text x="14" y="76" fill="#374151" font-size="5">2. Calculate crack growth per cycle</text>
# # <text x="14" y="87" fill="#374151" font-size="5">3. Multiply by N cycles in that bin</text>
# # <text x="14" y="98" fill="#374151" font-size="5">4. Sum all bins = total yearly growth</text>

# # <!-- Key values -->
# # <line x1="10" y1="106" x2="{w-10}" y2="106" stroke="#e2e8f0"/>
# # <text x="10" y="118" fill="#64748b" font-size="5">Total cycles/year: <tspan fill="{color}" font-weight="700">{cycles_str}</tspan></text>
# # <text x="10" y="130" fill="#64748b" font-size="5">Highest stress: <tspan fill="{color}" font-weight="700">{max_stress:.0f} MPa</tspan> (most damage)</text>

# # </g>'''
# #     return svg, b


# # # =======================================================================
# # # COMPACT VERSIONS FOR Z0
# # # =======================================================================

# # def render_zone_depth_compact(cx: int, y: int, w: int, h: int, color: str,
# #                                zone: str, depth: int) -> Tuple[str, Bounds]:
# #     """Compact zone/depth for z0."""
# #     x = cx - w // 2
# #     b = Bounds(x, y, w, h)
    
# #     zones = ['A', 'B', 'C', 'D', 'E']
# #     depths = [1000, 3000, 5000, 7000]
    
# #     zone_pills = ''
# #     for i, z in enumerate(zones):
# #         px = 8 + i * 22
# #         sel = str(z).upper() == str(zone).upper()
# #         fill = color if sel else 'white'
# #         tc = 'white' if sel else '#cbd5e1'
# #         zone_pills += f'<rect x="{px}" y="4" width="18" height="16" rx="3" fill="{fill}" stroke="{color if sel else "#e2e8f0"}"/>'
# #         zone_pills += f'<text x="{px + 9}" y="15" fill="{tc}" font-size="8" text-anchor="middle" font-weight="600">{z}</text>'
    
# #     depth_pills = ''
# #     for i, d in enumerate(depths):
# #         px = 120 + i * 28
# #         sel = d == depth
# #         fill = color if sel else 'white'
# #         tc = 'white' if sel else '#cbd5e1'
# #         depth_pills += f'<rect x="{px}" y="4" width="24" height="16" rx="3" fill="{fill}" stroke="{color if sel else "#e2e8f0"}"/>'
# #         depth_pills += f'<text x="{px + 12}" y="15" fill="{tc}" font-size="6" text-anchor="middle" font-weight="600">{d//1000}k\'</text>'
    
# #     svg = f'''<g transform="translate({x},{y})">
# # <rect width="{w}" height="{h}" rx="6" fill="white" stroke="{color}" stroke-width="1"/>
# # {zone_pills}
# # {depth_pills}
# # </g>'''
# #     return svg, b


# # def render_summary_compact(cx: int, y: int, w: int, h: int, color: str,
# #                            cycles: float, n_bins: int, max_stress: float) -> Tuple[str, Bounds]:
# #     """Compact summary for z0."""
# #     x = cx - w // 2
# #     b = Bounds(x, y, w, h)
    
# #     cycles_str = f"{cycles:.1e}" if cycles > 0 else "-"
    
# #     svg = f'''<g transform="translate({x},{y})">
# # <rect width="{w}" height="{h}" rx="8" fill="{color}10" stroke="{color}" stroke-width="1.5"/>

# # <text x="{w//2}" y="16" fill="{color}" font-size="8" text-anchor="middle" font-weight="700">Fatigue Loading Summary</text>

# # <!-- Mini histogram visual -->
# # <g transform="translate(12, 24)">
# # <rect x="0" y="16" width="20" height="24" rx="2" fill="{color}" opacity="0.8"/>
# # <rect x="24" y="22" width="20" height="18" rx="2" fill="{color}" opacity="0.6"/>
# # <rect x="48" y="28" width="20" height="12" rx="2" fill="{color}" opacity="0.4"/>
# # <rect x="72" y="34" width="20" height="6" rx="2" fill="{color}" opacity="0.3"/>
# # <line x1="0" y1="40" x2="92" y2="40" stroke="#94a3b8" stroke-width="1"/>
# # <text x="46" y="52" fill="#64748b" font-size="5" text-anchor="middle">stress bins</text>
# # </g>

# # <!-- Key values -->
# # <text x="115" y="36" fill="#374151" font-size="6">{n_bins} bins</text>
# # <text x="115" y="50" fill="{color}" font-size="7" font-weight="700">{cycles_str}</text>
# # <text x="115" y="60" fill="#64748b" font-size="5">cycles/year</text>

# # <!-- What it feeds -->
# # <text x="{w//2}" y="78" fill="#64748b" font-size="5" text-anchor="middle">VIV + WM data -> binned -> crack growth calc</text>

# # </g>'''
# #     return svg, b


# # # =======================================================================
# # # COLUMN RENDERERS
# # # =======================================================================

# # def histogram_col_z0(data: Dict) -> str:
# #     """Histogram column - Z0 COMPACT overview."""
# #     layers = Layers()
# #     cx = INPUT_COL_WIDTH_NEW // 2
    
# #     zone = str(data.get('zone', 'A'))
# #     depth = data.get('depth', 5000)
# #     cycles = data.get('total_cycles', 1.24e7)
# #     n_bins = data.get('n_bins', 87)
# #     max_stress = data.get('max_stress', 312)
    
# #     header = f'''
# # <text x="{cx}" y="0" fill="{AMBER}" font-size="11" font-weight="700" text-anchor="middle">⑥ LOADING DATA</text>
# # <text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">Fatigue histogram</text>
# # '''
    
# #     y = 40
    
# #     # Compact zone/depth
# #     svg, sel = render_zone_depth_compact(cx, y, 230, 26, AMBER, zone, depth)
# #     layers.add_elem(svg)
# #     y = sel.bottom + 25
    
# #     # Summary card with mini histogram
# #     svg, summary = render_summary_compact(cx, y, 180, 90, AMBER, cycles, n_bins, max_stress)
# #     layers.add_elem(svg)
# #     conn_arrow(layers, cx, sel.bottom, summary.top, AMBER)
    
# #     # End arrow
# #     end_y = summary.bottom + 30
# #     add_dot(layers, cx, summary.bottom, GREEN)
# #     layers.add_conn('\n'.join([
# #         line_v(cx, summary.bottom + CONN_R, end_y - ARROW_H, GREEN),
# #         arrow_down(cx, end_y, GREEN),
# #     ]), True)
# #     layers.add_label(f'<text x="{cx + 12}" y="{end_y + 5}" fill="{GREEN}" font-size="8">-> K calc</text>')
    
# #     return header + layers.render()


# # def histogram_col_z1(data: Dict) -> str:
# #     """Histogram column - Z1 DETAILED with full explanations."""
# #     layers = Layers()
# #     cx = INPUT_COL_WIDTH_NEW // 2
    
# #     zone = str(data.get('zone', 'A'))
# #     depth = data.get('depth', 5000)
# #     cycles = data.get('total_cycles', 1.24e7)
# #     n_bins = data.get('n_bins', 87)
# #     max_stress = data.get('max_stress', 312)
    
# #     header = f'''
# # <text x="{cx}" y="0" fill="{AMBER}" font-size="11" font-weight="700" text-anchor="middle">⑥ LOADING DATA</text>
# # <text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">What stresses does the riser see?</text>
# # '''
    
# #     y = 38
    
# #     # Card 1: Zone/depth selector (A-E, separate rows)
# #     svg, sel = render_zone_depth_selector(cx, y, 180, 98, AMBER, zone, depth)
# #     layers.add_elem(svg)
# #     y = sel.bottom + 20
    
# #     # Card 2: What is stress and cycles?
# #     svg, stress = render_what_is_stress_cycle(cx, y, 180, 152, AMBER)
# #     layers.add_elem(svg)
# #     conn_arrow(layers, cx, sel.bottom, stress.top, AMBER)
# #     y = stress.bottom + 18
    
# #     # Card 3: Why does this matter?
# #     svg, why = render_why_matters(cx, y, 180, 90, RED)
# #     layers.add_elem(svg)
# #     conn_arrow(layers, cx, stress.bottom, why.top, AMBER)
# #     y = why.bottom + 18
    
# #     # Card 4: Data sources (VIV + WM)
# #     svg, sources = render_data_sources(cx, y, 180, 96, AMBER)
# #     layers.add_elem(svg)
# #     conn_arrow(layers, cx, why.bottom, sources.top, AMBER)
# #     y = sources.bottom + 18
    
# #     # Card 5: Raw data format
# #     svg, raw = render_raw_data_format(cx, y, 180, 120, AMBER)
# #     layers.add_elem(svg)
# #     conn_arrow(layers, cx, sources.bottom, raw.top, AMBER)
# #     y = raw.bottom + 18
    
# #     # Card 5b: Binning explanation
# #     svg, bins = render_binning_explanation(cx, y, 180, 145, AMBER)
# #     layers.add_elem(svg)
# #     conn_arrow(layers, cx, raw.bottom, bins.top, AMBER)
# #     y = bins.bottom + 18
    
# #     # Card 6: How it's used (fits in bounds)
# #     svg, used = render_how_used(cx, y, 180, 140, GREEN, cycles, n_bins, max_stress)
# #     layers.add_elem(svg)
# #     conn_arrow(layers, cx, bins.bottom, used.top, GREEN)
    
# #     # End arrow
# #     end_y = used.bottom + 28
# #     add_dot(layers, cx, used.bottom, GREEN)
# #     layers.add_conn('\n'.join([
# #         line_v(cx, used.bottom + CONN_R, end_y - ARROW_H, GREEN),
# #         arrow_down(cx, end_y, GREEN),
# #     ]), True)
# #     layers.add_label(f'<text x="{cx + 12}" y="{end_y + 5}" fill="{GREEN}" font-size="8">-> next column</text>')
    
# #     return header + layers.render()


# # def histogram_section(data: Dict[str, Any]) -> str:
# #     """Generate histogram column with both zoom layers."""
# #     col_z0 = histogram_col_z0(data)
# #     col_z1 = histogram_col_z1(data)
    
# #     return f'''
# # <g class="histogram-column" transform="translate({INPUT_COL6_X}, {INPUT_CONTENT_Y})">
# #     <g class="zoom-1-only">{col_z0}</g>
# #     <g class="zoom-2">{col_z1}</g>
# # </g>
# # '''



# """
# Column 6: HISTOGRAM - Beginner-Friendly Educational Version

# Z0 = Compact but informative overview
# Z1 = Detailed with full explanations
# """

# from typing import Dict, Any, Tuple
# from .layout import (
#     INPUT_COL6_X, INPUT_COL_WIDTH_NEW, INPUT_CONTENT_Y,
#     GAP, CORNER_R, CONN_R, ARROW_H, PAD, PAD_SM,
#     HEADER_HEIGHT, Bounds, DiamondBounds,
# )
# from .flow import (
#     Layers,
#     line_v, line_h, arrow_down, corner_dr, corner_dl,
#     AMBER, CYAN, BLUE, GREEN, GRAY, RED, PURPLE,
# )


# def add_dot(layers: Layers, x: int, y: int, color: str):
#     layers.dots.append(f'<circle cx="{x}" cy="{y}" r="{CONN_R}" fill="{color}"/>')

# def conn_arrow(layers: Layers, x: int, y1: int, y2: int, color: str):
#     add_dot(layers, x, y1, color)
#     layers.add_conn('\n'.join([
#         line_v(x, y1 + CONN_R, y2 - ARROW_H, color),
#         arrow_down(x, y2, color),
#     ]), True)


# # =======================================================================
# # CARD 1: Zone/Depth Selector - Zones A-E on separate rows
# # =======================================================================

# def render_zone_depth_selector(cx: int, y: int, w: int, h: int, color: str,
#                                 zone: str, depth: int) -> Tuple[str, Bounds]:
#     """Zone A-E and Depth on separate rows."""
#     x = cx - w // 2
#     b = Bounds(x, y, w, h)
    
#     zones = ['A', 'B', 'C', 'D', 'E']
#     depths = [1000, 3000, 5000, 7000]
    
#     # Zone pills - centered
#     zone_pills = ''
#     zone_pw = 28
#     zone_gap = 4
#     zone_total = len(zones) * zone_pw + (len(zones)-1) * zone_gap
#     zone_start = (w - zone_total) // 2
#     for i, z in enumerate(zones):
#         px = zone_start + i * (zone_pw + zone_gap)
#         sel = str(z).upper() == str(zone).upper()
#         fill = color if sel else 'white'
#         tc = 'white' if sel else '#94a3b8'
#         stroke = color if sel else '#e2e8f0'
#         zone_pills += f'<rect x="{px}" y="26" width="{zone_pw}" height="20" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
#         zone_pills += f'<text x="{px + zone_pw//2}" y="40" fill="{tc}" font-size="10" text-anchor="middle" font-weight="600">{z}</text>'
    
#     # Depth pills - centered
#     depth_pills = ''
#     depth_pw = 38
#     depth_gap = 4
#     depth_total = len(depths) * depth_pw + (len(depths)-1) * depth_gap
#     depth_start = (w - depth_total) // 2
#     for i, d in enumerate(depths):
#         px = depth_start + i * (depth_pw + depth_gap)
#         sel = d == depth
#         fill = color if sel else 'white'
#         tc = 'white' if sel else '#94a3b8'
#         stroke = color if sel else '#e2e8f0'
#         depth_pills += f'<rect x="{px}" y="70" width="{depth_pw}" height="20" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
#         depth_pills += f'<text x="{px + depth_pw//2}" y="84" fill="{tc}" font-size="8" text-anchor="middle" font-weight="600">{d//1000}k\'</text>'
    
#     svg = f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

# <text x="{w//2}" y="16" fill="{color}" font-size="8" text-anchor="middle" font-weight="600">Fatigue Zone</text>
# {zone_pills}

# <text x="{w//2}" y="62" fill="{color}" font-size="8" text-anchor="middle" font-weight="600">Water Depth (ft)</text>
# {depth_pills}

# </g>'''
#     return svg, b


# # =======================================================================
# # CARD 2: What is stress/cycle - VIV visual (current + vortex shedding)
# # =======================================================================

# def render_what_is_stress_cycle(cx: int, y: int, w: int, h: int, color: str) -> Tuple[str, Bounds]:
#     """VIV visualization - current past riser causing oscillation."""
#     x = cx - w // 2
#     b = Bounds(x, y, w, h)
    
#     svg = f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

# <!-- Header -->
# <rect width="{w}" height="18" rx="8" fill="{color}"/>
# <rect y="12" width="{w}" height="6" fill="{color}"/>
# <text x="{w//2}" y="13" fill="white" font-size="7" text-anchor="middle" font-weight="600">What happens to the riser?</text>

# <!-- VIV Visualization: Current flowing past vertical riser -->
# <g transform="translate(10, 24)">

# <!-- Current flow arrows (horizontal) -->
# <text x="0" y="8" fill="{CYAN}" font-size="5" font-weight="600">Current</text>
# <path d="M 5 14 L 22 14" stroke="{CYAN}" stroke-width="1.5"/>
# <polygon points="22,14 18,11 18,17" fill="{CYAN}"/>
# <path d="M 5 26 L 22 26" stroke="{CYAN}" stroke-width="1.5"/>
# <polygon points="22,26 18,23 18,29" fill="{CYAN}"/>
# <path d="M 5 38 L 22 38" stroke="{CYAN}" stroke-width="1.5"/>
# <polygon points="22,38 18,35 18,41" fill="{CYAN}"/>

# <!-- Riser (vertical pipe) -->
# <rect x="28" y="4" width="12" height="48" rx="4" fill="#cbd5e1" stroke="#94a3b8" stroke-width="1"/>
# <text x="34" y="60" fill="#64748b" font-size="5" text-anchor="middle">riser</text>

# <!-- Vortices behind riser -->
# <ellipse cx="52" cy="16" rx="6" ry="5" fill="none" stroke="{CYAN}" stroke-width="1" stroke-dasharray="2,2" opacity="0.7"/>
# <ellipse cx="58" cy="30" rx="5" ry="4" fill="none" stroke="{CYAN}" stroke-width="1" stroke-dasharray="2,2" opacity="0.5"/>
# <ellipse cx="52" cy="42" rx="6" ry="5" fill="none" stroke="{CYAN}" stroke-width="1" stroke-dasharray="2,2" opacity="0.4"/>
# <text x="55" y="54" fill="{CYAN}" font-size="4">vortices</text>

# <!-- Oscillation arrows (perpendicular to flow) -->
# <path d="M 70 20 L 70 10" stroke="{color}" stroke-width="2"/>
# <polygon points="70,10 67,14 73,14" fill="{color}"/>
# <path d="M 70 32 L 70 42" stroke="{color}" stroke-width="2"/>
# <polygon points="70,42 67,38 73,38" fill="{color}"/>
# <text x="82" y="22" fill="{color}" font-size="5" font-weight="600">Riser</text>
# <text x="82" y="30" fill="{color}" font-size="5" font-weight="600">oscillates</text>
# <text x="82" y="38" fill="#64748b" font-size="4">↕ perpendicular</text>
# <text x="82" y="46" fill="#64748b" font-size="4">to current</text>

# <!-- Cycle explanation -->
# <g transform="translate(105, 0)">
# <rect x="0" y="4" width="58" height="50" rx="4" fill="#fef3c7" stroke="#fcd34d"/>
# <text x="29" y="16" fill="#92400e" font-size="5" text-anchor="middle" font-weight="600">1 cycle =</text>
# <text x="29" y="26" fill="#78350f" font-size="5" text-anchor="middle">oscillate up</text>
# <text x="29" y="34" fill="#78350f" font-size="5" text-anchor="middle">+ back down</text>
# <text x="29" y="46" fill="#92400e" font-size="5" text-anchor="middle" font-weight="600">millions/year!</text>
# </g>

# </g>

# <!-- Sigma definition -->
# <rect x="8" y="86" width="{w-16}" height="28" rx="4" fill="#fef3c7"/>
# <text x="14" y="100" fill="#92400e" font-size="6" font-weight="700">σ (sigma) = Stress</text>
# <text x="14" y="110" fill="#78350f" font-size="5">How hard each oscillation strains the metal (MPa)</text>

# <!-- N definition -->
# <rect x="8" y="118" width="{w-16}" height="28" rx="4" fill="#dbeafe"/>
# <text x="14" y="132" fill="#1e40af" font-size="6" font-weight="700">N = Number of cycles per year</text>
# <text x="14" y="142" fill="#1e3a8a" font-size="5">Total oscillations from VIV + wave motion</text>

# </g>'''
#     return svg, b


# # =======================================================================
# # CARD 3: Why matters - Compact crack visualization
# # =======================================================================

# def render_why_matters(cx: int, y: int, w: int, h: int, color: str) -> Tuple[str, Bounds]:
#     """Compact crack growth visualization."""
#     x = cx - w // 2
#     b = Bounds(x, y, w, h)
    
#     svg = f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="8" fill="#fef2f2" stroke="{RED}" stroke-width="1.5"/>

# <text x="{w//2}" y="14" fill="{RED}" font-size="7" text-anchor="middle" font-weight="700">Why does this matter?</text>

# <!-- Compact crack growing visualization -->
# <g transform="translate(10, 22)">
# <!-- Small crack -->
# <rect x="0" y="2" width="30" height="16" rx="2" fill="#d1d5db" stroke="#9ca3af" stroke-width="1"/>
# <path d="M 15 2 L 15 7" stroke="{RED}" stroke-width="2" stroke-linecap="round"/>
# <text x="15" y="28" fill="#64748b" font-size="5" text-anchor="middle">small</text>

# <!-- Arrow with cycles -->
# <text x="40" y="8" fill="{color}" font-size="6" font-weight="600">1000×</text>
# <text x="44" y="16" fill="{color}" font-size="8">-></text>

# <!-- Medium crack -->
# <rect x="60" y="2" width="30" height="16" rx="2" fill="#d1d5db" stroke="#9ca3af" stroke-width="1"/>
# <path d="M 75 2 L 75 10" stroke="{RED}" stroke-width="2" stroke-linecap="round"/>
# <text x="75" y="28" fill="#64748b" font-size="5" text-anchor="middle">bigger</text>

# <!-- Arrow -->
# <text x="100" y="8" fill="{color}" font-size="6" font-weight="600">1000×</text>
# <text x="104" y="16" fill="{color}" font-size="8">-></text>

# <!-- Large crack / failure -->
# <rect x="120" y="2" width="30" height="16" rx="2" fill="#fecaca" stroke="{RED}" stroke-width="1"/>
# <path d="M 135 2 L 135 14" stroke="{RED}" stroke-width="2.5" stroke-linecap="round"/>
# <text x="135" y="28" fill="{RED}" font-size="5" text-anchor="middle" font-weight="600">failure!</text>
# </g>

# <!-- Explanation text -->
# <text x="10" y="58" fill="#7f1d1d" font-size="5.5">Each cycle grows the crack a tiny bit</text>
# <text x="10" y="70" fill="#7f1d1d" font-size="5.5">Higher stress (σ) = faster crack growth</text>
# <text x="10" y="82" fill="#7f1d1d" font-size="5.5">More cycles (N) = more total growth</text>

# </g>'''
#     return svg, b


# # =======================================================================
# # CARD 4: Data sources (unchanged)
# # =======================================================================

# def render_data_sources(cx: int, y: int, w: int, h: int, color: str) -> Tuple[str, Bounds]:
#     """Shows where loading data comes from."""
#     x = cx - w // 2
#     b = Bounds(x, y, w, h)
    
#     svg = f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

# <text x="{w//2}" y="14" fill="{color}" font-size="7" text-anchor="middle" font-weight="700">Two sources of loading data</text>

# <!-- VIV -->
# <rect x="8" y="22" width="78" height="50" rx="4" fill="{CYAN}10" stroke="{CYAN}"/>
# <text x="47" y="34" fill="{CYAN}" font-size="6" text-anchor="middle" font-weight="700">VIV</text>
# <text x="47" y="44" fill="#64748b" font-size="4.5" text-anchor="middle">Ocean currents make</text>
# <text x="47" y="52" fill="#64748b" font-size="4.5" text-anchor="middle">pipe vibrate</text>
# <text x="47" y="62" fill="{CYAN}" font-size="4.5" text-anchor="middle">High frequency</text>
# <text x="47" y="70" fill="{CYAN}" font-size="4.5" text-anchor="middle">Low stress</text>

# <!-- WM -->
# <rect x="92" y="22" width="78" height="50" rx="4" fill="{BLUE}10" stroke="{BLUE}"/>
# <text x="131" y="34" fill="{BLUE}" font-size="6" text-anchor="middle" font-weight="700">Wave Motion</text>
# <text x="131" y="44" fill="#64748b" font-size="4.5" text-anchor="middle">Surface waves bend</text>
# <text x="131" y="52" fill="#64748b" font-size="4.5" text-anchor="middle">the riser</text>
# <text x="131" y="62" fill="{BLUE}" font-size="4.5" text-anchor="middle">Low frequency</text>
# <text x="131" y="70" fill="{BLUE}" font-size="4.5" text-anchor="middle">High stress</text>

# <!-- Combined -->
# <text x="{w//2}" y="86" fill="#64748b" font-size="5" text-anchor="middle">Both are combined for analysis</text>

# </g>'''
#     return svg, b


# # =======================================================================
# # CARD 5: Raw data format (unchanged)
# # =======================================================================

# def render_raw_data_format(cx: int, y: int, w: int, h: int, color: str) -> Tuple[str, Bounds]:
#     """Shows what the raw CSV data looks like."""
#     x = cx - w // 2
#     b = Bounds(x, y, w, h)
    
#     svg = f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

# <text x="{w//2}" y="14" fill="{color}" font-size="7" text-anchor="middle" font-weight="700">Raw data format (CSV file)</text>

# <!-- Example table -->
# <rect x="20" y="22" width="{w-40}" height="58" rx="4" fill="#f8fafc" stroke="#e2e8f0"/>

# <!-- Headers -->
# <text x="50" y="36" fill="{color}" font-size="6" font-weight="700">σ (MPa)</text>
# <text x="115" y="36" fill="{color}" font-size="6" font-weight="700">N</text>
# <line x1="20" y1="40" x2="{w-20}" y2="40" stroke="#e2e8f0"/>

# <!-- Data rows -->
# <text x="50" y="52" fill="#374151" font-size="6" text-anchor="middle">50</text>
# <text x="115" y="52" fill="#374151" font-size="6" text-anchor="middle">1,200,000</text>

# <text x="50" y="64" fill="#374151" font-size="6" text-anchor="middle">150</text>
# <text x="115" y="64" fill="#374151" font-size="6" text-anchor="middle">45,000</text>

# <text x="50" y="76" fill="#374151" font-size="6" text-anchor="middle">280</text>
# <text x="115" y="76" fill="#374151" font-size="6" text-anchor="middle">890</text>

# <!-- Annotations -->
# <path d="M 30 52 L 20 52 L 20 76 L 30 76" stroke="{color}" stroke-width="1" fill="none"/>
# <text x="8" y="66" fill="{color}" font-size="4" text-anchor="middle" transform="rotate(-90, 8, 66)">stress levels</text>

# <path d="M 135 52 L 145 52 L 145 76 L 135 76" stroke="{color}" stroke-width="1" fill="none"/>
# <text x="157" y="66" fill="{color}" font-size="4" text-anchor="middle" transform="rotate(90, 157, 66)">cycles/year</text>

# <!-- Insight callout -->
# <rect x="10" y="86" width="{w-20}" height="28" rx="4" fill="#ecfdf5" stroke="#10b981"/>
# <text x="16" y="98" fill="#065f46" font-size="5" font-weight="600">💡 Notice: Low stress happens millions of times</text>
# <text x="16" y="108" fill="#047857" font-size="5">High stress only happens hundreds of times</text>

# </g>'''
#     return svg, b


# # =======================================================================
# # CARD 5b: Binning explanation (unchanged)
# # =======================================================================

# def render_binning_explanation(cx: int, y: int, w: int, h: int, color: str) -> Tuple[str, Bounds]:
#     """Explains binning with visual example."""
#     x = cx - w // 2
#     b = Bounds(x, y, w, h)
    
#     svg = f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

# <text x="{w//2}" y="14" fill="{color}" font-size="7" text-anchor="middle" font-weight="700">Organizing into "bins"</text>

# <!-- Why bins? -->
# <text x="10" y="28" fill="#64748b" font-size="5">Raw data has many different σ values (52, 53, 54...)</text>
# <text x="10" y="38" fill="#64748b" font-size="5">We group similar values together for easier calculation</text>

# <!-- Visual: stress range divided into bins -->
# <g transform="translate(10, 46)">
# <!-- Axis -->
# <line x1="0" y1="30" x2="158" y2="30" stroke="#94a3b8" stroke-width="1"/>
# <text x="0" y="42" fill="#64748b" font-size="4">0</text>
# <text x="75" y="42" fill="#64748b" font-size="4">150</text>
# <text x="150" y="42" fill="#64748b" font-size="4">300 MPa</text>

# <!-- Bins with bars -->
# <rect x="2" y="6" width="30" height="24" rx="2" fill="{color}" opacity="0.8"/>
# <rect x="34" y="12" width="30" height="18" rx="2" fill="{color}" opacity="0.6"/>
# <rect x="66" y="18" width="30" height="12" rx="2" fill="{color}" opacity="0.45"/>
# <rect x="98" y="22" width="30" height="8" rx="2" fill="{color}" opacity="0.3"/>
# <rect x="130" y="26" width="28" height="4" rx="2" fill="{color}" opacity="0.2"/>

# <!-- Bin labels -->
# <text x="17" y="4" fill="{color}" font-size="4" text-anchor="middle">bin 1</text>
# <text x="49" y="10" fill="{color}" font-size="4" text-anchor="middle">bin 2</text>
# <text x="145" y="24" fill="{color}" font-size="4" text-anchor="middle">bin n</text>
# </g>

# <!-- Explanation -->
# <text x="10" y="100" fill="#374151" font-size="5.5">Each bin covers a stress range (e.g., 0-50 MPa)</text>
# <text x="10" y="112" fill="#374151" font-size="5.5">Bar height = total cycles in that range</text>
# <text x="10" y="124" fill="#374151" font-size="5.5">Tall bars on left = many low-stress cycles</text>
# <text x="10" y="136" fill="#374151" font-size="5.5">Short bars on right = few high-stress cycles</text>

# </g>'''
#     return svg, b


# # =======================================================================
# # CARD 6: How used - Fixed to fit within bounds
# # =======================================================================

# def render_how_used(cx: int, y: int, w: int, h: int, color: str, 
#                     cycles: float, n_bins: int, max_stress: float) -> Tuple[str, Bounds]:
#     """Shows how histogram feeds into crack growth - fits in card."""
#     x = cx - w // 2
#     b = Bounds(x, y, w, h)
    
#     cycles_str = f"{cycles:.1e}" if cycles > 0 else "-"
    
#     svg = f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="8" fill="{color}10" stroke="{color}" stroke-width="2"/>

# <text x="{w//2}" y="14" fill="{color}" font-size="7" text-anchor="middle" font-weight="700">How is this used for crack growth?</text>

# <!-- Process flow - compact -->
# <g transform="translate(8, 22)">
# <rect x="0" y="0" width="48" height="22" rx="3" fill="white" stroke="{color}"/>
# <text x="24" y="9" fill="{color}" font-size="5" text-anchor="middle" font-weight="600">Each bin</text>
# <text x="24" y="17" fill="#64748b" font-size="4" text-anchor="middle">σ=100, N=50k</text>

# <text x="52" y="12" fill="{color}" font-size="8">-></text>

# <rect x="60" y="0" width="48" height="22" rx="3" fill="white" stroke="{color}"/>
# <text x="84" y="9" fill="{color}" font-size="5" text-anchor="middle" font-weight="600">Get ΔK</text>
# <text x="84" y="17" fill="#64748b" font-size="4" text-anchor="middle">stress intensity</text>

# <text x="112" y="12" fill="{color}" font-size="8">-></text>

# <rect x="120" y="0" width="48" height="22" rx="3" fill="{GREEN}20" stroke="{GREEN}"/>
# <text x="144" y="9" fill="{GREEN}" font-size="5" text-anchor="middle" font-weight="600">Δa</text>
# <text x="144" y="17" fill="#64748b" font-size="4" text-anchor="middle">crack grows</text>
# </g>

# <!-- Steps -->
# <text x="10" y="54" fill="#374151" font-size="5">For each of the {n_bins} bins:</text>
# <text x="14" y="65" fill="#374151" font-size="5">1. Convert stress (σ) -> stress intensity (ΔK)</text>
# <text x="14" y="76" fill="#374151" font-size="5">2. Calculate crack growth per cycle</text>
# <text x="14" y="87" fill="#374151" font-size="5">3. Multiply by N cycles in that bin</text>
# <text x="14" y="98" fill="#374151" font-size="5">4. Sum all bins = total yearly growth</text>

# <!-- Key values -->
# <line x1="10" y1="106" x2="{w-10}" y2="106" stroke="#e2e8f0"/>
# <text x="10" y="118" fill="#64748b" font-size="5">Total cycles/year: <tspan fill="{color}" font-weight="700">{cycles_str}</tspan></text>
# <text x="10" y="130" fill="#64748b" font-size="5">Highest stress: <tspan fill="{color}" font-weight="700">{max_stress:.0f} MPa</tspan> (most damage)</text>

# </g>'''
#     return svg, b


# # =======================================================================
# # Z0 COMPACT VERSIONS
# # =======================================================================

# def render_zone_depth_compact(cx: int, y: int, w: int, h: int, color: str,
#                                zone: str, depth: int) -> Tuple[str, Bounds]:
#     """Zone/depth for Z0 - separate rows."""
#     x = cx - w // 2
#     b = Bounds(x, y, w, h)
    
#     zones = ['A', 'B', 'C', 'D', 'E']
#     depths = [1000, 3000, 5000, 7000]
    
#     # Zone pills - centered
#     zone_pills = ''
#     zone_pw = 26
#     zone_gap = 4
#     zone_total = len(zones) * zone_pw + (len(zones)-1) * zone_gap
#     zone_start = (w - zone_total) // 2
#     for i, z in enumerate(zones):
#         px = zone_start + i * (zone_pw + zone_gap)
#         sel = str(z).upper() == str(zone).upper()
#         fill = color if sel else 'white'
#         tc = 'white' if sel else '#94a3b8'
#         stroke = color if sel else '#e2e8f0'
#         zone_pills += f'<rect x="{px}" y="18" width="{zone_pw}" height="18" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
#         zone_pills += f'<text x="{px + zone_pw//2}" y="30" fill="{tc}" font-size="9" text-anchor="middle" font-weight="600">{z}</text>'
    
#     # Depth pills - centered
#     depth_pills = ''
#     depth_pw = 34
#     depth_gap = 4
#     depth_total = len(depths) * depth_pw + (len(depths)-1) * depth_gap
#     depth_start = (w - depth_total) // 2
#     for i, d in enumerate(depths):
#         px = depth_start + i * (depth_pw + depth_gap)
#         sel = d == depth
#         fill = color if sel else 'white'
#         tc = 'white' if sel else '#94a3b8'
#         stroke = color if sel else '#e2e8f0'
#         depth_pills += f'<rect x="{px}" y="54" width="{depth_pw}" height="18" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
#         depth_pills += f'<text x="{px + depth_pw//2}" y="66" fill="{tc}" font-size="7" text-anchor="middle" font-weight="600">{d//1000}k\'</text>'
    
#     svg = f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

# <text x="{w//2}" y="12" fill="{color}" font-size="7" text-anchor="middle" font-weight="600">Zone</text>
# {zone_pills}

# <text x="{w//2}" y="48" fill="{color}" font-size="7" text-anchor="middle" font-weight="600">Depth (ft)</text>
# {depth_pills}

# </g>'''
#     return svg, b


# def render_viv_wm_compact(cx: int, y: int, w: int, h: int, color: str) -> Tuple[str, Bounds]:
#     """Compact VIV + WM explanation for Z0."""
#     x = cx - w // 2
#     b = Bounds(x, y, w, h)
    
#     svg = f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

# <text x="{w//2}" y="14" fill="{color}" font-size="7" text-anchor="middle" font-weight="600">Two Loading Sources</text>

# <!-- VIV -->
# <rect x="8" y="22" width="76" height="44" rx="4" fill="{CYAN}10" stroke="{CYAN}"/>
# <text x="46" y="36" fill="{CYAN}" font-size="7" text-anchor="middle" font-weight="700">VIV</text>
# <text x="46" y="48" fill="#64748b" font-size="5" text-anchor="middle">Current -> vibration</text>
# <text x="46" y="58" fill="{CYAN}" font-size="5" text-anchor="middle">High freq · Low σ</text>

# <!-- WM -->
# <rect x="92" y="22" width="76" height="44" rx="4" fill="{BLUE}10" stroke="{BLUE}"/>
# <text x="130" y="36" fill="{BLUE}" font-size="7" text-anchor="middle" font-weight="700">Wave Motion</text>
# <text x="130" y="48" fill="#64748b" font-size="5" text-anchor="middle">Waves -> bending</text>
# <text x="130" y="58" fill="{BLUE}" font-size="5" text-anchor="middle">Low freq · High σ</text>

# </g>'''
#     return svg, b


# def render_histogram_compact(cx: int, y: int, w: int, h: int, color: str,
#                               cycles: float, n_bins: int, max_stress: float) -> Tuple[str, Bounds]:
#     """Compact histogram visual for Z0."""
#     x = cx - w // 2
#     b = Bounds(x, y, w, h)
    
#     cycles_str = f"{cycles:.1e}" if cycles > 0 else "-"
    
#     svg = f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

# <text x="{w//2}" y="14" fill="{color}" font-size="7" text-anchor="middle" font-weight="600">Combined Histogram</text>

# <!-- Mini histogram -->
# <g transform="translate(10, 22)">
# <rect x="0" y="20" width="22" height="30" rx="2" fill="{color}" opacity="0.8"/>
# <rect x="26" y="28" width="22" height="22" rx="2" fill="{color}" opacity="0.6"/>
# <rect x="52" y="36" width="22" height="14" rx="2" fill="{color}" opacity="0.45"/>
# <rect x="78" y="42" width="22" height="8" rx="2" fill="{color}" opacity="0.3"/>
# <rect x="104" y="46" width="22" height="4" rx="2" fill="{color}" opacity="0.2"/>
# <line x1="0" y1="50" x2="126" y2="50" stroke="#94a3b8" stroke-width="1"/>
# <text x="0" y="62" fill="#64748b" font-size="4">low σ</text>
# <text x="110" y="62" fill="#64748b" font-size="4">high σ</text>
# </g>

# <!-- Values -->
# <text x="150" y="36" fill="#374151" font-size="6">{n_bins} bins</text>
# <text x="150" y="50" fill="{color}" font-size="8" font-weight="700">{cycles_str}</text>
# <text x="150" y="60" fill="#64748b" font-size="5">cycles/yr</text>

# </g>'''
#     return svg, b


# def render_output_compact(cx: int, y: int, w: int, h: int, color: str,
#                           cycles: float, max_stress: float) -> Tuple[str, Bounds]:
#     """Compact output for Z0."""
#     x = cx - w // 2
#     b = Bounds(x, y, w, h)
    
#     cycles_str = f"{cycles:.1e}" if cycles > 0 else "-"
    
#     svg = f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="8" fill="{color}10" stroke="{color}" stroke-width="2"/>

# <text x="{w//2}" y="16" fill="{color}" font-size="7" text-anchor="middle" font-weight="700">-> Feeds into Crack Growth</text>

# <text x="14" y="34" fill="#374151" font-size="5">Each stress bin -> ΔK -> crack growth per cycle</text>
# <text x="14" y="48" fill="#374151" font-size="5">Sum across all bins = yearly crack growth</text>

# <text x="14" y="66" fill="#64748b" font-size="5">Total: <tspan fill="{color}" font-weight="700">{cycles_str}</tspan> cycles/yr</text>
# <text x="14" y="78" fill="#64748b" font-size="5">σ_max: <tspan fill="{color}" font-weight="700">{max_stress:.0f} MPa</tspan></text>

# </g>'''
#     return svg, b


# # =======================================================================
# # COLUMN RENDERERS
# # =======================================================================

# def histogram_col_z0(data: Dict) -> str:
#     """Histogram column - Z0 COMPACT but informative."""
#     layers = Layers()
#     cx = INPUT_COL_WIDTH_NEW // 2
    
#     zone = str(data.get('zone', 'A'))
#     depth = data.get('depth', 5000)
#     cycles = data.get('total_cycles', 1.24e7)
#     n_bins = data.get('n_bins', 87)
#     max_stress = data.get('max_stress', 312)
    
#     header = f'''
# <text x="{cx}" y="0" fill="{AMBER}" font-size="11" font-weight="700" text-anchor="middle">⑥ LOADING DATA</text>
# <text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">Fatigue histogram</text>
# '''
    
#     y = 40
    
#     # Card 1: Zone/depth (separate rows)
#     svg, sel = render_zone_depth_compact(cx, y, 178, 78, AMBER, zone, depth)
#     layers.add_elem(svg)
#     y = sel.bottom + 22
    
#     # Card 2: VIV + WM compact
#     svg, sources = render_viv_wm_compact(cx, y, 178, 72, AMBER)
#     layers.add_elem(svg)
#     conn_arrow(layers, cx, sel.bottom, sources.top, AMBER)
#     y = sources.bottom + 22
    
#     # Card 3: Histogram visual
#     svg, hist = render_histogram_compact(cx, y, 178, 72, AMBER, cycles, n_bins, max_stress)
#     layers.add_elem(svg)
#     conn_arrow(layers, cx, sources.bottom, hist.top, AMBER)
#     y = hist.bottom + 22
    
#     # Card 4: Output summary
#     svg, out = render_output_compact(cx, y, 178, 88, GREEN, cycles, max_stress)
#     layers.add_elem(svg)
#     conn_arrow(layers, cx, hist.bottom, out.top, GREEN)
    
#     # End arrow
#     end_y = out.bottom + 30
#     add_dot(layers, cx, out.bottom, GREEN)
#     layers.add_conn('\n'.join([
#         line_v(cx, out.bottom + CONN_R, end_y - ARROW_H, GREEN),
#         arrow_down(cx, end_y, GREEN),
#     ]), True)
#     layers.add_label(f'<text x="{cx + 12}" y="{end_y + 5}" fill="{GREEN}" font-size="8">-> K calc</text>')
    
#     return header + layers.render()


# def histogram_col_z1(data: Dict) -> str:
#     """Histogram column - Z1 DETAILED with full explanations."""
#     layers = Layers()
#     cx = INPUT_COL_WIDTH_NEW // 2
    
#     zone = str(data.get('zone', 'A'))
#     depth = data.get('depth', 5000)
#     cycles = data.get('total_cycles', 1.24e7)
#     n_bins = data.get('n_bins', 87)
#     max_stress = data.get('max_stress', 312)
    
#     header = f'''
# <text x="{cx}" y="0" fill="{AMBER}" font-size="11" font-weight="700" text-anchor="middle">⑥ LOADING DATA</text>
# <text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">What stresses does the riser see?</text>
# '''
    
#     y = 38
    
#     # Card 1: Zone/depth selector (A-E, separate rows)
#     svg, sel = render_zone_depth_selector(cx, y, 180, 98, AMBER, zone, depth)
#     layers.add_elem(svg)
#     y = sel.bottom + 20
    
#     # Card 2: What is stress and cycles? (VIV visual)
#     svg, stress = render_what_is_stress_cycle(cx, y, 180, 152, AMBER)
#     layers.add_elem(svg)
#     conn_arrow(layers, cx, sel.bottom, stress.top, AMBER)
#     y = stress.bottom + 18
    
#     # Card 3: Why does this matter?
#     svg, why = render_why_matters(cx, y, 180, 90, RED)
#     layers.add_elem(svg)
#     conn_arrow(layers, cx, stress.bottom, why.top, AMBER)
#     y = why.bottom + 18
    
#     # Card 4: Data sources (VIV + WM)
#     svg, sources = render_data_sources(cx, y, 180, 96, AMBER)
#     layers.add_elem(svg)
#     conn_arrow(layers, cx, why.bottom, sources.top, AMBER)
#     y = sources.bottom + 18
    
#     # Card 5: Raw data format
#     svg, raw = render_raw_data_format(cx, y, 180, 120, AMBER)
#     layers.add_elem(svg)
#     conn_arrow(layers, cx, sources.bottom, raw.top, AMBER)
#     y = raw.bottom + 18
    
#     # Card 5b: Binning explanation
#     svg, bins = render_binning_explanation(cx, y, 180, 145, AMBER)
#     layers.add_elem(svg)
#     conn_arrow(layers, cx, raw.bottom, bins.top, AMBER)
#     y = bins.bottom + 18
    
#     # Card 6: How it's used (fits in bounds)
#     svg, used = render_how_used(cx, y, 180, 140, GREEN, cycles, n_bins, max_stress)
#     layers.add_elem(svg)
#     conn_arrow(layers, cx, bins.bottom, used.top, GREEN)
    
#     # End arrow
#     end_y = used.bottom + 28
#     add_dot(layers, cx, used.bottom, GREEN)
#     layers.add_conn('\n'.join([
#         line_v(cx, used.bottom + CONN_R, end_y - ARROW_H, GREEN),
#         arrow_down(cx, end_y, GREEN),
#     ]), True)
#     layers.add_label(f'<text x="{cx + 12}" y="{end_y + 5}" fill="{GREEN}" font-size="8">-> next column</text>')
    
#     return header + layers.render()


# def histogram_section(data: Dict[str, Any]) -> str:
#     """Generate histogram column with both zoom layers."""
#     col_z0 = histogram_col_z0(data)
#     col_z1 = histogram_col_z1(data)
    
#     return f'''
# <g class="histogram-column" transform="translate({INPUT_COL6_X}, {INPUT_CONTENT_Y})">
#     <g class="zoom-1-only">{col_z0}</g>
#     <g class="zoom-2">{col_z1}</g>
# </g>
# '''



"""
Column 6: HISTOGRAM - Beginner-Friendly Educational Version

Z0 = Compact but informative overview
Z1 = Detailed with full explanations
"""

from typing import Dict, Any, Tuple
from .layout import (
    INPUT_COL6_X, INPUT_COL_WIDTH_NEW, INPUT_CONTENT_Y,
    GAP, CORNER_R, CONN_R, ARROW_H, PAD, PAD_SM,
    HEADER_HEIGHT, Bounds, DiamondBounds,
)
from .flow import (
    Layers,
    line_v, line_h, arrow_down, corner_dr, corner_dl,
    AMBER, CYAN, BLUE, GREEN, GRAY, RED, PURPLE,
)


def add_dot(layers: Layers, x: int, y: int, color: str):
    layers.dots.append(f'<circle cx="{x}" cy="{y}" r="{CONN_R}" fill="{color}"/>')

def conn_arrow(layers: Layers, x: int, y1: int, y2: int, color: str):
    add_dot(layers, x, y1, color)
    layers.add_conn('\n'.join([
        line_v(x, y1 + CONN_R, y2 - ARROW_H, color),
        arrow_down(x, y2, color),
    ]), True)


# =======================================================================
# CARD 1: Zone/Depth Selector - Zones A-E on separate rows
# =======================================================================

def render_zone_depth_selector(cx: int, y: int, w: int, h: int, color: str,
                                zone: str, depth: int) -> Tuple[str, Bounds]:
    """Zone A-E and Depth on separate rows."""
    x = cx - w // 2
    b = Bounds(x, y, w, h)
    
    zones = ['A', 'B', 'C', 'D', 'E']
    depths = [1000, 3000, 5000, 7000]
    
    # Zone pills - centered
    zone_pills = ''
    zone_pw = 28
    zone_gap = 4
    zone_total = len(zones) * zone_pw + (len(zones)-1) * zone_gap
    zone_start = (w - zone_total) // 2
    for i, z in enumerate(zones):
        px = zone_start + i * (zone_pw + zone_gap)
        sel = str(z).upper() == str(zone).upper()
        fill = color if sel else 'white'
        tc = 'white' if sel else '#94a3b8'
        stroke = color if sel else '#e2e8f0'
        zone_pills += f'<rect x="{px}" y="26" width="{zone_pw}" height="20" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
        zone_pills += f'<text x="{px + zone_pw//2}" y="40" fill="{tc}" font-size="10" text-anchor="middle" font-weight="600">{z}</text>'
    
    # Depth pills - centered
    depth_pills = ''
    depth_pw = 38
    depth_gap = 4
    depth_total = len(depths) * depth_pw + (len(depths)-1) * depth_gap
    depth_start = (w - depth_total) // 2
    for i, d in enumerate(depths):
        px = depth_start + i * (depth_pw + depth_gap)
        sel = d == depth
        fill = color if sel else 'white'
        tc = 'white' if sel else '#94a3b8'
        stroke = color if sel else '#e2e8f0'
        depth_pills += f'<rect x="{px}" y="70" width="{depth_pw}" height="20" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
        depth_pills += f'<text x="{px + depth_pw//2}" y="84" fill="{tc}" font-size="8" text-anchor="middle" font-weight="600">{d//1000}k\'</text>'
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

<text x="{w//2}" y="16" fill="{color}" font-size="8" text-anchor="middle" font-weight="600">Fatigue Zone</text>
{zone_pills}

<text x="{w//2}" y="62" fill="{color}" font-size="8" text-anchor="middle" font-weight="600">Water Depth (ft)</text>
{depth_pills}

</g>'''
    return svg, b


# =======================================================================
# CARD 2: What is stress/cycle - VIV visual (current + vortex shedding)
# =======================================================================

def render_what_is_stress_cycle(cx: int, y: int, w: int, h: int, color: str) -> Tuple[str, Bounds]:
    """VIV visualization - current past riser causing oscillation."""
    x = cx - w // 2
    b = Bounds(x, y, w, h)
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

<!-- Header -->
<rect width="{w}" height="18" rx="8" fill="{color}"/>
<rect y="12" width="{w}" height="6" fill="{color}"/>
<text x="{w//2}" y="13" fill="white" font-size="7" text-anchor="middle" font-weight="600">What happens to the riser?</text>

<!-- VIV Visualization: Current flowing past vertical riser -->
<g transform="translate(10, 24)">

<!-- Current flow arrows (horizontal) -->
<text x="0" y="8" fill="{CYAN}" font-size="5" font-weight="600">Current</text>
<path d="M 5 14 L 22 14" stroke="{CYAN}" stroke-width="1.5"/>
<polygon points="22,14 18,11 18,17" fill="{CYAN}"/>
<path d="M 5 26 L 22 26" stroke="{CYAN}" stroke-width="1.5"/>
<polygon points="22,26 18,23 18,29" fill="{CYAN}"/>
<path d="M 5 38 L 22 38" stroke="{CYAN}" stroke-width="1.5"/>
<polygon points="22,38 18,35 18,41" fill="{CYAN}"/>

<!-- Riser (vertical pipe) -->
<rect x="28" y="4" width="12" height="48" rx="4" fill="#cbd5e1" stroke="#94a3b8" stroke-width="1"/>
<text x="34" y="60" fill="#64748b" font-size="5" text-anchor="middle">riser</text>

<!-- Vortices behind riser -->
<ellipse cx="52" cy="16" rx="6" ry="5" fill="none" stroke="{CYAN}" stroke-width="1" stroke-dasharray="2,2" opacity="0.7"/>
<ellipse cx="58" cy="30" rx="5" ry="4" fill="none" stroke="{CYAN}" stroke-width="1" stroke-dasharray="2,2" opacity="0.5"/>
<ellipse cx="52" cy="42" rx="6" ry="5" fill="none" stroke="{CYAN}" stroke-width="1" stroke-dasharray="2,2" opacity="0.4"/>
<text x="55" y="54" fill="{CYAN}" font-size="4">vortices</text>

<!-- Oscillation arrows (perpendicular to flow) -->
<path d="M 70 20 L 70 10" stroke="{color}" stroke-width="2"/>
<polygon points="70,10 67,14 73,14" fill="{color}"/>
<path d="M 70 32 L 70 42" stroke="{color}" stroke-width="2"/>
<polygon points="70,42 67,38 73,38" fill="{color}"/>
<text x="82" y="22" fill="{color}" font-size="5" font-weight="600">Riser</text>
<text x="82" y="30" fill="{color}" font-size="5" font-weight="600">oscillates</text>
<text x="82" y="38" fill="#64748b" font-size="4">↕ perpendicular</text>
<text x="82" y="46" fill="#64748b" font-size="4">to current</text>

<!-- Cycle explanation -->
<g transform="translate(105, 0)">
<rect x="0" y="4" width="58" height="50" rx="4" fill="#fef3c7" stroke="#fcd34d"/>
<text x="29" y="16" fill="#92400e" font-size="5" text-anchor="middle" font-weight="600">1 cycle =</text>
<text x="29" y="26" fill="#78350f" font-size="5" text-anchor="middle">oscillate up</text>
<text x="29" y="34" fill="#78350f" font-size="5" text-anchor="middle">+ back down</text>
<text x="29" y="46" fill="#92400e" font-size="5" text-anchor="middle" font-weight="600">millions/year!</text>
</g>

</g>

<!-- Sigma definition -->
<rect x="8" y="86" width="{w-16}" height="28" rx="4" fill="#fef3c7"/>
<text x="14" y="100" fill="#92400e" font-size="6" font-weight="700">σ (sigma) = Stress</text>
<text x="14" y="110" fill="#78350f" font-size="5">How hard each oscillation strains the metal (MPa)</text>

<!-- N definition -->
<rect x="8" y="118" width="{w-16}" height="28" rx="4" fill="#dbeafe"/>
<text x="14" y="132" fill="#1e40af" font-size="6" font-weight="700">N = Number of cycles per year</text>
<text x="14" y="142" fill="#1e3a8a" font-size="5">Total oscillations from VIV + wave motion</text>

</g>'''
    return svg, b


# =======================================================================
# CARD 3: Why matters - Compact crack visualization
# =======================================================================

def render_why_matters(cx: int, y: int, w: int, h: int, color: str) -> Tuple[str, Bounds]:
    """Compact crack growth visualization."""
    x = cx - w // 2
    b = Bounds(x, y, w, h)
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="8" fill="#fef2f2" stroke="{RED}" stroke-width="1.5"/>

<text x="{w//2}" y="14" fill="{RED}" font-size="7" text-anchor="middle" font-weight="700">Why does this matter?</text>

<!-- Compact crack growing visualization -->
<g transform="translate(10, 22)">
<!-- Small crack -->
<rect x="0" y="2" width="30" height="16" rx="2" fill="#d1d5db" stroke="#9ca3af" stroke-width="1"/>
<path d="M 15 2 L 15 7" stroke="{RED}" stroke-width="2" stroke-linecap="round"/>
<text x="15" y="28" fill="#64748b" font-size="5" text-anchor="middle">small</text>

<!-- Arrow with cycles -->
<text x="40" y="8" fill="{color}" font-size="6" font-weight="600">1000×</text>
<text x="44" y="16" fill="{color}" font-size="8">-></text>

<!-- Medium crack -->
<rect x="60" y="2" width="30" height="16" rx="2" fill="#d1d5db" stroke="#9ca3af" stroke-width="1"/>
<path d="M 75 2 L 75 10" stroke="{RED}" stroke-width="2" stroke-linecap="round"/>
<text x="75" y="28" fill="#64748b" font-size="5" text-anchor="middle">bigger</text>

<!-- Arrow -->
<text x="100" y="8" fill="{color}" font-size="6" font-weight="600">1000×</text>
<text x="104" y="16" fill="{color}" font-size="8">-></text>

<!-- Large crack / failure -->
<rect x="120" y="2" width="30" height="16" rx="2" fill="#fecaca" stroke="{RED}" stroke-width="1"/>
<path d="M 135 2 L 135 14" stroke="{RED}" stroke-width="2.5" stroke-linecap="round"/>
<text x="135" y="28" fill="{RED}" font-size="5" text-anchor="middle" font-weight="600">failure!</text>
</g>

<!-- Explanation text -->
<text x="10" y="58" fill="#7f1d1d" font-size="5.5">Each cycle grows the crack a tiny bit</text>
<text x="10" y="70" fill="#7f1d1d" font-size="5.5">Higher stress (σ) = faster crack growth</text>
<text x="10" y="82" fill="#7f1d1d" font-size="5.5">More cycles (N) = more total growth</text>

</g>'''
    return svg, b


# =======================================================================
# CARD 4: Data sources (unchanged)
# =======================================================================

def render_data_sources(cx: int, y: int, w: int, h: int, color: str) -> Tuple[str, Bounds]:
    """Shows where loading data comes from."""
    x = cx - w // 2
    b = Bounds(x, y, w, h)
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

<text x="{w//2}" y="14" fill="{color}" font-size="7" text-anchor="middle" font-weight="700">Two sources of loading data</text>

<!-- VIV -->
<rect x="8" y="22" width="78" height="50" rx="4" fill="{CYAN}10" stroke="{CYAN}"/>
<text x="47" y="34" fill="{CYAN}" font-size="6" text-anchor="middle" font-weight="700">VIV</text>
<text x="47" y="44" fill="#64748b" font-size="4.5" text-anchor="middle">Ocean currents make</text>
<text x="47" y="52" fill="#64748b" font-size="4.5" text-anchor="middle">pipe vibrate</text>
<text x="47" y="62" fill="{CYAN}" font-size="4.5" text-anchor="middle">High frequency</text>
<text x="47" y="70" fill="{CYAN}" font-size="4.5" text-anchor="middle">Low stress</text>

<!-- WM -->
<rect x="92" y="22" width="78" height="50" rx="4" fill="{BLUE}10" stroke="{BLUE}"/>
<text x="131" y="34" fill="{BLUE}" font-size="6" text-anchor="middle" font-weight="700">Wave Motion</text>
<text x="131" y="44" fill="#64748b" font-size="4.5" text-anchor="middle">Surface waves bend</text>
<text x="131" y="52" fill="#64748b" font-size="4.5" text-anchor="middle">the riser</text>
<text x="131" y="62" fill="{BLUE}" font-size="4.5" text-anchor="middle">Low frequency</text>
<text x="131" y="70" fill="{BLUE}" font-size="4.5" text-anchor="middle">High stress</text>

<!-- Combined -->
<text x="{w//2}" y="86" fill="#64748b" font-size="5" text-anchor="middle">Both are combined for analysis</text>

</g>'''
    return svg, b


# =======================================================================
# CARD 5: Raw data format (unchanged)
# =======================================================================

def render_raw_data_format(cx: int, y: int, w: int, h: int, color: str) -> Tuple[str, Bounds]:
    """Shows what the raw CSV data looks like."""
    x = cx - w // 2
    b = Bounds(x, y, w, h)
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

<text x="{w//2}" y="14" fill="{color}" font-size="7" text-anchor="middle" font-weight="700">Raw data format (CSV file)</text>

<!-- Example table -->
<rect x="20" y="22" width="{w-40}" height="58" rx="4" fill="#f8fafc" stroke="#e2e8f0"/>

<!-- Headers -->
<text x="50" y="36" fill="{color}" font-size="6" font-weight="700">σ (MPa)</text>
<text x="115" y="36" fill="{color}" font-size="6" font-weight="700">N</text>
<line x1="20" y1="40" x2="{w-20}" y2="40" stroke="#e2e8f0"/>

<!-- Data rows -->
<text x="50" y="52" fill="#374151" font-size="6" text-anchor="middle">50</text>
<text x="115" y="52" fill="#374151" font-size="6" text-anchor="middle">1,200,000</text>

<text x="50" y="64" fill="#374151" font-size="6" text-anchor="middle">150</text>
<text x="115" y="64" fill="#374151" font-size="6" text-anchor="middle">45,000</text>

<text x="50" y="76" fill="#374151" font-size="6" text-anchor="middle">280</text>
<text x="115" y="76" fill="#374151" font-size="6" text-anchor="middle">890</text>

<!-- Annotations -->
<path d="M 30 52 L 20 52 L 20 76 L 30 76" stroke="{color}" stroke-width="1" fill="none"/>
<text x="8" y="66" fill="{color}" font-size="4" text-anchor="middle" transform="rotate(-90, 8, 66)">stress levels</text>

<path d="M 135 52 L 145 52 L 145 76 L 135 76" stroke="{color}" stroke-width="1" fill="none"/>
<text x="157" y="66" fill="{color}" font-size="4" text-anchor="middle" transform="rotate(90, 157, 66)">cycles/year</text>

<!-- Insight callout -->
<rect x="10" y="86" width="{w-20}" height="28" rx="4" fill="#ecfdf5" stroke="#10b981"/>
<text x="16" y="98" fill="#065f46" font-size="5" font-weight="600">💡 Notice: Low stress happens millions of times</text>
<text x="16" y="108" fill="#047857" font-size="5">High stress only happens hundreds of times</text>

</g>'''
    return svg, b


# =======================================================================
# CARD 5b: Binning explanation (unchanged)
# =======================================================================

def render_binning_explanation(cx: int, y: int, w: int, h: int, color: str) -> Tuple[str, Bounds]:
    """Explains binning with visual example."""
    x = cx - w // 2
    b = Bounds(x, y, w, h)
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

<text x="{w//2}" y="14" fill="{color}" font-size="7" text-anchor="middle" font-weight="700">Organizing into "bins"</text>

<!-- Why bins? -->
<text x="10" y="28" fill="#64748b" font-size="5">Raw data has many different σ values (52, 53, 54...)</text>
<text x="10" y="38" fill="#64748b" font-size="5">We group similar values together for easier calculation</text>

<!-- Visual: stress range divided into bins -->
<g transform="translate(10, 46)">
<!-- Axis -->
<line x1="0" y1="30" x2="158" y2="30" stroke="#94a3b8" stroke-width="1"/>
<text x="0" y="42" fill="#64748b" font-size="4">0</text>
<text x="75" y="42" fill="#64748b" font-size="4">150</text>
<text x="150" y="42" fill="#64748b" font-size="4">300 MPa</text>

<!-- Bins with bars -->
<rect x="2" y="6" width="30" height="24" rx="2" fill="{color}" opacity="0.8"/>
<rect x="34" y="12" width="30" height="18" rx="2" fill="{color}" opacity="0.6"/>
<rect x="66" y="18" width="30" height="12" rx="2" fill="{color}" opacity="0.45"/>
<rect x="98" y="22" width="30" height="8" rx="2" fill="{color}" opacity="0.3"/>
<rect x="130" y="26" width="28" height="4" rx="2" fill="{color}" opacity="0.2"/>

<!-- Bin labels -->
<text x="17" y="4" fill="{color}" font-size="4" text-anchor="middle">bin 1</text>
<text x="49" y="10" fill="{color}" font-size="4" text-anchor="middle">bin 2</text>
<text x="145" y="24" fill="{color}" font-size="4" text-anchor="middle">bin n</text>
</g>

<!-- Explanation -->
<text x="10" y="100" fill="#374151" font-size="5.5">Each bin covers a stress range (e.g., 0-50 MPa)</text>
<text x="10" y="112" fill="#374151" font-size="5.5">Bar height = total cycles in that range</text>
<text x="10" y="124" fill="#374151" font-size="5.5">Tall bars on left = many low-stress cycles</text>
<text x="10" y="136" fill="#374151" font-size="5.5">Short bars on right = few high-stress cycles</text>

</g>'''
    return svg, b


# =======================================================================
# CARD 6: How used - Fixed to fit within bounds
# =======================================================================

def render_how_used(cx: int, y: int, w: int, h: int, color: str, 
                    cycles: float, n_bins: int, max_stress: float) -> Tuple[str, Bounds]:
    """Shows how histogram feeds into crack growth - fits in card."""
    x = cx - w // 2
    b = Bounds(x, y, w, h)
    
    cycles_str = f"{cycles:.1e}" if cycles > 0 else "-"
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="8" fill="{color}10" stroke="{color}" stroke-width="2"/>

<text x="{w//2}" y="14" fill="{color}" font-size="7" text-anchor="middle" font-weight="700">How is this used for crack growth?</text>

<!-- Process flow - compact -->
<g transform="translate(8, 22)">
<rect x="0" y="0" width="48" height="22" rx="3" fill="white" stroke="{color}"/>
<text x="24" y="9" fill="{color}" font-size="5" text-anchor="middle" font-weight="600">Each bin</text>
<text x="24" y="17" fill="#64748b" font-size="4" text-anchor="middle">σ=100, N=50k</text>

<text x="52" y="12" fill="{color}" font-size="8">-></text>

<rect x="60" y="0" width="48" height="22" rx="3" fill="white" stroke="{color}"/>
<text x="84" y="9" fill="{color}" font-size="5" text-anchor="middle" font-weight="600">Get ΔK</text>
<text x="84" y="17" fill="#64748b" font-size="4" text-anchor="middle">stress intensity</text>

<text x="112" y="12" fill="{color}" font-size="8">-></text>

<rect x="120" y="0" width="48" height="22" rx="3" fill="{GREEN}20" stroke="{GREEN}"/>
<text x="144" y="9" fill="{GREEN}" font-size="5" text-anchor="middle" font-weight="600">Δa</text>
<text x="144" y="17" fill="#64748b" font-size="4" text-anchor="middle">crack grows</text>
</g>

<!-- Steps -->
<text x="10" y="54" fill="#374151" font-size="5">For each of the {n_bins} bins:</text>
<text x="14" y="65" fill="#374151" font-size="5">1. Convert stress (σ) -> stress intensity (ΔK)</text>
<text x="14" y="76" fill="#374151" font-size="5">2. Calculate crack growth per cycle</text>
<text x="14" y="87" fill="#374151" font-size="5">3. Multiply by N cycles in that bin</text>
<text x="14" y="98" fill="#374151" font-size="5">4. Sum all bins = total yearly growth</text>

<!-- Key values -->
<line x1="10" y1="106" x2="{w-10}" y2="106" stroke="#e2e8f0"/>
<text x="10" y="118" fill="#64748b" font-size="5">Total cycles/year: <tspan fill="{color}" font-weight="700">{cycles_str}</tspan></text>
<text x="10" y="130" fill="#64748b" font-size="5">Highest stress: <tspan fill="{color}" font-weight="700">{max_stress:.0f} MPa</tspan> (most damage)</text>

</g>'''
    return svg, b


# =======================================================================
# Z0 COMPACT VERSIONS
# =======================================================================

def render_zone_depth_compact(cx: int, y: int, w: int, h: int, color: str,
                               zone: str, depth: int) -> Tuple[str, Bounds]:
    """Zone/depth for Z0 - separate rows."""
    x = cx - w // 2
    b = Bounds(x, y, w, h)
    
    zones = ['A', 'B', 'C', 'D', 'E']
    depths = [1000, 3000, 5000, 7000]
    
    # Zone pills - centered
    zone_pills = ''
    zone_pw = 26
    zone_gap = 4
    zone_total = len(zones) * zone_pw + (len(zones)-1) * zone_gap
    zone_start = (w - zone_total) // 2
    for i, z in enumerate(zones):
        px = zone_start + i * (zone_pw + zone_gap)
        sel = str(z).upper() == str(zone).upper()
        fill = color if sel else 'white'
        tc = 'white' if sel else '#94a3b8'
        stroke = color if sel else '#e2e8f0'
        zone_pills += f'<rect x="{px}" y="18" width="{zone_pw}" height="18" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
        zone_pills += f'<text x="{px + zone_pw//2}" y="30" fill="{tc}" font-size="9" text-anchor="middle" font-weight="600">{z}</text>'
    
    # Depth pills - centered
    depth_pills = ''
    depth_pw = 34
    depth_gap = 4
    depth_total = len(depths) * depth_pw + (len(depths)-1) * depth_gap
    depth_start = (w - depth_total) // 2
    for i, d in enumerate(depths):
        px = depth_start + i * (depth_pw + depth_gap)
        sel = d == depth
        fill = color if sel else 'white'
        tc = 'white' if sel else '#94a3b8'
        stroke = color if sel else '#e2e8f0'
        depth_pills += f'<rect x="{px}" y="54" width="{depth_pw}" height="18" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
        depth_pills += f'<text x="{px + depth_pw//2}" y="66" fill="{tc}" font-size="7" text-anchor="middle" font-weight="600">{d//1000}k\'</text>'
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

<text x="{w//2}" y="12" fill="{color}" font-size="7" text-anchor="middle" font-weight="600">Zone</text>
{zone_pills}

<text x="{w//2}" y="48" fill="{color}" font-size="7" text-anchor="middle" font-weight="600">Depth (ft)</text>
{depth_pills}

</g>'''
    return svg, b


def render_viv_wm_compact(cx: int, y: int, w: int, h: int, color: str) -> Tuple[str, Bounds]:
    """Compact VIV + WM explanation for Z0."""
    x = cx - w // 2
    b = Bounds(x, y, w, h)
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

<text x="{w//2}" y="14" fill="{color}" font-size="7" text-anchor="middle" font-weight="600">Two Loading Sources</text>

<!-- VIV -->
<rect x="8" y="22" width="76" height="44" rx="4" fill="{CYAN}10" stroke="{CYAN}"/>
<text x="46" y="36" fill="{CYAN}" font-size="7" text-anchor="middle" font-weight="700">VIV</text>
<text x="46" y="48" fill="#64748b" font-size="5" text-anchor="middle">Current -> vibration</text>
<text x="46" y="58" fill="{CYAN}" font-size="5" text-anchor="middle">High freq · Low σ</text>

<!-- WM -->
<rect x="92" y="22" width="76" height="44" rx="4" fill="{BLUE}10" stroke="{BLUE}"/>
<text x="130" y="36" fill="{BLUE}" font-size="7" text-anchor="middle" font-weight="700">Wave Motion</text>
<text x="130" y="48" fill="#64748b" font-size="5" text-anchor="middle">Waves -> bending</text>
<text x="130" y="58" fill="{BLUE}" font-size="5" text-anchor="middle">Low freq · High σ</text>

</g>'''
    return svg, b


def render_histogram_compact(cx: int, y: int, w: int, h: int, color: str,
                              cycles: float, n_bins: int, max_stress: float) -> Tuple[str, Bounds]:
    """Compact histogram visual for Z0."""
    x = cx - w // 2
    b = Bounds(x, y, w, h)
    
    cycles_str = f"{cycles:.1e}" if cycles > 0 else "-"
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="1.5"/>

<text x="{w//2}" y="14" fill="{color}" font-size="7" text-anchor="middle" font-weight="600">Combined Histogram</text>

<!-- Mini histogram with proper bounds -->
<g transform="translate(12, 24)">
<!-- Y axis -->
<line x1="0" y1="0" x2="0" y2="38" stroke="#e2e8f0" stroke-width="1"/>
<text x="-2" y="6" fill="#94a3b8" font-size="4" text-anchor="end">N</text>

<!-- Bars - heights fit within card -->
<rect x="4" y="4" width="18" height="34" rx="2" fill="{color}" opacity="0.85"/>
<rect x="26" y="12" width="18" height="26" rx="2" fill="{color}" opacity="0.7"/>
<rect x="48" y="20" width="18" height="18" rx="2" fill="{color}" opacity="0.55"/>
<rect x="70" y="26" width="18" height="12" rx="2" fill="{color}" opacity="0.4"/>
<rect x="92" y="32" width="18" height="6" rx="2" fill="{color}" opacity="0.25"/>

<!-- X axis -->
<line x1="0" y1="38" x2="114" y2="38" stroke="#e2e8f0" stroke-width="1"/>
<text x="4" y="46" fill="#94a3b8" font-size="4">low σ</text>
<text x="92" y="46" fill="#94a3b8" font-size="4">high σ</text>
</g>

<!-- Values on right side -->
<g transform="translate(138, 24)">
<text x="0" y="10" fill="#64748b" font-size="6">{n_bins} bins</text>
<text x="0" y="26" fill="{color}" font-size="9" font-weight="700">{cycles_str}</text>
<text x="0" y="38" fill="#64748b" font-size="5">cycles/yr</text>
</g>

</g>'''
    return svg, b


def render_output_compact(cx: int, y: int, w: int, h: int, color: str,
                          cycles: float, max_stress: float) -> Tuple[str, Bounds]:
    """Compact output for Z0."""
    x = cx - w // 2
    b = Bounds(x, y, w, h)
    
    cycles_str = f"{cycles:.1e}" if cycles > 0 else "-"
    
    svg = f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="8" fill="{color}10" stroke="{color}" stroke-width="2"/>

<text x="{w//2}" y="16" fill="{color}" font-size="7" text-anchor="middle" font-weight="700">-> Feeds into Crack Growth</text>

<text x="14" y="34" fill="#374151" font-size="5">Each stress bin -> ΔK -> crack growth per cycle</text>
<text x="14" y="48" fill="#374151" font-size="5">Sum across all bins = yearly crack growth</text>

<text x="14" y="66" fill="#64748b" font-size="5">Total: <tspan fill="{color}" font-weight="700">{cycles_str}</tspan> cycles/yr</text>
<text x="14" y="78" fill="#64748b" font-size="5">σ_max: <tspan fill="{color}" font-weight="700">{max_stress:.0f} MPa</tspan></text>

</g>'''
    return svg, b


# =======================================================================
# COLUMN RENDERERS
# =======================================================================

def histogram_col_z0(data: Dict) -> str:
    """Histogram column - Z0 COMPACT but informative."""
    layers = Layers()
    cx = INPUT_COL_WIDTH_NEW // 2
    
    zone = str(data.get('zone', 'A'))
    depth = data.get('depth', 5000)
    cycles = data.get('total_cycles', 1.24e7)
    n_bins = data.get('n_bins', 87)
    max_stress = data.get('max_stress', 312)
    
    header = f'''
<text x="{cx}" y="0" fill="{AMBER}" font-size="11" font-weight="700" text-anchor="middle">⑥ HISTOGRAM </text>
<text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">Fatigue histogram</text>
'''
    
    y = 40
    
    # Card 1: Zone/depth (separate rows)
    svg, sel = render_zone_depth_compact(cx, y, 178, 78, AMBER, zone, depth)
    layers.add_elem(svg)
    y = sel.bottom + 22
    
    # Card 2: VIV + WM compact
    svg, sources = render_viv_wm_compact(cx, y, 178, 72, AMBER)
    layers.add_elem(svg)
    conn_arrow(layers, cx, sel.bottom, sources.top, AMBER)
    y = sources.bottom + 22
    
    # Card 3: Histogram visual
    svg, hist = render_histogram_compact(cx, y, 178, 72, AMBER, cycles, n_bins, max_stress)
    layers.add_elem(svg)
    conn_arrow(layers, cx, sources.bottom, hist.top, AMBER)
    y = hist.bottom 
    
    # Card 4: Output summary
    # svg, out = render_output_compact(cx, y, 178, 88, GREEN, cycles, max_stress)
    # layers.add_elem(svg)
    # conn_arrow(layers, cx, hist.bottom, out.top, GREEN)
    
    # End arrow
    end_y = y + 30
    add_dot(layers, cx, y, GREEN)
    layers.add_conn('\n'.join([
        line_v(cx, y + CONN_R, end_y - ARROW_H, GREEN),
        arrow_down(cx, end_y, GREEN),
    ]), True)
    layers.add_label(f'<text x="{cx + 12}" y="{end_y + 5}" fill="{GREEN}" font-size="8">-> K calc</text>')
    
    return header + layers.render()


def histogram_col_z1(data: Dict) -> str:
    """Histogram column - Z1 DETAILED with full explanations."""
    layers = Layers()
    cx = INPUT_COL_WIDTH_NEW // 2
    
    zone = str(data.get('zone', 'A'))
    depth = data.get('depth', 5000)
    cycles = data.get('total_cycles', 1.24e7)
    n_bins = data.get('n_bins', 87)
    max_stress = data.get('max_stress', 312)
    
    header = f'''
<text x="{cx}" y="0" fill="{AMBER}" font-size="11" font-weight="700" text-anchor="middle">⑥ HISTOGRAM LOADS </text>
<text x="{cx}" y="18" fill="#94a3b8" font-size="8" text-anchor="middle">What stresses does the riser see?</text>
'''
    
    y = 38
    
    # Card 1: Zone/depth selector (A-E, separate rows)
    svg, sel = render_zone_depth_selector(cx, y, 180, 98, AMBER, zone, depth)
    layers.add_elem(svg)
    y = sel.bottom + 20
    
    # Card 2: What is stress and cycles? (VIV visual)
    svg, stress = render_what_is_stress_cycle(cx, y, 180, 152, AMBER)
    layers.add_elem(svg)
    conn_arrow(layers, cx, sel.bottom, stress.top, AMBER)
    y = stress.bottom + 18
    
    # Card 3: Why does this matter?
    svg, why = render_why_matters(cx, y, 180, 90, RED)
    layers.add_elem(svg)
    conn_arrow(layers, cx, stress.bottom, why.top, AMBER)
    y = why.bottom + 18
    
    # Card 4: Data sources (VIV + WM)
    svg, sources = render_data_sources(cx, y, 180, 96, AMBER)
    layers.add_elem(svg)
    conn_arrow(layers, cx, why.bottom, sources.top, AMBER)
    y = sources.bottom + 18
    
    # Card 5: Raw data format
    svg, raw = render_raw_data_format(cx, y, 180, 120, AMBER)
    layers.add_elem(svg)
    conn_arrow(layers, cx, sources.bottom, raw.top, AMBER)
    y = raw.bottom + 18
    
    # Card 5b: Binning explanation
    svg, bins = render_binning_explanation(cx, y, 180, 145, AMBER)
    layers.add_elem(svg)
    conn_arrow(layers, cx, raw.bottom, bins.top, AMBER)
    y = bins.bottom 
    
    # Card 6: How it's used (fits in bounds)
    # svg, used = render_how_used(cx, y, 180, 140, GREEN, cycles, n_bins, max_stress)
    # layers.add_elem(svg)
    # conn_arrow(layers, cx, bins.bottom, used.top, GREEN)
    
    # End arrow
    end_y = y + 28
    add_dot(layers, cx, y, GREEN)
    layers.add_conn('\n'.join([
        line_v(cx, y + CONN_R, end_y - ARROW_H, GREEN),
        arrow_down(cx, end_y, GREEN),
    ]), True)
    layers.add_label(f'<text x="{cx + 12}" y="{end_y + 5}" fill="{GREEN}" font-size="8">-> next column</text>')

    
    return header + layers.render()


def histogram_section(data: Dict[str, Any]) -> str:
    """Generate histogram column with both zoom layers."""
    col_z0 = histogram_col_z0(data)
    col_z1 = histogram_col_z1(data)
    
    return f'''
<g class="histogram-column" transform="translate({INPUT_COL6_X}, {INPUT_CONTENT_Y})">
    <g class="zoom-1-only">{col_z0}</g>
    <g class="zoom-2">{col_z1}</g>
</g>
'''
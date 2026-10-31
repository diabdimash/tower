# """
# Main Loop Section - Calculation Pipeline

# Three-step calculation loop:
# 1. K Calculation - Stress intensity factor
# 2. FAD Check - Failure Assessment Diagram
# 3. Crack Growth - Paris law extension

# Flow: START -> K Calc -> FAD -> Safe? -> Growth -> Update -> Check -> Loop/Exit
# """

# from typing import Dict, Any, Optional
# from .layout import (
#     SECTION_MAIN_LOOP_Y,
#     PAD, PAD_SM, HEADER_HEIGHT, HEADER_HEIGHT_SM,
#     CORNER_R, ARROW_H, GAP, CONN_R,
#     Bounds,
# )
# from .flow import BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY, ORANGE


# def main_loop_section(data: Dict[str, Any]) -> str:
#     """Generate the MAIN LOOP section."""
    
#     init_a = data.get('init_a', 0.5)
#     paris = data.get('paris', {'m1': 4.30, 'm2': 3.00})
#     final_kr = data.get('final_kr', None)
#     final_lr = data.get('final_lr', None)
#     life_color = data.get('life_color', GRAY)
    
#     m1 = paris.get('m1', 4.30)
#     m2 = paris.get('m2', 3.00)
    
#     z0 = _loop_z0(init_a, m1, m2, final_kr, final_lr, life_color)
#     z1 = _loop_z1(init_a, m1, m2, final_kr, final_lr, life_color)
    
#     return f'''
# <g class="main-loop-section" transform="translate(30, {SECTION_MAIN_LOOP_Y})">
#     <g class="zoom-1-only">
#         {z0}
#     </g>
    
#     <g class="zoom-2">
#         {z1}
#     </g>
# </g>
# '''


# def _loop_z0(init_a: float, m1: float, m2: float, 
#              kr: Optional[float], lr: Optional[float], life_color: str) -> str:
#     """Compact main loop view."""
    
#     kr_str = f'{kr:.3f}' if kr else '--'
#     lr_str = f'{lr:.3f}' if lr else '--'
    
#     return f'''
# <!-- Loop container -->
# <rect width="870" height="320" rx="10" fill="white" stroke="{PURPLE}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="870" height="40" rx="10" fill="{PURPLE}"/>
# <rect y="32" width="870" height="8" fill="{PURPLE}"/>
# <text x="20" y="26" fill="white" font-size="12" font-weight="700">🔄 MAIN CALCULATION LOOP</text>
# <text x="230" y="26" fill="#c4b5fd" font-size="10">for year = 0 -> max_years:  for each (Δσ, N) in histogram:</text>

# <!-- START node -->
# <g transform="translate(50, 100)">
#     <circle r="35" fill="#f8fafc" stroke="#cbd5e1" stroke-width="2"/>
#     <text y="-5" fill="#64748b" font-size="10" text-anchor="middle" font-weight="600">START</text>
#     <text y="12" fill="#94a3b8" font-size="9" text-anchor="middle">a={init_a:.2f}</text>
# </g>

# <!-- Arrow to K -->
# <line x1="85" y1="100" x2="130" y2="100" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arrow-gray)"/>

# <!-- Step 1: K Calculation -->
# <g transform="translate(135, 60)">
#     <rect width="140" height="80" rx="8" fill="white" stroke="{PURPLE}" stroke-width="2"/>
#     <rect width="140" height="28" rx="8" fill="{PURPLE}"/>
#     <rect y="20" width="140" height="8" fill="{PURPLE}"/>
#     <circle cx="20" cy="14" r="10" fill="white"/>
#     <text x="20" y="18" fill="{PURPLE}" font-size="10" text-anchor="middle" font-weight="700">1</text>
#     <text x="80" y="18" fill="white" font-size="9" font-weight="600">K Calculation</text>
#     <text x="10" y="50" fill="#334155" font-size="8">K = M·fw·kt·Mk·Mm·σ√πa</text>
#     <text x="10" y="68" fill="#94a3b8" font-size="7">Stress intensity factor</text>
# </g>

# <!-- Arrow K to FAD -->
# <line x1="275" y1="100" x2="310" y2="100" stroke="{PURPLE}" stroke-width="2" marker-end="url(#arrow-purple)"/>
# <text x="292" y="92" fill="{PURPLE}" font-size="8" font-weight="600">K</text>

# <!-- Step 2: FAD Check -->
# <g transform="translate(315, 60)">
#     <rect width="140" height="80" rx="8" fill="white" stroke="{GREEN}" stroke-width="2"/>
#     <rect width="140" height="28" rx="8" fill="{GREEN}"/>
#     <rect y="20" width="140" height="8" fill="{GREEN}"/>
#     <circle cx="20" cy="14" r="10" fill="white"/>
#     <text x="20" y="18" fill="{GREEN}" font-size="10" text-anchor="middle" font-weight="700">2</text>
#     <text x="80" y="18" fill="white" font-size="9" font-weight="600">FAD Check</text>
#     <text x="10" y="48" fill="#334155" font-size="8">Kr = K/Kmat</text>
#     <text x="10" y="62" fill="#334155" font-size="8">Lr = σref/σy</text>
# </g>

# <!-- Arrow FAD to Decision -->
# <line x1="455" y1="100" x2="495" y2="100" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arrow-gray)"/>

# <!-- Decision Diamond -->
# <g transform="translate(545, 100)">
#     <polygon points="0,-35 45,0 0,35 -45,0" fill="#fef3c7" stroke="{AMBER}" stroke-width="2"/>
#     <text y="-8" fill="#92400e" font-size="9" text-anchor="middle" font-weight="700">Safe?</text>
#     <text y="8" fill="#92400e" font-size="7" text-anchor="middle">Kr ≤ f(Lr)</text>
# </g>

# <!-- NO arrow to EXIT -->
# <line x1="590" y1="100" x2="680" y2="100" stroke="{RED}" stroke-width="2" marker-end="url(#arrow-red)"/>
# <text x="630" y="92" fill="{RED}" font-size="9" font-weight="700">NO</text>

# <!-- EXIT box -->
# <g transform="translate(685, 75)">
#     <rect width="70" height="50" rx="8" fill="{RED}"/>
#     <text x="35" y="30" fill="white" font-size="14" text-anchor="middle" font-weight="700">EXIT</text>
# </g>

# <!-- YES arrow down -->
# <line x1="545" y1="135" x2="545" y2="185" stroke="{GREEN}" stroke-width="2" marker-end="url(#arrow-green)"/>
# <text x="555" y="165" fill="{GREEN}" font-size="9" font-weight="700">YES</text>

# <!-- Step 3: Crack Growth -->
# <g transform="translate(475, 190)">
#     <rect width="140" height="80" rx="8" fill="white" stroke="{AMBER}" stroke-width="2"/>
#     <rect width="140" height="28" rx="8" fill="{AMBER}"/>
#     <rect y="20" width="140" height="8" fill="{AMBER}"/>
#     <circle cx="20" cy="14" r="10" fill="white"/>
#     <text x="20" y="18" fill="{AMBER}" font-size="10" text-anchor="middle" font-weight="700">3</text>
#     <text x="80" y="18" fill="white" font-size="9" font-weight="600">Crack Growth</text>
#     <text x="10" y="48" fill="#334155" font-size="8">da/dN = C · ΔK^m</text>
#     <text x="10" y="62" fill="#94a3b8" font-size="7">m₁={m1:.2f}  m₂={m2:.2f}</text>
# </g>

# <!-- Arrow Growth to Update -->
# <line x1="475" y1="230" x2="420" y2="230" stroke="{AMBER}" stroke-width="2" marker-end="url(#arrow-amber)"/>
# <text x="445" y="222" fill="{AMBER}" font-size="8" font-weight="600">Δa</text>

# <!-- Update box -->
# <g transform="translate(310, 200)">
#     <rect width="105" height="60" rx="6" fill="white" stroke="#cbd5e1" stroke-width="1.5"/>
#     <text x="52" y="20" fill="#64748b" font-size="9" text-anchor="middle" font-weight="600">Update</text>
#     <text x="52" y="38" fill="{AMBER}" font-size="9" text-anchor="middle" font-family="monospace">a += Δa</text>
#     <text x="52" y="52" fill="{AMBER}" font-size="9" text-anchor="middle" font-family="monospace">c += Δc</text>
# </g>

# <!-- Arrow Update to Check -->
# <line x1="310" y1="230" x2="255" y2="230" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arrow-gray)"/>

# <!-- Check Limits box -->
# <g transform="translate(135, 195)">
#     <rect width="115" height="70" rx="6" fill="white" stroke="{RED}" stroke-width="1.5"/>
#     <text x="58" y="18" fill="{RED}" font-size="9" text-anchor="middle" font-weight="600">Check Limits</text>
#     <text x="58" y="35" fill="#64748b" font-size="7" text-anchor="middle">a ≥ B? (through wall)</text>
#     <text x="58" y="48" fill="#64748b" font-size="7" text-anchor="middle">a/c > 1?</text>
#     <text x="58" y="61" fill="#64748b" font-size="7" text-anchor="middle">year > max?</text>
# </g>

# <!-- Loop back arrow -->
# <path d="M 135 230 L 60 230 L 60 140" fill="none" stroke="{GREEN}" stroke-width="2" marker-end="url(#arrow-green)"/>
# <text x="80" y="222" fill="{GREEN}" font-size="8" font-weight="600">Continue</text>
# '''


# def _loop_z1(init_a: float, m1: float, m2: float,
#              kr: Optional[float], lr: Optional[float], life_color: str) -> str:
#     """Expanded main loop view with detailed factor boxes."""
    
#     kr_str = f'{kr:.3f}' if kr else '--'
#     lr_str = f'{lr:.3f}' if lr else '--'
    
#     # Mini FAD curve point
#     if kr and lr:
#         point_x = 15 + min(lr / 1.2, 1) * 80
#         point_y = 60 - min(kr, 1) * 45
#         point_svg = f'<circle cx="{point_x}" cy="{point_y}" r="4" fill="{life_color}"/>'
#     else:
#         point_svg = ''
    
#     return f'''
# <!-- Loop container -->
# <rect width="870" height="420" rx="10" fill="white" stroke="{PURPLE}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="870" height="45" rx="10" fill="{PURPLE}"/>
# <rect y="37" width="870" height="8" fill="{PURPLE}"/>
# <text x="20" y="28" fill="white" font-size="13" font-weight="700">🔄 MAIN CALCULATION LOOP</text>
# <text x="250" y="28" fill="#c4b5fd" font-size="10">for year = 0 -> max_years:  for each (Δσ, N) in histogram:</text>

# <!-- START node -->
# <g transform="translate(55, 115)">
#     <circle r="40" fill="#f8fafc" stroke="#cbd5e1" stroke-width="2"/>
#     <text y="-8" fill="#64748b" font-size="11" text-anchor="middle" font-weight="600">START</text>
#     <text y="10" fill="#94a3b8" font-size="9" text-anchor="middle">a = {init_a:.2f} mm</text>
#     <text y="24" fill="#94a3b8" font-size="8" text-anchor="middle">Initial crack</text>
# </g>

# <!-- Arrow to K -->
# <line x1="95" y1="115" x2="135" y2="115" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arrow-gray)"/>

# <!-- Step 1: K Calculation (expanded) -->
# <g transform="translate(140, 60)">
#     <rect width="200" height="160" rx="8" fill="white" stroke="{PURPLE}" stroke-width="2"/>
#     <rect width="200" height="30" rx="8" fill="{PURPLE}"/>
#     <rect y="22" width="200" height="8" fill="{PURPLE}"/>
#     <circle cx="22" cy="15" r="10" fill="white"/>
#     <text x="22" y="19" fill="{PURPLE}" font-size="10" text-anchor="middle" font-weight="700">1</text>
#     <text x="110" y="20" fill="white" font-size="10" font-weight="600">K Calculation</text>
    
#     <text x="10" y="50" fill="#334155" font-size="9" font-weight="500">K = M·fw·kt·Mk·km·Mm·σ√πa</text>
    
#     <!-- Factor boxes -->
#     <g transform="translate(10, 60)">
#         <rect width="40" height="30" rx="3" fill="{PURPLE}15" stroke="{PURPLE}"/>
#         <text x="20" y="14" fill="{PURPLE}" font-size="8" text-anchor="middle" font-weight="600">Mm</text>
#         <text x="20" y="24" fill="#64748b" font-size="6" text-anchor="middle">geom</text>
#     </g>
#     <g transform="translate(55, 60)">
#         <rect width="40" height="30" rx="3" fill="{PURPLE}15" stroke="{PURPLE}"/>
#         <text x="20" y="14" fill="{PURPLE}" font-size="8" text-anchor="middle" font-weight="600">Mk</text>
#         <text x="20" y="24" fill="#64748b" font-size="6" text-anchor="middle">weld</text>
#     </g>
#     <g transform="translate(100, 60)">
#         <rect width="40" height="30" rx="3" fill="{BLUE}15" stroke="{BLUE}"/>
#         <text x="20" y="14" fill="{BLUE}" font-size="8" text-anchor="middle" font-weight="600">fw</text>
#         <text x="20" y="24" fill="#64748b" font-size="6" text-anchor="middle">width</text>
#     </g>
#     <g transform="translate(145, 60)">
#         <rect width="40" height="30" rx="3" fill="{AMBER}15" stroke="{AMBER}"/>
#         <text x="20" y="14" fill="{AMBER}" font-size="8" text-anchor="middle" font-weight="600">kt</text>
#         <text x="20" y="24" fill="#64748b" font-size="6" text-anchor="middle">SCF</text>
#     </g>
    
#     <text x="10" y="108" fill="#94a3b8" font-size="7">Annex M: geometry factors</text>
#     <text x="10" y="120" fill="#94a3b8" font-size="7">Annex P: parametric solutions</text>
    
#     <!-- Outputs -->
#     <rect x="10" y="130" width="85" height="22" rx="3" fill="{GREEN}10" stroke="{GREEN}"/>
#     <text x="52" y="145" fill="{GREEN}" font-size="7" text-anchor="middle">-> K to FAD</text>
#     <rect x="100" y="130" width="90" height="22" rx="3" fill="{AMBER}10" stroke="{AMBER}"/>
#     <text x="145" y="145" fill="{AMBER}" font-size="7" text-anchor="middle">-> ΔK to Growth</text>
# </g>

# <!-- Arrow K to FAD -->
# <line x1="340" y1="115" x2="375" y2="115" stroke="{PURPLE}" stroke-width="2" marker-end="url(#arrow-purple)"/>
# <text x="357" y="107" fill="{PURPLE}" font-size="9" font-weight="600">K</text>

# <!-- Step 2: FAD Check (expanded) -->
# <g transform="translate(380, 60)">
#     <rect width="220" height="160" rx="8" fill="white" stroke="{GREEN}" stroke-width="2"/>
#     <rect width="220" height="30" rx="8" fill="{GREEN}"/>
#     <rect y="22" width="220" height="8" fill="{GREEN}"/>
#     <circle cx="22" cy="15" r="10" fill="white"/>
#     <text x="22" y="19" fill="{GREEN}" font-size="10" text-anchor="middle" font-weight="700">2</text>
#     <text x="120" y="20" fill="white" font-size="10" font-weight="600">FAD Assessment</text>
    
#     <!-- Warning -->
#     <rect x="10" y="38" width="200" height="20" rx="3" fill="#fef3c7"/>
#     <text x="15" y="52" fill="#92400e" font-size="7">! Uses STATIC loads: Pm₀=444 (not fatigue)</text>
    
#     <!-- Kr box -->
#     <g transform="translate(10, 65)">
#         <rect width="75" height="45" rx="4" fill="{PURPLE}10" stroke="{PURPLE}"/>
#         <text x="38" y="16" fill="{PURPLE}" font-size="9" text-anchor="middle" font-weight="600">Kr</text>
#         <text x="38" y="30" fill="#334155" font-size="7" text-anchor="middle">= K / Kmat</text>
#         <text x="38" y="42" fill="{PURPLE}" font-size="9" text-anchor="middle" font-weight="600">{kr_str}</text>
#     </g>
    
#     <!-- Lr box -->
#     <g transform="translate(95, 65)">
#         <rect width="75" height="45" rx="4" fill="{GREEN}10" stroke="{GREEN}"/>
#         <text x="38" y="16" fill="{GREEN}" font-size="9" text-anchor="middle" font-weight="600">Lr</text>
#         <text x="38" y="30" fill="#334155" font-size="7" text-anchor="middle">= σref / σy</text>
#         <text x="38" y="42" fill="{GREEN}" font-size="9" text-anchor="middle" font-weight="600">{lr_str}</text>
#     </g>
    
#     <!-- Mini FAD curve -->
#     <g transform="translate(10, 115)">
#         <rect width="100" height="70" rx="3" fill="#f8fafc" stroke="#e2e8f0"/>
#         <path d="M15 60 Q35 15 55 25 Q80 40 90 60" fill="{GREEN}10" stroke="{GREEN}" stroke-width="1"/>
#         <line x1="15" y1="60" x2="95" y2="60" stroke="#cbd5e1"/>
#         <line x1="15" y1="60" x2="15" y2="10" stroke="#cbd5e1"/>
#         <text x="55" y="55" fill="{GREEN}" font-size="7" text-anchor="middle">SAFE</text>
#         {point_svg}
#     </g>
    
#     <text x="120" y="145" fill="#64748b" font-size="7">Check:</text>
#     <text x="120" y="158" fill="#334155" font-size="7">Kr ≤ f(Lr)</text>
#     <text x="120" y="175" fill="#94a3b8" font-size="6">Option 1 FAD curve</text>
# </g>

# <!-- Arrow FAD to Decision -->
# <line x1="600" y1="115" x2="635" y2="115" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arrow-gray)"/>

# <!-- Decision Diamond -->
# <g transform="translate(690, 115)">
#     <polygon points="0,-42 55,0 0,42 -55,0" fill="#fef3c7" stroke="{AMBER}" stroke-width="2"/>
#     <text y="-10" fill="#92400e" font-size="10" text-anchor="middle" font-weight="700">Safe?</text>
#     <text y="8" fill="#92400e" font-size="8" text-anchor="middle">Kr ≤ f(Lr)</text>
# </g>

# <!-- NO arrow to EXIT -->
# <line x1="745" y1="115" x2="790" y2="115" stroke="{RED}" stroke-width="2" marker-end="url(#arrow-red)"/>
# <text x="767" y="107" fill="{RED}" font-size="10" font-weight="700">NO</text>

# <!-- EXIT box -->
# <g transform="translate(795, 85)">
#     <rect width="65" height="60" rx="8" fill="{RED}"/>
#     <text x="32" y="25" fill="white" font-size="10" text-anchor="middle" font-weight="700">EXIT</text>
#     <text x="32" y="42" fill="#fecaca" font-size="7" text-anchor="middle">Failure</text>
# </g>

# <!-- YES arrow down -->
# <line x1="690" y1="157" x2="690" y2="250" stroke="{GREEN}" stroke-width="2" marker-end="url(#arrow-green)"/>
# <text x="702" y="200" fill="{GREEN}" font-size="10" font-weight="700">YES</text>

# <!-- Step 3: Crack Growth (expanded) -->
# <g transform="translate(570, 255)">
#     <rect width="200" height="120" rx="8" fill="white" stroke="{AMBER}" stroke-width="2"/>
#     <rect width="200" height="30" rx="8" fill="{AMBER}"/>
#     <rect y="22" width="200" height="8" fill="{AMBER}"/>
#     <circle cx="22" cy="15" r="10" fill="white"/>
#     <text x="22" y="19" fill="{AMBER}" font-size="10" text-anchor="middle" font-weight="700">3</text>
#     <text x="110" y="20" fill="white" font-size="10" font-weight="600">Crack Growth</text>
    
#     <text x="100" y="50" fill="#334155" font-size="10" text-anchor="middle" font-weight="500">da/dN = C · ΔK^m</text>
#     <text x="100" y="65" fill="#94a3b8" font-size="7" text-anchor="middle">Two-stage Paris Law (BS7910 Table 8.1)</text>
    
#     <!-- Stage boxes -->
#     <g transform="translate(10, 75)">
#         <rect width="88" height="35" rx="4" fill="{AMBER}15" stroke="{AMBER}"/>
#         <text x="44" y="14" fill="{AMBER}" font-size="8" text-anchor="middle" font-weight="600">Stage 1</text>
#         <text x="44" y="28" fill="#334155" font-size="8" text-anchor="middle">m₁ = {m1:.2f}</text>
#     </g>
#     <g transform="translate(102, 75)">
#         <rect width="88" height="35" rx="4" fill="{ORANGE}20" stroke="{ORANGE}"/>
#         <text x="44" y="14" fill="{ORANGE}" font-size="8" text-anchor="middle" font-weight="600">Stage 2</text>
#         <text x="44" y="28" fill="#334155" font-size="8" text-anchor="middle">m₂ = {m2:.2f}</text>
#     </g>
# </g>

# <!-- Arrow Growth to Update -->
# <line x1="570" y1="315" x2="500" y2="315" stroke="{AMBER}" stroke-width="2" marker-end="url(#arrow-amber)"/>
# <text x="535" y="307" fill="{AMBER}" font-size="9" font-weight="600">Δa, Δc</text>

# <!-- Update box -->
# <g transform="translate(380, 280)">
#     <rect width="115" height="70" rx="6" fill="white" stroke="#cbd5e1" stroke-width="1.5"/>
#     <text x="58" y="20" fill="#64748b" font-size="10" text-anchor="middle" font-weight="600">Update Crack</text>
#     <text x="58" y="40" fill="{AMBER}" font-size="10" text-anchor="middle" font-family="monospace">a_new = a + Δa</text>
#     <text x="58" y="56" fill="{AMBER}" font-size="10" text-anchor="middle" font-family="monospace">c_new = c + Δc</text>
# </g>

# <!-- Arrow Update to Check -->
# <line x1="380" y1="315" x2="310" y2="315" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arrow-gray)"/>

# <!-- Check Limits box -->
# <g transform="translate(170, 270)">
#     <rect width="135" height="90" rx="6" fill="white" stroke="{RED}" stroke-width="1.5"/>
#     <text x="68" y="18" fill="{RED}" font-size="10" text-anchor="middle" font-weight="600">Check Termination</text>
#     <text x="15" y="38" fill="#64748b" font-size="8">• a ≥ B (through wall)</text>
#     <text x="15" y="52" fill="#64748b" font-size="8">• a/c > 1.0 (invalid)</text>
#     <text x="15" y="66" fill="#64748b" font-size="8">• year > max_years</text>
#     <text x="15" y="82" fill="{RED}" font-size="7">Any true -> EXIT</text>
# </g>

# <!-- Loop back arrow -->
# <path d="M 170 315 L 60 315 L 60 160" fill="none" stroke="{GREEN}" stroke-width="2" marker-end="url(#arrow-green)"/>
# <text x="90" y="307" fill="{GREEN}" font-size="9" font-weight="600">Continue to next bin/year</text>
# '''










# """
# Main Loop Section - Accurate Algorithm Visualization

# Based on crack_growth_calculator.py fCrackGrow6 algorithm:

# STRUCTURE:
#     while is_stable:                          # OUTER: Year loop
#         if accum_life >= max_years: EXIT
#         for i_inc in range(n_increments):     # MIDDLE: Increment loop
#             for i_bin in range(n_bins):       # INNER: Histogram bin loop
#                 1. Get Pm, Pb, N from histogram
#                 2. FAD CHECK (static: Pm0=444, Pb0=0)
#                 3. GEOMETRY CHECK (a>=B?, a/c>1?)
#                 4. K CALCULATION (using histogram Pm, Pb)
#                 5. PARIS LAW (da/dN, dc/dN)
#                 6. GROW CRACK (a += da/dN*dN)
#         n_hist_loops++
#         if n_hist_loops * n_blocks > 5000: EXIT

# INPUT DEPENDENCIES:
#     Col 1 (Weld Type)      -> Kmat, sigma_y, sigma_u for FAD
#     Col 2 (Crack Location) -> K formula, Mk factors, growth multiplier
#     Col 3 (Initial Crack)  -> a0, c0, p0 initialization
#     Col 4 (Geometry)       -> B, W, ri, ro for K calc and limits
#     Col 5 (Environment)    -> Paris law C, m, thresholds
#     Col 6 (Histogram)      -> (Pm, Pb, N) bins for inner loop
# """

# from typing import Dict, Any, Optional
# from .layout import (
#     SECTION_MAIN_LOOP_Y,
#     PAD, PAD_SM, HEADER_HEIGHT, HEADER_HEIGHT_SM,
#     CORNER_R, ARROW_H, ARROW_W, GAP, CONN_R, STROKE,
#     Bounds, DiamondBounds,
# )
# from .flow import (
#     BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY, ORANGE, UNSELECTED,
#     line_v, line_h, arrow_down, arrow_right,
#     corner_dr, corner_dl, corner_rd, corner_ld,
# )


# def arrow_left(x: int, y: int, color: str) -> str:
#     """Leftward arrowhead."""
#     return f'<path d="M{x+ARROW_H},{y-ARROW_W} L{x},{y} L{x+ARROW_H},{y+ARROW_W}" fill="{color}"/>'

# def arrow_up(x: int, y: int, color: str) -> str:
#     """Upward arrowhead."""
#     return f'<path d="M{x-ARROW_W},{y+ARROW_H} L{x},{y} L{x+ARROW_W},{y+ARROW_H}" fill="{color}"/>'


# def main_loop_section(data: Dict[str, Any]) -> str:
#     """Generate the MAIN LOOP section with accurate algorithm flow."""
    
#     init_a = data.get('init_a', data.get('a', 0.5))
#     init_2c = data.get('init_2c', data.get('2c', 2.0))
#     paris = data.get('paris', {'m1': 4.30, 'm2': 3.00, 'dk_th': 57})
#     final_kr = data.get('final_kr', None)
#     final_lr = data.get('final_lr', None)
#     life_color = data.get('life_color', GRAY)
#     wt = data.get('wt', 31.75)
    
#     m1 = paris.get('m1', 4.30)
#     m2 = paris.get('m2', 3.00)
#     dk_th = paris.get('dk_th', 57)
    
#     z0 = _loop_z0(init_a, init_2c, wt, m1, m2, dk_th, final_kr, final_lr, life_color)
#     z1 = _loop_z1(init_a, init_2c, wt, m1, m2, dk_th, final_kr, final_lr, life_color)
    
#     return f'''
# <g class="main-loop-section" transform="translate(30, {SECTION_MAIN_LOOP_Y})">
#     <g class="zoom-1-only">
#         {z0}
#     </g>
    
#     <g class="zoom-2">
#         {z1}
#     </g>
# </g>
# '''


# def _loop_z0(init_a: float, init_2c: float, wt: float,
#              m1: float, m2: float, dk_th: float,
#              kr: Optional[float], lr: Optional[float], life_color: str) -> str:
#     """Compact main loop - shows nested loop structure clearly."""
    
#     kr_str = f'{kr:.3f}' if kr else '--'
#     lr_str = f'{lr:.3f}' if lr else '--'
    
#     R = CORNER_R
    
#     return f'''
# <!-- Main container -->
# <rect width="1680" height="420" rx="10" fill="white" stroke="{PURPLE}" stroke-width="2" filter="url(#shadow)"/>

# <!-- Header -->
# <rect width="1680" height="40" rx="10" fill="{PURPLE}"/>
# <rect y="32" width="1680" height="8" fill="{PURPLE}"/>
# <text x="20" y="26" fill="white" font-size="12" font-weight="700">🔄 MAIN CALCULATION LOOP</text>
# <text x="280" y="26" fill="#c4b5fd" font-size="9">Three nested loops: Years -> Increments -> Histogram bins</text>

# <!-- =================================================================== -->
# <!-- INITIALIZATION -->
# <!-- =================================================================== -->
# <g transform="translate(30, 60)">
#     <rect width="90" height="70" rx="8" fill="#f0fdf4" stroke="{GREEN}" stroke-width="1.5"/>
#     <text x="45" y="18" fill="{GREEN}" font-size="9" text-anchor="middle" font-weight="600">INIT</text>
#     <text x="45" y="35" fill="#334155" font-size="8" text-anchor="middle">a = {init_a:.2f}</text>
#     <text x="45" y="48" fill="#334155" font-size="8" text-anchor="middle">2c = {init_2c:.1f}</text>
#     <text x="45" y="61" fill="#94a3b8" font-size="7" text-anchor="middle">from Col 3</text>
# </g>

# <!-- Arrow INIT -> Year Loop -->
# <line x1="120" y1="95" x2="155" y2="95" stroke="{GREEN}" stroke-width="1.5" marker-end="url(#arrow-green)"/>

# <!-- =================================================================== -->
# <!-- OUTER LOOP: YEARS -->
# <!-- =================================================================== -->
# <g transform="translate(160, 50)">
#     <rect width="1490" height="360" rx="8" fill="#faf5ff08" stroke="{PURPLE}" stroke-width="1.5" stroke-dasharray="4,2"/>
#     <text x="10" y="18" fill="{PURPLE}" font-size="9" font-weight="600">YEAR LOOP</text>
#     <text x="100" y="18" fill="#a78bfa" font-size="8">while is_stable AND accum_life &lt; max_years</text>
    
#     <!-- Year check diamond -->
#     <g transform="translate(50, 55)">
#         <polygon points="0,-22 28,0 0,22 -28,0" fill="#fef3c7" stroke="{AMBER}" stroke-width="1.5"/>
#         <text y="4" fill="#92400e" font-size="7" text-anchor="middle" font-weight="600">year&lt;60?</text>
#     </g>
    
#     <!-- NO -> EXIT MAX_YEARS -->
#     <line x1="78" y1="55" x2="130" y2="55" stroke="{RED}" stroke-width="1.5"/>
#     <text x="90" y="48" fill="{RED}" font-size="7" font-weight="600">NO</text>
#     <g transform="translate(135, 40)">
#         <rect width="55" height="30" rx="4" fill="{RED}"/>
#         <text x="28" y="12" fill="white" font-size="7" text-anchor="middle" font-weight="600">EXIT</text>
#         <text x="28" y="22" fill="#fecaca" font-size="6" text-anchor="middle">MAX_YRS</text>
#     </g>
    
#     <!-- YES -> Continue -->
#     <line x1="50" y1="77" x2="50" y2="95" stroke="{GREEN}" stroke-width="1.5"/>
#     <text x="58" y="88" fill="{GREEN}" font-size="7">YES</text>
    
#     <!-- =============================================================== -->
#     <!-- MIDDLE LOOP: INCREMENTS -->
#     <!-- =============================================================== -->
#     <g transform="translate(10, 100)">
#         <rect width="1460" height="245" rx="6" fill="#f0f9ff08" stroke="{BLUE}" stroke-width="1" stroke-dasharray="3,2"/>
#         <text x="10" y="15" fill="{BLUE}" font-size="8" font-weight="600">INCREMENT LOOP</text>
#         <text x="130" y="15" fill="#93c5fd" font-size="7">for i_inc in range(n_increments):</text>
        
#         <!-- =========================================================== -->
#         <!-- INNER LOOP: HISTOGRAM BINS -->
#         <!-- =========================================================== -->
#         <g transform="translate(10, 25)">
#             <rect width="1435" height="205" rx="5" fill="#fffbeb08" stroke="{AMBER}" stroke-width="1" stroke-dasharray="2,2"/>
#             <text x="10" y="14" fill="{AMBER}" font-size="8" font-weight="600">BIN LOOP</text>
#             <text x="80" y="14" fill="#fcd34d" font-size="7">for i_bin in range(n_bins): Pm, Pb, N = histogram[i_bin]</text>
#             <text x="450" y="14" fill="#94a3b8" font-size="7"><- from Col 6 (Histogram)</text>
            
#             <!-- Step 1: FAD CHECK -->
#             <g transform="translate(20, 30)">
#                 <rect width="180" height="80" rx="6" fill="white" stroke="{GREEN}" stroke-width="1.5"/>
#                 <rect width="180" height="22" rx="6" fill="{GREEN}"/>
#                 <rect y="16" width="180" height="6" fill="{GREEN}"/>
#                 <circle cx="14" cy="11" r="8" fill="white"/>
#                 <text x="14" y="14" fill="{GREEN}" font-size="8" text-anchor="middle" font-weight="700">1</text>
#                 <text x="100" y="14" fill="white" font-size="8" font-weight="600">FAD Check</text>
                
#                 <text x="10" y="38" fill="#334155" font-size="7">Kr = K(Pm0) / Kmat</text>
#                 <text x="10" y="50" fill="#334155" font-size="7">Lr = σref(Pm0) / σy</text>
#                 <text x="10" y="62" fill="#94a3b8" font-size="6">Static: Pm0=444, Pb0=0</text>
#                 <text x="10" y="72" fill="#a78bfa" font-size="6"><- Kmat, σy from Col 1</text>
#             </g>
            
#             <!-- FAD Decision -->
#             <g transform="translate(235, 55)">
#                 <polygon points="0,-20 25,0 0,20 -25,0" fill="#fef3c7" stroke="{AMBER}" stroke-width="1.5"/>
#                 <text y="4" fill="#92400e" font-size="7" text-anchor="middle" font-weight="600">Safe?</text>
#             </g>
            
#             <!-- FAD NO -> EXIT -->
#             <line x1="260" y1="55" x2="295" y2="55" stroke="{RED}" stroke-width="1.5"/>
#             <text x="270" y="48" fill="{RED}" font-size="6">NO</text>
#             <g transform="translate(300, 42)">
#                 <rect width="50" height="26" rx="4" fill="{RED}"/>
#                 <text x="25" y="10" fill="white" font-size="6" text-anchor="middle" font-weight="600">EXIT</text>
#                 <text x="25" y="19" fill="#fecaca" font-size="5" text-anchor="middle">FAD</text>
#             </g>
            
#             <!-- FAD YES -> Step 2 -->
#             <line x1="235" y1="75" x2="235" y2="115" stroke="{GREEN}" stroke-width="1.5"/>
#             <line x1="235" y1="115" x2="365" y2="115" stroke="{GREEN}" stroke-width="1.5" marker-end="url(#arrow-green)"/>
#             <text x="243" y="88" fill="{GREEN}" font-size="6">YES</text>
            
#             <!-- Step 2: GEOMETRY CHECK -->
#             <g transform="translate(370, 30)">
#                 <rect width="160" height="80" rx="6" fill="white" stroke="{ORANGE}" stroke-width="1.5"/>
#                 <rect width="160" height="22" rx="6" fill="{ORANGE}"/>
#                 <rect y="16" width="160" height="6" fill="{ORANGE}"/>
#                 <circle cx="14" cy="11" r="8" fill="white"/>
#                 <text x="14" y="14" fill="{ORANGE}" font-size="8" text-anchor="middle" font-weight="700">2</text>
#                 <text x="90" y="14" fill="white" font-size="8" font-weight="600">Geometry Check</text>
                
#                 <text x="10" y="38" fill="#334155" font-size="7">a >= B (through wall)?</text>
#                 <text x="10" y="50" fill="#334155" font-size="7">a/c > 1.0 (invalid)?</text>
#                 <text x="10" y="62" fill="#94a3b8" font-size="6">Limits per BS7910</text>
#                 <text x="10" y="72" fill="{ORANGE}" font-size="6"><- B, W from Col 4</text>
#             </g>
            
#             <!-- Geometry Decision -->
#             <g transform="translate(565, 55)">
#                 <polygon points="0,-20 25,0 0,20 -25,0" fill="#fef3c7" stroke="{AMBER}" stroke-width="1.5"/>
#                 <text y="4" fill="#92400e" font-size="7" text-anchor="middle" font-weight="600">OK?</text>
#             </g>
            
#             <!-- Geom NO -> EXIT -->
#             <line x1="590" y1="55" x2="625" y2="55" stroke="{RED}" stroke-width="1.5"/>
#             <text x="600" y="48" fill="{RED}" font-size="6">NO</text>
#             <g transform="translate(630, 42)">
#                 <rect width="50" height="26" rx="4" fill="{RED}"/>
#                 <text x="25" y="10" fill="white" font-size="6" text-anchor="middle" font-weight="600">EXIT</text>
#                 <text x="25" y="19" fill="#fecaca" font-size="5" text-anchor="middle">GEOM</text>
#             </g>
            
#             <!-- Geom YES -> Step 3 -->
#             <line x1="565" y1="75" x2="565" y2="115" stroke="{GREEN}" stroke-width="1.5"/>
#             <line x1="565" y1="115" x2="695" y2="115" stroke="{GREEN}" stroke-width="1.5" marker-end="url(#arrow-green)"/>
#             <text x="573" y="88" fill="{GREEN}" font-size="6">YES</text>
            
#             <!-- Step 3: K CALCULATION -->
#             <g transform="translate(700, 30)">
#                 <rect width="200" height="80" rx="6" fill="white" stroke="{PURPLE}" stroke-width="1.5"/>
#                 <rect width="200" height="22" rx="6" fill="{PURPLE}"/>
#                 <rect y="16" width="200" height="6" fill="{PURPLE}"/>
#                 <circle cx="14" cy="11" r="8" fill="white"/>
#                 <text x="14" y="14" fill="{PURPLE}" font-size="8" text-anchor="middle" font-weight="700">3</text>
#                 <text x="110" y="14" fill="white" font-size="8" font-weight="600">K Calculation</text>
                
#                 <text x="10" y="38" fill="#334155" font-size="7">K = M·fw·kt·Mk·Mm·σ√πa</text>
#                 <text x="10" y="50" fill="#334155" font-size="7">K90 (depth), K0 (surface)</text>
#                 <text x="10" y="62" fill="#94a3b8" font-size="6">Using histogram Pm, Pb</text>
#                 <text x="10" y="72" fill="{PURPLE}" font-size="6"><- Formula from Col 2 (Location)</text>
#             </g>
            
#             <!-- Arrow K -> Paris -->
#             <line x1="900" y1="70" x2="935" y2="70" stroke="{PURPLE}" stroke-width="1.5" marker-end="url(#arrow-purple)"/>
#             <text x="912" y="63" fill="{PURPLE}" font-size="7" font-weight="600">ΔK</text>
            
#             <!-- Step 4: PARIS LAW -->
#             <g transform="translate(940, 30)">
#                 <rect width="200" height="80" rx="6" fill="white" stroke="{AMBER}" stroke-width="1.5"/>
#                 <rect width="200" height="22" rx="6" fill="{AMBER}"/>
#                 <rect y="16" width="200" height="6" fill="{AMBER}"/>
#                 <circle cx="14" cy="11" r="8" fill="white"/>
#                 <text x="14" y="14" fill="{AMBER}" font-size="8" text-anchor="middle" font-weight="700">4</text>
#                 <text x="110" y="14" fill="white" font-size="8" font-weight="600">Paris Law</text>
                
#                 <text x="10" y="38" fill="#334155" font-size="7">if ΔK &lt; {dk_th}: da/dN = 0</text>
#                 <text x="10" y="50" fill="#334155" font-size="7">else: da/dN = C·ΔK^m</text>
#                 <text x="10" y="62" fill="#94a3b8" font-size="6">m1={m1:.2f}, m2={m2:.2f}</text>
#                 <text x="10" y="72" fill="{AMBER}" font-size="6"><- C, m, ΔKth from Col 5</text>
#             </g>
            
#             <!-- Arrow Paris -> Grow -->
#             <line x1="1140" y1="70" x2="1175" y2="70" stroke="{AMBER}" stroke-width="1.5" marker-end="url(#arrow-amber)"/>
#             <text x="1150" y="63" fill="{AMBER}" font-size="7" font-weight="600">da/dN</text>
            
#             <!-- Step 5: GROW CRACK -->
#             <g transform="translate(1180, 30)">
#                 <rect width="160" height="80" rx="6" fill="white" stroke="{CYAN}" stroke-width="1.5"/>
#                 <rect width="160" height="22" rx="6" fill="{CYAN}"/>
#                 <rect y="16" width="160" height="6" fill="{CYAN}"/>
#                 <circle cx="14" cy="11" r="8" fill="white"/>
#                 <text x="14" y="14" fill="{CYAN}" font-size="8" text-anchor="middle" font-weight="700">5</text>
#                 <text x="90" y="14" fill="white" font-size="8" font-weight="600">Grow Crack</text>
                
#                 <text x="10" y="38" fill="#334155" font-size="7">dN = N / inc × blocks</text>
#                 <text x="10" y="50" fill="#334155" font-size="7">a += da/dN × dN</text>
#                 <text x="10" y="62" fill="#334155" font-size="7">c += dc/dN × dN</text>
#                 <text x="10" y="72" fill="#94a3b8" font-size="6">Nc += dN</text>
#             </g>
            
#             <!-- Loop back arrow (bin) -->
#             <path d="M 1340 110 L 1380 110 L 1380 165 L 40 165 L 40 130" 
#                   fill="none" stroke="{AMBER}" stroke-width="1" stroke-dasharray="3,2"/>
#             <text x="700" y="178" fill="{AMBER}" font-size="7" text-anchor="middle">next bin -></text>
            
#         </g>
#         <!-- End BIN LOOP -->
        
#         <!-- Loop back arrow (increment) -->
#         <path d="M 1445 230 L 1445 235 L 25 235 L 25 40" 
#               fill="none" stroke="{BLUE}" stroke-width="1" stroke-dasharray="3,2"/>
#         <text x="730" y="243" fill="{BLUE}" font-size="7" text-anchor="middle">next increment -></text>
        
#     </g>
#     <!-- End INCREMENT LOOP -->
    
#     <!-- Loop back arrow (year) -->
#     <path d="M 1460 348 L 1475 348 L 1475 30 L 75 30 L 75 35" 
#           fill="none" stroke="{PURPLE}" stroke-width="1.5" stroke-dasharray="4,2"/>
#     <text x="1000" y="22" fill="{PURPLE}" font-size="8" text-anchor="middle" font-weight="500">n_hist_loops++ -> next year</text>
    
#     <!-- Safety exit -->
#     <g transform="translate(1380, 35)">
#         <rect width="95" height="30" rx="4" fill="#fee2e2" stroke="{RED}" stroke-width="1"/>
#         <text x="48" y="12" fill="{RED}" font-size="6" text-anchor="middle" font-weight="600">if loops×blocks &gt; 5000</text>
#         <text x="48" y="22" fill="{RED}" font-size="7" text-anchor="middle" font-weight="700">-> EXIT</text>
#     </g>
    
# </g>
# <!-- End YEAR LOOP -->

# <!-- Output to Results -->
# <g transform="translate(1530, 250)">
#     <line x1="0" y1="0" x2="100" y2="0" stroke="{life_color}" stroke-width="2" marker-end="url(#arrow-green)"/>
#     <text x="50" y="-8" fill="{life_color}" font-size="9" text-anchor="middle" font-weight="600">-> RESULTS</text>
#     <text x="50" y="15" fill="#94a3b8" font-size="7" text-anchor="middle">years, failure_mode</text>
# </g>
# '''


# def _loop_z1(init_a: float, init_2c: float, wt: float,
#              m1: float, m2: float, dk_th: float,
#              kr: Optional[float], lr: Optional[float], life_color: str) -> str:
#     """Expanded main loop with full detail."""
    
#     kr_str = f'{kr:.3f}' if kr else '--'
#     lr_str = f'{lr:.3f}' if lr else '--'
    
#     # Mini FAD curve
#     if kr and lr:
#         point_x = 20 + min(lr / 1.2, 1) * 70
#         point_y = 55 - min(kr, 1) * 40
#         point_svg = f'<circle cx="{point_x}" cy="{point_y}" r="4" fill="{life_color}"/>'
#     else:
#         point_svg = ''
    
#     return f'''
# <!-- Main container - expanded -->
# <rect width="1680" height="580" rx="10" fill="white" stroke="{PURPLE}" stroke-width="2" filter="url(#shadow)"/>

# <!-- Header -->
# <rect width="1680" height="48" rx="10" fill="{PURPLE}"/>
# <rect y="40" width="1680" height="8" fill="{PURPLE}"/>
# <text x="20" y="30" fill="white" font-size="14" font-weight="700">🔄 MAIN CALCULATION LOOP - fCrackGrow6 Algorithm</text>
# <text x="400" y="30" fill="#c4b5fd" font-size="10">Nested: Years (while stable) -> Increments (100) -> Histogram Bins (87)</text>

# <!-- Algorithm description -->
# <g transform="translate(20, 60)">
#     <rect width="350" height="80" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>
#     <text x="10" y="18" fill="#64748b" font-size="9" font-weight="600">Algorithm Structure (MATLAB fCrackGrow6.m):</text>
#     <text x="10" y="34" fill="#334155" font-size="8" font-family="monospace">while is_stable:</text>
#     <text x="20" y="46" fill="#334155" font-size="8" font-family="monospace">  for i_inc in range(100):</text>
#     <text x="30" y="58" fill="#334155" font-size="8" font-family="monospace">    for i_bin in range(n_bins):</text>
#     <text x="40" y="70" fill="#94a3b8" font-size="7" font-family="monospace">      FAD->Geom->K->Paris->Grow</text>
# </g>

# <!-- =================================================================== -->
# <!-- INITIALIZATION BLOCK -->
# <!-- =================================================================== -->
# <g transform="translate(390, 60)">
#     <rect width="140" height="80" rx="8" fill="#f0fdf4" stroke="{GREEN}" stroke-width="2"/>
#     <rect width="140" height="25" rx="8" fill="{GREEN}"/>
#     <rect y="18" width="140" height="7" fill="{GREEN}"/>
#     <text x="70" y="17" fill="white" font-size="10" text-anchor="middle" font-weight="600">INITIALIZATION</text>
    
#     <text x="15" y="42" fill="#334155" font-size="9">a0 = {init_a:.2f} mm</text>
#     <text x="15" y="55" fill="#334155" font-size="9">2c0 = {init_2c:.1f} mm</text>
#     <text x="15" y="68" fill="#94a3b8" font-size="8">Nc = 0, loops = 0</text>
    
#     <!-- Input arrow from Col 3 -->
#     <line x1="70" y1="-15" x2="70" y2="0" stroke="{GREEN}" stroke-width="1.5" marker-end="url(#arrow-green)"/>
#     <text x="70" y="-22" fill="{GREEN}" font-size="7" text-anchor="middle">from Initial Crack</text>
# </g>

# <!-- Arrow INIT -> Year Check -->
# <line x1="530" y1="100" x2="575" y2="100" stroke="{GREEN}" stroke-width="2" marker-end="url(#arrow-green)"/>

# <!-- =================================================================== -->
# <!-- YEAR CHECK -->
# <!-- =================================================================== -->
# <g transform="translate(620, 100)">
#     <polygon points="0,-35 45,0 0,35 -45,0" fill="#fef3c7" stroke="{AMBER}" stroke-width="2"/>
#     <text y="-8" fill="#92400e" font-size="9" text-anchor="middle" font-weight="700">Years</text>
#     <text y="8" fill="#92400e" font-size="8" text-anchor="middle">&lt; 60?</text>
# </g>

# <!-- NO -> EXIT MAX_YEARS -->
# <line x1="665" y1="100" x2="750" y2="100" stroke="{RED}" stroke-width="2"/>
# <text x="700" y="92" fill="{RED}" font-size="9" font-weight="700">NO</text>
# <g transform="translate(755, 75)">
#     <rect width="80" height="50" rx="6" fill="{RED}"/>
#     <text x="40" y="20" fill="white" font-size="10" text-anchor="middle" font-weight="700">EXIT</text>
#     <text x="40" y="35" fill="#fecaca" font-size="8" text-anchor="middle">MAX_YEARS</text>
# </g>

# <!-- YES -> Continue -->
# <line x1="620" y1="135" x2="620" y2="165" stroke="{GREEN}" stroke-width="2" marker-end="url(#arrow-green)"/>
# <text x="630" y="152" fill="{GREEN}" font-size="9" font-weight="700">YES</text>

# <!-- =================================================================== -->
# <!-- MAIN PROCESSING ROW -->
# <!-- =================================================================== -->

# <!-- Nested loop indicator -->
# <g transform="translate(20, 150)">
#     <rect width="1640" height="250" rx="8" fill="#faf5ff05" stroke="{PURPLE}" stroke-width="1.5" stroke-dasharray="5,3"/>
#     <text x="15" y="20" fill="{PURPLE}" font-size="10" font-weight="600">INNER PROCESSING (per histogram bin)</text>
#     <text x="280" y="20" fill="#a78bfa" font-size="9">100 increments × 87 bins = 8,700 iterations per year-loop</text>
# </g>

# <!-- Step 1: GET HISTOGRAM DATA -->
# <g transform="translate(40, 175)">
#     <rect width="130" height="90" rx="6" fill="white" stroke="{AMBER}" stroke-width="2"/>
#     <rect width="130" height="26" rx="6" fill="{AMBER}"/>
#     <rect y="20" width="130" height="6" fill="{AMBER}"/>
#     <text x="65" y="17" fill="white" font-size="9" text-anchor="middle" font-weight="600">Get Bin Data</text>
    
#     <text x="10" y="42" fill="#334155" font-size="8">Pm = σ_membrane</text>
#     <text x="10" y="55" fill="#334155" font-size="8">Pb = σ_bending</text>
#     <text x="10" y="68" fill="#334155" font-size="8">N = cycles</text>
#     <text x="10" y="82" fill="{AMBER}" font-size="7" font-weight="500"><- from Col 6</text>
# </g>

# <!-- Arrow -> FAD -->
# <line x1="170" y1="220" x2="195" y2="220" stroke="{AMBER}" stroke-width="1.5" marker-end="url(#arrow-amber)"/>

# <!-- Step 2: FAD CHECK (expanded) -->
# <g transform="translate(200, 170)">
#     <rect width="190" height="180" rx="6" fill="white" stroke="{GREEN}" stroke-width="2"/>
#     <rect width="190" height="26" rx="6" fill="{GREEN}"/>
#     <rect y="20" width="190" height="6" fill="{GREEN}"/>
#     <circle cx="16" cy="13" r="9" fill="white"/>
#     <text x="16" y="17" fill="{GREEN}" font-size="9" text-anchor="middle" font-weight="700">1</text>
#     <text x="105" y="17" fill="white" font-size="9" text-anchor="middle" font-weight="600">FAD Assessment</text>
    
#     <!-- Warning box -->
#     <rect x="8" y="32" width="174" height="22" rx="3" fill="#fef3c7"/>
#     <text x="95" y="46" fill="#92400e" font-size="7" text-anchor="middle">! Uses STATIC Pm0=444, Pb0=0</text>
    
#     <!-- Kr formula -->
#     <text x="10" y="70" fill="#334155" font-size="8" font-weight="500">Kr = K(Pm0) / Kmat</text>
#     <text x="10" y="83" fill="#94a3b8" font-size="7">Kmat from weld material</text>
    
#     <!-- Lr formula -->
#     <text x="10" y="100" fill="#334155" font-size="8" font-weight="500">Lr = σref(Pm0) / σy</text>
#     <text x="10" y="113" fill="#94a3b8" font-size="7">σy from weld material</text>
    
#     <!-- Check -->
#     <rect x="8" y="120" width="174" height="28" rx="3" fill="{GREEN}10"/>
#     <text x="95" y="138" fill="{GREEN}" font-size="8" text-anchor="middle" font-weight="600">Check: Kr ≤ f(Lr)</text>
    
#     <!-- Input indicator -->
#     <text x="95" y="165" fill="{BLUE}" font-size="7" text-anchor="middle"><- Kmat, σy from Col 1 (Weld)</text>
# </g>

# <!-- FAD Decision Diamond -->
# <g transform="translate(435, 230)">
#     <polygon points="0,-28 35,0 0,28 -35,0" fill="#fef3c7" stroke="{AMBER}" stroke-width="2"/>
#     <text y="-5" fill="#92400e" font-size="9" text-anchor="middle" font-weight="700">Safe?</text>
#     <text y="10" fill="#92400e" font-size="7" text-anchor="middle">in FAD</text>
# </g>

# <!-- FAD NO -> EXIT -->
# <line x1="470" y1="230" x2="510" y2="230" stroke="{RED}" stroke-width="2"/>
# <text x="485" y="222" fill="{RED}" font-size="8" font-weight="700">NO</text>
# <g transform="translate(515, 205)">
#     <rect width="65" height="50" rx="6" fill="{RED}"/>
#     <text x="32" y="20" fill="white" font-size="9" text-anchor="middle" font-weight="700">EXIT</text>
#     <text x="32" y="35" fill="#fecaca" font-size="7" text-anchor="middle">FAD_FAIL</text>
# </g>

# <!-- FAD YES -> Geometry -->
# <line x1="435" y1="258" x2="435" y2="290" stroke="{GREEN}" stroke-width="2"/>
# <line x1="435" y1="290" x2="590" y2="290" stroke="{GREEN}" stroke-width="2" marker-end="url(#arrow-green)"/>
# <text x="445" y="275" fill="{GREEN}" font-size="8" font-weight="700">YES</text>

# <!-- Step 3: GEOMETRY CHECK -->
# <g transform="translate(595, 170)">
#     <rect width="165" height="135" rx="6" fill="white" stroke="{ORANGE}" stroke-width="2"/>
#     <rect width="165" height="26" rx="6" fill="{ORANGE}"/>
#     <rect y="20" width="165" height="6" fill="{ORANGE}"/>
#     <circle cx="16" cy="13" r="9" fill="white"/>
#     <text x="16" y="17" fill="{ORANGE}" font-size="9" text-anchor="middle" font-weight="700">2</text>
#     <text x="90" y="17" fill="white" font-size="9" text-anchor="middle" font-weight="600">Geometry Check</text>
    
#     <text x="10" y="45" fill="#334155" font-size="8">Check limits:</text>
#     <text x="15" y="60" fill="#64748b" font-size="8">• a >= B (through wall)</text>
#     <text x="15" y="75" fill="#64748b" font-size="8">• a/c > 1.0 (invalid)</text>
#     <text x="15" y="90" fill="#64748b" font-size="8">• 2c > W (too wide)</text>
    
#     <text x="10" y="110" fill="#94a3b8" font-size="7">B = {wt:.1f} mm (wall thickness)</text>
#     <text x="10" y="125" fill="{ORANGE}" font-size="7"><- B, W, ri from Col 4</text>
# </g>

# <!-- Geometry Decision -->
# <g transform="translate(805, 230)">
#     <polygon points="0,-25 32,0 0,25 -32,0" fill="#fef3c7" stroke="{AMBER}" stroke-width="2"/>
#     <text y="4" fill="#92400e" font-size="9" text-anchor="middle" font-weight="700">OK?</text>
# </g>

# <!-- Geom NO -> EXIT -->
# <line x1="837" y1="230" x2="875" y2="230" stroke="{RED}" stroke-width="2"/>
# <text x="850" y="222" fill="{RED}" font-size="8" font-weight="700">NO</text>
# <g transform="translate(880, 205)">
#     <rect width="65" height="50" rx="6" fill="{RED}"/>
#     <text x="32" y="20" fill="white" font-size="9" text-anchor="middle" font-weight="700">EXIT</text>
#     <text x="32" y="35" fill="#fecaca" font-size="7" text-anchor="middle">GEOM</text>
# </g>

# <!-- Geom YES -> K Calc -->
# <line x1="805" y1="255" x2="805" y2="290" stroke="{GREEN}" stroke-width="2"/>
# <line x1="805" y1="290" x2="955" y2="290" stroke="{GREEN}" stroke-width="2" marker-end="url(#arrow-green)"/>
# <text x="815" y="275" fill="{GREEN}" font-size="8" font-weight="700">YES</text>

# <!-- Step 4: K CALCULATION -->
# <g transform="translate(960, 170)">
#     <rect width="200" height="135" rx="6" fill="white" stroke="{PURPLE}" stroke-width="2"/>
#     <rect width="200" height="26" rx="6" fill="{PURPLE}"/>
#     <rect y="20" width="200" height="6" fill="{PURPLE}"/>
#     <circle cx="16" cy="13" r="9" fill="white"/>
#     <text x="16" y="17" fill="{PURPLE}" font-size="9" text-anchor="middle" font-weight="700">3</text>
#     <text x="108" y="17" fill="white" font-size="9" text-anchor="middle" font-weight="600">K Calculation</text>
    
#     <text x="10" y="42" fill="#334155" font-size="8" font-weight="500">K = M·fw·kt·Mk·Mm·σ√πa</text>
    
#     <text x="10" y="60" fill="#64748b" font-size="7">Factors from Annex M:</text>
#     <text x="15" y="73" fill="#334155" font-size="7">• Mm, Mb (geometry)</text>
#     <text x="15" y="86" fill="#334155" font-size="7">• Mk (weld toe)</text>
#     <text x="15" y="99" fill="#334155" font-size="7">• fw (finite width)</text>
    
#     <text x="10" y="118" fill="{PURPLE}" font-size="8">K90 -> depth growth</text>
#     <text x="10" y="130" fill="{PURPLE}" font-size="8">K0 -> length growth</text>
# </g>

# <!-- Arrow K -> Paris -->
# <line x1="1160" y1="235" x2="1185" y2="235" stroke="{PURPLE}" stroke-width="2" marker-end="url(#arrow-purple)"/>
# <text x="1172" y="225" fill="{PURPLE}" font-size="8" font-weight="600">ΔK</text>

# <!-- Step 5: PARIS LAW -->
# <g transform="translate(1190, 170)">
#     <rect width="190" height="135" rx="6" fill="white" stroke="{AMBER}" stroke-width="2"/>
#     <rect width="190" height="26" rx="6" fill="{AMBER}"/>
#     <rect y="20" width="190" height="6" fill="{AMBER}"/>
#     <circle cx="16" cy="13" r="9" fill="white"/>
#     <text x="16" y="17" fill="{AMBER}" font-size="9" text-anchor="middle" font-weight="700">4</text>
#     <text x="103" y="17" fill="white" font-size="9" text-anchor="middle" font-weight="600">Paris Law</text>
    
#     <text x="10" y="42" fill="#334155" font-size="8" font-weight="500">da/dN = C · ΔK^m</text>
    
#     <text x="10" y="60" fill="#64748b" font-size="7">Two-stage (BS7910 8.1):</text>
#     <text x="15" y="75" fill="#334155" font-size="7">ΔK &lt; {dk_th}: da/dN = 0</text>
#     <text x="15" y="88" fill="#334155" font-size="7">Stage 1: m1 = {m1:.2f}</text>
#     <text x="15" y="101" fill="#334155" font-size="7">Stage 2: m2 = {m2:.2f}</text>
    
#     <text x="10" y="120" fill="{AMBER}" font-size="7"><- C, m, ΔKth from Col 5 (Env)</text>
# </g>

# <!-- Arrow Paris -> Grow -->
# <line x1="1380" y1="235" x2="1405" y2="235" stroke="{AMBER}" stroke-width="2" marker-end="url(#arrow-amber)"/>
# <text x="1392" y="225" fill="{AMBER}" font-size="8" font-weight="600">da/dN</text>

# <!-- Step 6: GROW CRACK -->
# <g transform="translate(1410, 170)">
#     <rect width="170" height="135" rx="6" fill="white" stroke="{CYAN}" stroke-width="2"/>
#     <rect width="170" height="26" rx="6" fill="{CYAN}"/>
#     <rect y="20" width="170" height="6" fill="{CYAN}"/>
#     <circle cx="16" cy="13" r="9" fill="white"/>
#     <text x="16" y="17" fill="{CYAN}" font-size="9" text-anchor="middle" font-weight="700">5</text>
#     <text x="93" y="17" fill="white" font-size="9" text-anchor="middle" font-weight="600">Grow Crack</text>
    
#     <text x="10" y="42" fill="#334155" font-size="8">dN = N/inc × blocks</text>
    
#     <text x="10" y="62" fill="#64748b" font-size="7">Update crack size:</text>
#     <text x="15" y="77" fill="#334155" font-size="8" font-family="monospace">a += da/dN × dN</text>
#     <text x="15" y="92" fill="#334155" font-size="8" font-family="monospace">c += dc/dN × dN</text>
    
#     <text x="10" y="112" fill="#94a3b8" font-size="7">EMBEDDED: a grows 2×</text>
#     <text x="10" y="125" fill="{CYAN}" font-size="7">Nc += dN (accumulate)</text>
# </g>

# <!-- =================================================================== -->
# <!-- LOOP BACK ARROWS -->
# <!-- =================================================================== -->

# <!-- Bin loop back -->
# <g transform="translate(40, 315)">
#     <path d="M 1540 0 L 1600 0 L 1600 50 L 0 50 L 0 -55" 
#           fill="none" stroke="{AMBER}" stroke-width="1.5" stroke-dasharray="4,2"/>
#     <text x="800" y="65" fill="{AMBER}" font-size="8" text-anchor="middle">next histogram bin -></text>
# </g>

# <!-- Year loop back -->
# <g transform="translate(20, 395)">
#     <path d="M 1620 0 L 1640 0 L 1640 -330 L 600 -330 L 600 -295" 
#           fill="none" stroke="{PURPLE}" stroke-width="2" stroke-dasharray="5,3"/>
#     <text x="1100" y="-315" fill="{PURPLE}" font-size="9" font-weight="500">n_hist_loops++ -> next year loop</text>
# </g>

# <!-- =================================================================== -->
# <!-- OUTPUT SECTION -->
# <!-- =================================================================== -->
# <g transform="translate(20, 420)">
#     <rect width="1640" height="140" rx="8" fill="#f0f9ff" stroke="{BLUE}" stroke-width="1.5"/>
#     <text x="20" y="25" fill="{BLUE}" font-size="11" font-weight="700">OUTPUT -> RESULTS SECTION</text>
    
#     <!-- Final state box -->
#     <g transform="translate(20, 40)">
#         <rect width="200" height="85" rx="6" fill="white" stroke="{life_color}" stroke-width="2"/>
#         <text x="100" y="20" fill="{life_color}" font-size="10" text-anchor="middle" font-weight="600">Final State</text>
#         <text x="15" y="40" fill="#334155" font-size="9">years = Nc / cycles_per_year</text>
#         <text x="15" y="55" fill="#334155" font-size="9">failure_mode = [mode]</text>
#         <text x="15" y="70" fill="#334155" font-size="9">final_a, final_2c</text>
#     </g>
    
#     <!-- FAD final coords -->
#     <g transform="translate(240, 40)">
#         <rect width="160" height="85" rx="6" fill="white" stroke="{GREEN}" stroke-width="1.5"/>
#         <text x="80" y="20" fill="{GREEN}" font-size="10" text-anchor="middle" font-weight="600">Final FAD</text>
#         <text x="15" y="42" fill="#334155" font-size="9">Kr = {kr_str}</text>
#         <text x="15" y="58" fill="#334155" font-size="9">Lr = {lr_str}</text>
#         <text x="15" y="74" fill="#94a3b8" font-size="8">At failure/termination</text>
#     </g>
    
#     <!-- Failure modes -->
#     <g transform="translate(420, 40)">
#         <rect width="250" height="85" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>
#         <text x="125" y="18" fill="#64748b" font-size="9" text-anchor="middle" font-weight="600">Possible Exit Conditions</text>
#         <text x="15" y="38" fill="{RED}" font-size="8">• FAD_EXCEEDED - Kr > f(Lr)</text>
#         <text x="15" y="52" fill="{ORANGE}" font-size="8">• GEOMETRY_LIMIT - a>=B or a/c>1</text>
#         <text x="15" y="66" fill="{AMBER}" font-size="8">• MAX_YEARS - reached 60 years</text>
#         <text x="15" y="80" fill="{GRAY}" font-size="8">• STABLE - completed (no failure)</text>
#     </g>
    
#     <!-- Mini FAD diagram -->
#     <g transform="translate(700, 40)">
#         <rect width="120" height="85" rx="6" fill="#f8fafc" stroke="{GREEN}"/>
#         <text x="60" y="15" fill="{GREEN}" font-size="8" text-anchor="middle" font-weight="600">FAD Curve</text>
#         <path d="M20 70 Q45 25 70 35 Q95 50 110 70" fill="{GREEN}10" stroke="{GREEN}" stroke-width="1.5"/>
#         <line x1="20" y1="70" x2="110" y2="70" stroke="#cbd5e1"/>
#         <line x1="20" y1="70" x2="20" y2="20" stroke="#cbd5e1"/>
#         <text x="65" y="55" fill="{GREEN}" font-size="7" text-anchor="middle">Safe</text>
#         <text x="85" y="30" fill="{RED}" font-size="6">Unsafe</text>
#         {point_svg}
#     </g>
    
#     <!-- Arrow to results -->
#     <g transform="translate(1500, 60)">
#         <line x1="0" y1="0" x2="100" y2="0" stroke="{life_color}" stroke-width="3" marker-end="url(#arrow-green)"/>
#         <text x="50" y="-10" fill="{life_color}" font-size="11" text-anchor="middle" font-weight="700">RESULTS</text>
#         <text x="50" y="20" fill="#94a3b8" font-size="8" text-anchor="middle">Life prediction</text>
#     </g>
# </g>
# '''






















# """
# Main Loop Section - Vertical Flow with Embedded Visuals

# - Vertical main flow
# - Specific input connections from columns to blocks where used
# - Visuals/graphs embedded inside each block
# - Three nested loops shown vertically
# """

# from typing import Dict, Any, Optional
# from .layout import (
#     SECTION_MAIN_LOOP_Y,
#     PAD, HEADER_HEIGHT,
#     CORNER_R, ARROW_H, ARROW_W, GAP, CONN_R, STROKE,
#     Bounds, DiamondBounds,
# )
# from .flow import (
#     BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY, ORANGE, UNSELECTED,
#     Layers, line_v, line_h, arrow_down,
#     corner_dr, corner_dl, corner_rd, corner_ld,
# )


# def main_loop_section(data: Dict[str, Any]) -> str:
#     """Generate the MAIN LOOP section with vertical flow."""
    
#     init_a = data.get('init_a', data.get('a', 0.5))
#     init_2c = data.get('init_2c', data.get('2c', 2.0))
#     paris = data.get('paris', {'m1': 4.30, 'm2': 3.00, 'dk_th': 57})
#     final_kr = data.get('final_kr', None)
#     final_lr = data.get('final_lr', None)
#     life_color = data.get('life_color', GRAY)
#     wt = data.get('wt', 31.75)
    
#     m1 = paris.get('m1', 4.30)
#     m2 = paris.get('m2', 3.00)
#     dk_th = paris.get('dk_th', 57)
    
#     z0 = _loop_z0(init_a, init_2c, wt, m1, m2, dk_th, final_kr, final_lr, life_color)
#     z1 = _loop_z1(init_a, init_2c, wt, m1, m2, dk_th, final_kr, final_lr, life_color)
    
#     return f'''
# <g class="main-loop-section" transform="translate(30, {SECTION_MAIN_LOOP_Y})">
#     <g class="zoom-1-only">{z0}</g>
#     <g class="zoom-2">{z1}</g>
# </g>
# '''


# def _input_arrow(x1: int, y: int, x2: int, color: str, label: str, sublabel: str = "") -> str:
#     """Horizontal input arrow from left side to block."""
#     sub = f'<text x="{x1+5}" y="{y+10}" fill="#64748b" font-size="6">{sublabel}</text>' if sublabel else ''
#     return f'''
# <path d="M{x1} {y} L{x2-8} {y}" fill="none" stroke="{color}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <path d="M{x2-12} {y-4} L{x2} {y} L{x2-12} {y+4}" fill="{color}"/>
# <text x="{x1+5}" y="{y-3}" fill="{color}" font-size="7" font-weight="600">{label}</text>
# {sub}
# '''


# def _loop_z0(init_a: float, init_2c: float, wt: float,
#              m1: float, m2: float, dk_th: float,
#              kr: Optional[float], lr: Optional[float], life_color: str) -> str:
#     """Compact vertical flowchart."""
    
#     kr_str = f'{kr:.3f}' if kr else '--'
#     lr_str = f'{lr:.3f}' if lr else '--'
    
#     cx = 280  # Main flow center
#     input_x = 50  # Input arrows start
    
#     # Build FAD point if available
#     fad_point = ''
#     if kr and lr:
#         fad_cx = min(lr/1.2, 1) * 50
#         fad_cy = 32 - min(kr, 1) * 25
#         fad_point = f'<circle cx="{fad_cx}" cy="{fad_cy}" r="3" fill="{life_color}"/>'
    
#     return f'''
# <!-- Section Header -->
# <text x="0" y="18" fill="{PURPLE}" font-size="11" font-weight="700" letter-spacing="0.1em">🔄 MAIN CALCULATION LOOP</text>

# <!-- ================================================================== -->
# <!-- START NODE with Col 3 input -->
# <!-- ================================================================== -->
# {_input_arrow(input_x, 55, cx-55, GREEN, "Col 3: Initial Crack", f"a₀={init_a:.2f}, c₀={init_2c/2:.2f}")}

# <g transform="translate({cx-55}, 40)">
#     <rect width="110" height="40" rx="20" fill="{GREEN}15" stroke="{GREEN}" stroke-width="2"/>
#     <text x="55" y="18" fill="{GREEN}" font-size="10" text-anchor="middle" font-weight="600">START</text>
#     <text x="55" y="32" fill="#64748b" font-size="7" text-anchor="middle">a={init_a:.2f}, 2c={init_2c:.1f}</text>
# </g>

# <!-- Arrow to Year Loop -->
# <line x1="{cx}" y1="80" x2="{cx}" y2="100" stroke="{GREEN}" stroke-width="2"/>
# <circle cx="{cx}" cy="80" r="3" fill="{GREEN}"/>

# <!-- ================================================================== -->
# <!-- YEAR LOOP -->
# <!-- ================================================================== -->
# <g transform="translate({cx-130}, 105)">
#     <rect width="260" height="360" rx="10" fill="#faf5ff05" stroke="{PURPLE}" stroke-width="2" stroke-dasharray="6,3"/>
#     <rect x="8" y="6" width="100" height="20" rx="4" fill="{PURPLE}"/>
#     <text x="58" y="19" fill="white" font-size="8" text-anchor="middle" font-weight="600">YEAR LOOP</text>
#     <text x="115" y="19" fill="{PURPLE}" font-size="7">while year &lt; 60</text>
    
#     <!-- Year check -->
#     <g transform="translate(130, 45)">
#         <polygon points="0,-18 22,0 0,18 -22,0" fill="#fef3c7" stroke="{AMBER}" stroke-width="1.5"/>
#         <text y="4" fill="#92400e" font-size="7" text-anchor="middle" font-weight="600">&lt;60?</text>
#     </g>
#     <line x1="152" y1="45" x2="190" y2="45" stroke="{RED}" stroke-width="1.5"/>
#     <text x="165" y="38" fill="{RED}" font-size="6">NO</text>
#     <g transform="translate(195, 32)">
#         <rect width="45" height="26" rx="4" fill="{RED}"/>
#         <text x="22" y="16" fill="white" font-size="7" text-anchor="middle" font-weight="600">EXIT</text>
#     </g>
    
#     <!-- YES continues -->
#     <line x1="130" y1="63" x2="130" y2="80" stroke="{GREEN}" stroke-width="1.5"/>
#     <text x="138" y="75" fill="{GREEN}" font-size="6">YES</text>
    
#     <!-- ============================================================ -->
#     <!-- INCREMENT + BIN LOOPS (combined for compact) -->
#     <!-- ============================================================ -->
#     <g transform="translate(15, 85)">
#         <rect width="230" height="255" rx="8" fill="#f0f9ff05" stroke="{BLUE}" stroke-width="1" stroke-dasharray="4,2"/>
#         <text x="10" y="15" fill="{BLUE}" font-size="7" font-weight="600">INCREMENT × BIN LOOP</text>
#         <text x="140" y="15" fill="#64748b" font-size="6">100 × 87 iterations</text>

#         <!-- FAD Check -->
#         <g transform="translate(15, 25)">
#             <rect width="200" height="50" rx="6" fill="white" stroke="{GREEN}" stroke-width="1.5"/>
#             <circle cx="15" cy="25" r="10" fill="{GREEN}"/>
#             <text x="15" y="29" fill="white" font-size="8" text-anchor="middle" font-weight="700">1</text>
#             <text x="35" y="18" fill="{GREEN}" font-size="8" font-weight="600">FAD Check</text>
#             <text x="35" y="32" fill="#64748b" font-size="6">Kr = K/Kmat, Lr = σref/σy</text>
#             <text x="35" y="44" fill="#94a3b8" font-size="5">Static: Pm₀=444</text>
#             <!-- Mini FAD curve -->
#             <g transform="translate(140, 8)">
#                 <path d="M0 32 Q12 5 25 10 Q42 18 50 32" fill="{GREEN}20" stroke="{GREEN}" stroke-width="1"/>
#                 <line x1="0" y1="32" x2="50" y2="32" stroke="#e2e8f0" stroke-width="0.5"/>
#                 {fad_point}
#             </g>
#         </g>
        
#         <!-- Geometry Check -->
#         <g transform="translate(15, 80)">
#             <rect width="200" height="45" rx="6" fill="white" stroke="{ORANGE}" stroke-width="1.5"/>
#             <circle cx="15" cy="22" r="10" fill="{ORANGE}"/>
#             <text x="15" y="26" fill="white" font-size="8" text-anchor="middle" font-weight="700">2</text>
#             <text x="35" y="16" fill="{ORANGE}" font-size="8" font-weight="600">Geometry Check</text>
#             <text x="35" y="30" fill="#64748b" font-size="6">a ≥ B? a/c > 1?</text>
#             <!-- Mini geometry visual -->
#             <g transform="translate(145, 8)">
#                 <rect width="45" height="28" rx="2" fill="#fff7ed" stroke="{ORANGE}" stroke-width="0.5"/>
#                 <text x="22" y="12" fill="{ORANGE}" font-size="6" text-anchor="middle">B={wt:.0f}</text>
#                 <rect x="5" y="16" width="35" height="8" fill="{ORANGE}30"/>
#                 <text x="22" y="22" fill="#64748b" font-size="5" text-anchor="middle">wall</text>
#             </g>
#         </g>
        
#         <!-- K Calculation -->
#         <g transform="translate(15, 130)">
#             <rect width="200" height="45" rx="6" fill="white" stroke="{PURPLE}" stroke-width="1.5"/>
#             <circle cx="15" cy="22" r="10" fill="{PURPLE}"/>
#             <text x="15" y="26" fill="white" font-size="8" text-anchor="middle" font-weight="700">3</text>
#             <text x="35" y="16" fill="{PURPLE}" font-size="8" font-weight="600">K Calculation</text>
#             <text x="35" y="30" fill="{PURPLE}" font-size="6" font-style="italic">K = Yσ√(πa)</text>
#             <!-- Mini formula -->
#             <g transform="translate(130, 5)">
#                 <rect width="60" height="35" rx="3" fill="{PURPLE}10"/>
#                 <text x="30" y="14" fill="{PURPLE}" font-size="6" text-anchor="middle">K₉₀, K₀</text>
#                 <text x="30" y="26" fill="#64748b" font-size="5" text-anchor="middle">Mm, Mb, Mk</text>
#             </g>
#         </g>
        
#         <!-- Paris Law -->
#         <g transform="translate(15, 180)">
#             <rect width="200" height="45" rx="6" fill="white" stroke="{AMBER}" stroke-width="1.5"/>
#             <circle cx="15" cy="22" r="10" fill="{AMBER}"/>
#             <text x="15" y="26" fill="white" font-size="8" text-anchor="middle" font-weight="700">4</text>
#             <text x="35" y="16" fill="{AMBER}" font-size="8" font-weight="600">Paris Law</text>
#             <text x="35" y="30" fill="{AMBER}" font-size="6">da/dN = C·ΔK^m</text>
#             <!-- Mini Paris curve -->
#             <g transform="translate(130, 5)">
#                 <rect width="60" height="35" rx="3" fill="{AMBER}10"/>
#                 <path d="M10 28 L20 28 L35 12 L50 8" fill="none" stroke="{AMBER}" stroke-width="1"/>
#                 <text x="30" y="32" fill="#64748b" font-size="5" text-anchor="middle">m₁={m1:.1f} m₂={m2:.1f}</text>
#             </g>
#         </g>
        
#         <!-- Grow Crack -->
#         <g transform="translate(15, 230)">
#             <rect width="200" height="20" rx="4" fill="white" stroke="{CYAN}" stroke-width="1.5"/>
#             <circle cx="15" cy="10" r="8" fill="{CYAN}"/>
#             <text x="15" y="13" fill="white" font-size="7" text-anchor="middle" font-weight="700">5</text>
#             <text x="30" y="14" fill="{CYAN}" font-size="7" font-weight="600">Grow:</text>
#             <text x="70" y="14" fill="#334155" font-size="6">a += da/dN × dN</text>
#         </g>
        
#     </g>
#     <!-- End loops -->
    
#     <!-- Loop back arrow -->
#     <path d="M245 330 L250 330 L250 30 L125 30 L125 38" fill="none" stroke="{PURPLE}" stroke-width="1" stroke-dasharray="3,2"/>
# </g>
# <!-- End YEAR LOOP -->

# <!-- Arrow to Results -->
# <line x1="{cx}" y1="465" x2="{cx}" y2="485" stroke="{PURPLE}" stroke-width="2"/>

# <!-- ================================================================== -->
# <!-- RESULTS -->
# <!-- ================================================================== -->
# <g transform="translate({cx-55}, 490)">
#     <rect width="110" height="40" rx="20" fill="{life_color}15" stroke="{life_color}" stroke-width="2"/>
#     <text x="55" y="18" fill="{life_color}" font-size="10" text-anchor="middle" font-weight="600">RESULTS</text>
#     <text x="55" y="32" fill="#64748b" font-size="7" text-anchor="middle">Kr={kr_str}, Lr={lr_str}</text>
# </g>

# <!-- ================================================================== -->
# <!-- INPUT ARROWS (specific to each block) -->
# <!-- ================================================================== -->
# <!-- Col 1 -> FAD -->
# {_input_arrow(input_x, 220, cx-115, PURPLE, "Col 1: Weld", "Kmat, σy")}

# <!-- Col 4 -> Geometry -->
# {_input_arrow(input_x, 270, cx-115, ORANGE, "Col 4: Geometry", "B, W")}

# <!-- Col 2 -> K Calc -->
# {_input_arrow(input_x, 320, cx-115, BLUE, "Col 2: Location", "K formula")}

# <!-- Col 5 -> Paris -->
# {_input_arrow(input_x, 370, cx-115, AMBER, "Col 5: Environment", "C, m, ΔKth")}

# <!-- Col 6 -> Loop -->
# {_input_arrow(input_x, 200, cx-115, CYAN, "Col 6: Histogram", "Pm, Pb, N")}
# '''


# def _loop_z1(init_a: float, init_2c: float, wt: float,
#              m1: float, m2: float, dk_th: float,
#              kr: Optional[float], lr: Optional[float], life_color: str) -> str:
#     """Expanded vertical flowchart with detailed blocks."""
    
#     kr_str = f'{kr:.3f}' if kr else '--'
#     lr_str = f'{lr:.3f}' if lr else '--'
    
#     cx = 380  # Main flow center
#     input_x = 30  # Input arrows start
    
#     # Build FAD point if available
#     fad_point = ''
#     if kr and lr:
#         fad_cx = 8 + min(lr/1.2, 1) * 70
#         fad_cy = 48 - min(kr, 1) * 38
#         fad_point = f'<circle cx="{fad_cx}" cy="{fad_cy}" r="4" fill="{life_color}" stroke="white" stroke-width="1"/>'
    
#     return f'''
# <!-- Section Header -->
# <text x="0" y="22" fill="{PURPLE}" font-size="13" font-weight="700" letter-spacing="0.1em">🔄 MAIN CALCULATION LOOP</text>
# <text x="300" y="22" fill="#94a3b8" font-size="10">Fatigue crack growth iteration</text>

# <!-- ================================================================== -->
# <!-- START NODE with Col 3 connection -->
# <!-- ================================================================== -->

# <!-- Input from Col 3 -->
# <g transform="translate({input_x}, 45)">
#     <rect width="140" height="55" rx="8" fill="{GREEN}10" stroke="{GREEN}" stroke-width="1.5"/>
#     <rect width="140" height="22" rx="8" fill="{GREEN}"/>
#     <text x="70" y="15" fill="white" font-size="8" text-anchor="middle" font-weight="600">Col 3: Initial Crack</text>
#     <text x="15" y="38" fill="#334155" font-size="8">a₀ = {init_a:.2f} mm</text>
#     <text x="15" y="50" fill="#334155" font-size="8">2c₀ = {init_2c:.1f} mm</text>
# </g>
# <path d="M{input_x + 140} 72 L{cx - 75} 72" fill="none" stroke="{GREEN}" stroke-width="2" stroke-dasharray="5,3"/>
# <path d="M{cx - 83} 68 L{cx - 70} 72 L{cx - 83} 76" fill="{GREEN}"/>

# <g transform="translate({cx - 70}, 50)">
#     <rect width="140" height="50" rx="25" fill="{GREEN}15" stroke="{GREEN}" stroke-width="2"/>
#     <text x="70" y="22" fill="{GREEN}" font-size="11" text-anchor="middle" font-weight="600">START</text>
#     <text x="70" y="38" fill="#64748b" font-size="8" text-anchor="middle">Initialize crack state</text>
# </g>

# <!-- Arrow to Year Loop -->
# <line x1="{cx}" y1="100" x2="{cx}" y2="130" stroke="{GREEN}" stroke-width="2"/>
# <circle cx="{cx}" cy="100" r="4" fill="{GREEN}"/>
# <path d="M{cx-5} 125 L{cx} 135 L{cx+5} 125" fill="{GREEN}"/>

# <!-- ================================================================== -->
# <!-- YEAR LOOP (outer) -->
# <!-- ================================================================== -->
# <g transform="translate({cx - 170}, 140)">
#     <rect width="340" height="750" rx="12" fill="#faf5ff03" stroke="{PURPLE}" stroke-width="2" stroke-dasharray="8,4"/>
    
#     <!-- Loop header -->
#     <rect x="12" y="8" width="130" height="26" rx="6" fill="{PURPLE}"/>
#     <text x="77" y="25" fill="white" font-size="9" text-anchor="middle" font-weight="600">YEAR LOOP</text>
#     <text x="155" y="25" fill="{PURPLE}" font-size="8">while is_stable AND year &lt; 60</text>
    
#     <!-- Year check diamond -->
#     <g transform="translate(170, 60)">
#         <polygon points="0,-25 32,0 0,25 -32,0" fill="#fef3c7" stroke="{AMBER}" stroke-width="2"/>
#         <text y="-5" fill="#92400e" font-size="9" text-anchor="middle" font-weight="600">year</text>
#         <text y="9" fill="#92400e" font-size="8" text-anchor="middle">&lt; 60?</text>
#     </g>
    
#     <!-- NO -> EXIT -->
#     <line x1="202" y1="60" x2="260" y2="60" stroke="{RED}" stroke-width="2"/>
#     <text x="225" y="50" fill="{RED}" font-size="9" font-weight="700">NO</text>
#     <g transform="translate(265, 38)">
#         <rect width="60" height="44" rx="6" fill="{RED}"/>
#         <text x="30" y="20" fill="white" font-size="10" text-anchor="middle" font-weight="700">EXIT</text>
#         <text x="30" y="35" fill="#fecaca" font-size="7" text-anchor="middle">MAX_YEARS</text>
#     </g>
    
#     <!-- YES -> continue -->
#     <line x1="170" y1="85" x2="170" y2="115" stroke="{GREEN}" stroke-width="2"/>
#     <text x="180" y="105" fill="{GREEN}" font-size="9" font-weight="700">YES</text>
#     <path d="M165 110 L170 120 L175 110" fill="{GREEN}"/>
    
#     <!-- ================================================================ -->
#     <!-- INCREMENT LOOP (middle) -->
#     <!-- ================================================================ -->
#     <g transform="translate(20, 125)">
#         <rect width="300" height="600" rx="10" fill="#f0f9ff03" stroke="{BLUE}" stroke-width="1.5" stroke-dasharray="6,3"/>
        
#         <rect x="10" y="6" width="150" height="24" rx="5" fill="{BLUE}"/>
#         <text x="85" y="22" fill="white" font-size="8" text-anchor="middle" font-weight="600">INCREMENT LOOP</text>
#         <text x="170" y="22" fill="{BLUE}" font-size="7">for i_inc in 0..100</text>
        
#         <!-- ============================================================ -->
#         <!-- BIN LOOP (inner) -->
#         <!-- ============================================================ -->
#         <g transform="translate(15, 40)">
#             <rect width="270" height="540" rx="8" fill="#fffbeb03" stroke="{AMBER}" stroke-width="1" stroke-dasharray="4,2"/>
            
#             <rect x="8" y="5" width="100" height="22" rx="4" fill="{AMBER}"/>
#             <text x="58" y="19" fill="white" font-size="7" text-anchor="middle" font-weight="600">BIN LOOP</text>
#             <text x="118" y="19" fill="{AMBER}" font-size="7">for i_bin in 0..87</text>

#             <!-- ======================================================== -->
#             <!-- STEP 1: FAD CHECK (with embedded FAD curve) -->
#             <!-- ======================================================== -->
#             <g transform="translate(15, 35)">
#                 <rect width="240" height="100" rx="8" fill="white" stroke="{GREEN}" stroke-width="2" filter="url(#shadow)"/>
#                 <rect width="240" height="26" rx="8" fill="{GREEN}"/>
#                 <rect y="20" width="240" height="6" fill="{GREEN}"/>
#                 <circle cx="18" cy="13" r="10" fill="white"/>
#                 <text x="18" y="17" fill="{GREEN}" font-size="10" text-anchor="middle" font-weight="700">1</text>
#                 <text x="130" y="17" fill="white" font-size="9" text-anchor="middle" font-weight="600">FAD Assessment</text>
                
#                 <!-- Content -->
#                 <text x="12" y="45" fill="#334155" font-size="8">Kr = K(Pm₀) / Kmat</text>
#                 <text x="12" y="60" fill="#334155" font-size="8">Lr = σref(Pm₀) / σy</text>
#                 <text x="12" y="75" fill="#94a3b8" font-size="7">Static loads: Pm₀=444 MPa</text>
                
#                 <!-- Embedded mini FAD curve -->
#                 <g transform="translate(145, 35)">
#                     <rect width="85" height="58" rx="4" fill="{GREEN}08" stroke="{GREEN}" stroke-width="0.5"/>
#                     <path d="M8 48 Q25 10 45 18 Q70 28 78 48" fill="{GREEN}20" stroke="{GREEN}" stroke-width="1.5"/>
#                     <line x1="8" y1="48" x2="78" y2="48" stroke="#cbd5e1" stroke-width="0.5"/>
#                     <line x1="8" y1="48" x2="8" y2="8" stroke="#cbd5e1" stroke-width="0.5"/>
#                     <text x="35" y="35" fill="{GREEN}" font-size="6" text-anchor="middle">Safe</text>
#                     {fad_point}
#                 </g>
#             </g>
            
#             <!-- FAD Decision -->
#             <g transform="translate(135, 145)">
#                 <polygon points="0,-20 25,0 0,20 -25,0" fill="#fef3c7" stroke="{AMBER}" stroke-width="1.5"/>
#                 <text y="-3" fill="#92400e" font-size="8" text-anchor="middle" font-weight="600">Safe?</text>
#                 <text y="10" fill="#92400e" font-size="6" text-anchor="middle">in FAD</text>
#             </g>
#             <line x1="160" y1="145" x2="200" y2="145" stroke="{RED}" stroke-width="1.5"/>
#             <text x="175" y="138" fill="{RED}" font-size="7">NO</text>
#             <g transform="translate(205, 130)">
#                 <rect width="50" height="30" rx="4" fill="{RED}"/>
#                 <text x="25" y="18" fill="white" font-size="8" text-anchor="middle" font-weight="600">EXIT</text>
#             </g>
#             <line x1="135" y1="165" x2="135" y2="185" stroke="{GREEN}" stroke-width="1.5"/>
#             <text x="145" y="180" fill="{GREEN}" font-size="7">YES</text>
            
#             <!-- ======================================================== -->
#             <!-- STEP 2: GEOMETRY CHECK (with embedded visual) -->
#             <!-- ======================================================== -->
#             <g transform="translate(15, 190)">
#                 <rect width="240" height="90" rx="8" fill="white" stroke="{ORANGE}" stroke-width="2" filter="url(#shadow)"/>
#                 <rect width="240" height="26" rx="8" fill="{ORANGE}"/>
#                 <rect y="20" width="240" height="6" fill="{ORANGE}"/>
#                 <circle cx="18" cy="13" r="10" fill="white"/>
#                 <text x="18" y="17" fill="{ORANGE}" font-size="10" text-anchor="middle" font-weight="700">2</text>
#                 <text x="130" y="17" fill="white" font-size="9" text-anchor="middle" font-weight="600">Geometry Check</text>
                
#                 <!-- Content -->
#                 <text x="12" y="45" fill="#334155" font-size="8">• a ≥ B? (through-wall)</text>
#                 <text x="12" y="60" fill="#334155" font-size="8">• a/c > 1.0? (invalid shape)</text>
#                 <text x="12" y="75" fill="#94a3b8" font-size="7">B = {wt:.1f} mm (wall thickness)</text>
                
#                 <!-- Embedded geometry visual -->
#                 <g transform="translate(150, 35)">
#                     <rect width="80" height="48" rx="4" fill="{ORANGE}08" stroke="{ORANGE}" stroke-width="0.5"/>
#                     <!-- Pipe cross-section -->
#                     <ellipse cx="40" cy="24" rx="30" ry="18" fill="none" stroke="{ORANGE}" stroke-width="1"/>
#                     <ellipse cx="40" cy="24" rx="22" ry="12" fill="white" stroke="{ORANGE}" stroke-width="0.5"/>
#                     <line x1="40" y1="6" x2="40" y2="14" stroke="{RED}" stroke-width="2"/>
#                     <text x="48" y="12" fill="{RED}" font-size="5">a</text>
#                     <text x="65" y="24" fill="#64748b" font-size="5">B</text>
#                 </g>
#             </g>
            
#             <!-- Geom Decision -->
#             <g transform="translate(135, 290)">
#                 <polygon points="0,-20 25,0 0,20 -25,0" fill="#fef3c7" stroke="{AMBER}" stroke-width="1.5"/>
#                 <text y="-3" fill="#92400e" font-size="8" text-anchor="middle" font-weight="600">OK?</text>
#                 <text y="10" fill="#92400e" font-size="6" text-anchor="middle">limits</text>
#             </g>
#             <line x1="160" y1="290" x2="200" y2="290" stroke="{RED}" stroke-width="1.5"/>
#             <text x="175" y="283" fill="{RED}" font-size="7">NO</text>
#             <g transform="translate(205, 275)">
#                 <rect width="50" height="30" rx="4" fill="{RED}"/>
#                 <text x="25" y="18" fill="white" font-size="8" text-anchor="middle" font-weight="600">EXIT</text>
#             </g>
#             <line x1="135" y1="310" x2="135" y2="330" stroke="{GREEN}" stroke-width="1.5"/>
#             <text x="145" y="325" fill="{GREEN}" font-size="7">YES</text>
            
#             <!-- ======================================================== -->
#             <!-- STEP 3: K CALCULATION (with embedded formula) -->
#             <!-- ======================================================== -->
#             <g transform="translate(15, 335)">
#                 <rect width="240" height="85" rx="8" fill="white" stroke="{PURPLE}" stroke-width="2" filter="url(#shadow)"/>
#                 <rect width="240" height="26" rx="8" fill="{PURPLE}"/>
#                 <rect y="20" width="240" height="6" fill="{PURPLE}"/>
#                 <circle cx="18" cy="13" r="10" fill="white"/>
#                 <text x="18" y="17" fill="{PURPLE}" font-size="10" text-anchor="middle" font-weight="700">3</text>
#                 <text x="130" y="17" fill="white" font-size="9" text-anchor="middle" font-weight="600">K Calculation</text>
                
#                 <!-- Embedded formula box -->
#                 <g transform="translate(12, 32)">
#                     <rect width="216" height="45" rx="4" fill="{PURPLE}08"/>
#                     <text x="108" y="18" fill="{PURPLE}" font-size="11" text-anchor="middle" font-weight="600" font-style="italic">K = M · fw · kt · Mk · Mm · σ√πa</text>
#                     <text x="108" y="35" fill="#64748b" font-size="7" text-anchor="middle">K₉₀ (depth direction) &amp; K₀ (surface direction)</text>
#                 </g>
#             </g>
            
#             <!-- Arrow to Paris -->
#             <line x1="135" y1="420" x2="135" y2="440" stroke="{PURPLE}" stroke-width="1.5"/>
#             <text x="145" y="435" fill="{PURPLE}" font-size="7" font-weight="600">ΔK</text>
            
#             <!-- ======================================================== -->
#             <!-- STEP 4: PARIS LAW (with embedded curve) -->
#             <!-- ======================================================== -->
#             <g transform="translate(15, 445)">
#                 <rect width="240" height="85" rx="8" fill="white" stroke="{AMBER}" stroke-width="2" filter="url(#shadow)"/>
#                 <rect width="240" height="26" rx="8" fill="{AMBER}"/>
#                 <rect y="20" width="240" height="6" fill="{AMBER}"/>
#                 <circle cx="18" cy="13" r="10" fill="white"/>
#                 <text x="18" y="17" fill="{AMBER}" font-size="10" text-anchor="middle" font-weight="700">4</text>
#                 <text x="130" y="17" fill="white" font-size="9" text-anchor="middle" font-weight="600">Paris Law</text>
                
#                 <!-- Content with formula -->
#                 <text x="12" y="42" fill="{AMBER}" font-size="10" font-weight="600">da/dN = C · ΔK^m</text>
#                 <text x="12" y="58" fill="#64748b" font-size="7">m₁ = {m1:.2f} (stage 1), m₂ = {m2:.2f} (stage 2)</text>
#                 <text x="12" y="72" fill="#94a3b8" font-size="7">ΔKth = {dk_th} MPa√m (threshold)</text>
                
#                 <!-- Embedded Paris curve -->
#                 <g transform="translate(155, 35)">
#                     <rect width="75" height="42" rx="4" fill="{AMBER}08" stroke="{AMBER}" stroke-width="0.5"/>
#                     <!-- Log-log Paris curve -->
#                     <line x1="10" y1="35" x2="65" y2="35" stroke="#cbd5e1" stroke-width="0.5"/>
#                     <line x1="10" y1="35" x2="10" y2="5" stroke="#cbd5e1" stroke-width="0.5"/>
#                     <path d="M15 32 L25 32 L35 22 L55 8" fill="none" stroke="{AMBER}" stroke-width="1.5"/>
#                     <circle cx="25" cy="32" r="2" fill="{AMBER}"/>
#                     <text x="25" y="40" fill="#64748b" font-size="4">ΔKth</text>
#                     <text x="5" y="20" fill="#64748b" font-size="4" transform="rotate(-90 5 20)">da/dN</text>
#                 </g>
#             </g>
            
#             <!-- Arrow to Grow -->
#             <line x1="135" y1="530" x2="135" y2="540" stroke="{AMBER}" stroke-width="1.5"/>
#             <text x="148" y="538" fill="{AMBER}" font-size="6">da/dN</text>
            
#             <!-- ======================================================== -->
#             <!-- STEP 5: GROW CRACK -->
#             <!-- ======================================================== -->
#             <g transform="translate(15, 545)">
#                 <rect width="240" height="45" rx="6" fill="white" stroke="{CYAN}" stroke-width="2"/>
#                 <rect width="240" height="24" rx="6" fill="{CYAN}"/>
#                 <rect y="18" width="240" height="6" fill="{CYAN}"/>
#                 <circle cx="18" cy="12" r="9" fill="white"/>
#                 <text x="18" y="16" fill="{CYAN}" font-size="9" text-anchor="middle" font-weight="700">5</text>
#                 <text x="130" y="15" fill="white" font-size="8" text-anchor="middle" font-weight="600">Grow Crack</text>
#                 <text x="12" y="38" fill="#334155" font-size="8" font-family="monospace">a += da/dN × dN   c += dc/dN × dN</text>
#             </g>
            
#             <!-- Bin loop back -->
#             <path d="M255 520 L262 520 L262 15 L130 15 L130 28" fill="none" stroke="{AMBER}" stroke-width="1" stroke-dasharray="3,2"/>
#             <text x="262" y="270" fill="{AMBER}" font-size="6" transform="rotate(90 262 270)">next bin -></text>
            
#         </g>
#         <!-- End BIN LOOP -->
        
#         <!-- Increment loop back -->
#         <path d="M285 570 L292 570 L292 18 L145 18 L145 35" fill="none" stroke="{BLUE}" stroke-width="1" stroke-dasharray="4,2"/>
#         <text x="292" y="300" fill="{BLUE}" font-size="7" transform="rotate(90 292 300)">next increment -></text>
        
#     </g>
#     <!-- End INCREMENT LOOP -->
    
#     <!-- Year loop back -->
#     <path d="M320 710 L330 710 L330 35 L165 35 L165 48" fill="none" stroke="{PURPLE}" stroke-width="1.5" stroke-dasharray="5,3"/>
#     <text x="330" y="380" fill="{PURPLE}" font-size="8" transform="rotate(90 330 380)">n_hist_loops++ next year -></text>
    
# </g>
# <!-- End YEAR LOOP -->

# <!-- Arrow to Results -->
# <line x1="{cx}" y1="890" x2="{cx}" y2="920" stroke="{PURPLE}" stroke-width="2"/>
# <path d="M{cx-5} 915 L{cx} 925 L{cx+5} 915" fill="{PURPLE}"/>

# <!-- ================================================================== -->
# <!-- RESULTS NODE -->
# <!-- ================================================================== -->
# <g transform="translate({cx - 70}, 930)">
#     <rect width="140" height="55" rx="27" fill="{life_color}15" stroke="{life_color}" stroke-width="2"/>
#     <text x="70" y="25" fill="{life_color}" font-size="12" text-anchor="middle" font-weight="600">RESULTS</text>
#     <text x="70" y="42" fill="#64748b" font-size="8" text-anchor="middle">Kr={kr_str}, Lr={lr_str}</text>
# </g>

# <!-- ================================================================== -->
# <!-- INPUT CONNECTIONS (from left side to specific blocks) -->
# <!-- ================================================================== -->

# <!-- Col 1 -> FAD Check -->
# <g transform="translate({input_x}, 320)">
#     <rect width="150" height="60" rx="8" fill="{PURPLE}10" stroke="{PURPLE}" stroke-width="1.5"/>
#     <rect width="150" height="24" rx="8" fill="{PURPLE}"/>
#     <text x="75" y="16" fill="white" font-size="8" text-anchor="middle" font-weight="600">Col 1: Weld Type</text>
#     <text x="12" y="40" fill="#334155" font-size="7">Kmat (fracture toughness)</text>
#     <text x="12" y="52" fill="#334155" font-size="7">σy, σu (material strength)</text>
# </g>
# <path d="M{input_x + 150} 350 L{cx - 155} 350" fill="none" stroke="{PURPLE}" stroke-width="1.5" stroke-dasharray="5,3"/>
# <path d="M{cx - 163} 346 L{cx - 150} 350 L{cx - 163} 354" fill="{PURPLE}"/>

# <!-- Col 4 -> Geometry Check -->
# <g transform="translate({input_x}, 480)">
#     <rect width="150" height="60" rx="8" fill="{ORANGE}10" stroke="{ORANGE}" stroke-width="1.5"/>
#     <rect width="150" height="24" rx="8" fill="{ORANGE}"/>
#     <text x="75" y="16" fill="white" font-size="8" text-anchor="middle" font-weight="600">Col 4: Geometry</text>
#     <text x="12" y="40" fill="#334155" font-size="7">B = {wt:.1f} mm (wall)</text>
#     <text x="12" y="52" fill="#334155" font-size="7">W, ri, ro (dimensions)</text>
# </g>
# <path d="M{input_x + 150} 510 L{cx - 155} 510" fill="none" stroke="{ORANGE}" stroke-width="1.5" stroke-dasharray="5,3"/>
# <path d="M{cx - 163} 506 L{cx - 150} 510 L{cx - 163} 514" fill="{ORANGE}"/>

# <!-- Col 2 -> K Calculation -->
# <g transform="translate({input_x}, 620)">
#     <rect width="150" height="60" rx="8" fill="{BLUE}10" stroke="{BLUE}" stroke-width="1.5"/>
#     <rect width="150" height="24" rx="8" fill="{BLUE}"/>
#     <text x="75" y="16" fill="white" font-size="8" text-anchor="middle" font-weight="600">Col 2: Crack Location</text>
#     <text x="12" y="40" fill="#334155" font-size="7">K formula selection</text>
#     <text x="12" y="52" fill="#334155" font-size="7">Mk factors (weld toe)</text>
# </g>
# <path d="M{input_x + 150} 650 L{cx - 155} 650" fill="none" stroke="{BLUE}" stroke-width="1.5" stroke-dasharray="5,3"/>
# <path d="M{cx - 163} 646 L{cx - 150} 650 L{cx - 163} 654" fill="{BLUE}"/>

# <!-- Col 5 -> Paris Law -->
# <g transform="translate({input_x}, 740)">
#     <rect width="150" height="60" rx="8" fill="{AMBER}10" stroke="{AMBER}" stroke-width="1.5"/>
#     <rect width="150" height="24" rx="8" fill="{AMBER}"/>
#     <text x="75" y="16" fill="white" font-size="8" text-anchor="middle" font-weight="600">Col 5: Environment</text>
#     <text x="12" y="40" fill="#334155" font-size="7">C, m (Paris constants)</text>
#     <text x="12" y="52" fill="#334155" font-size="7">ΔKth = {dk_th} (threshold)</text>
# </g>
# <path d="M{input_x + 150} 770 L{cx - 155} 770" fill="none" stroke="{AMBER}" stroke-width="1.5" stroke-dasharray="5,3"/>
# <path d="M{cx - 163} 766 L{cx - 150} 770 L{cx - 163} 774" fill="{AMBER}"/>

# <!-- Col 6 -> Bin Loop -->
# <g transform="translate({input_x}, 200)">
#     <rect width="150" height="60" rx="8" fill="{CYAN}10" stroke="{CYAN}" stroke-width="1.5"/>
#     <rect width="150" height="24" rx="8" fill="{CYAN}"/>
#     <text x="75" y="16" fill="white" font-size="8" text-anchor="middle" font-weight="600">Col 6: Histogram</text>
#     <text x="12" y="40" fill="#334155" font-size="7">Pm, Pb (stress bins)</text>
#     <text x="12" y="52" fill="#334155" font-size="7">N (cycles per bin)</text>
# </g>
# <path d="M{input_x + 150} 230 L{cx - 155} 310" fill="none" stroke="{CYAN}" stroke-width="1.5" stroke-dasharray="5,3"/>
# <path d="M{cx - 163} 306 L{cx - 150} 310 L{cx - 160} 317" fill="{CYAN}"/>
# '''



# """
# Main Loop Section - Ladder Style with YES directly under diamond

# - Processing blocks with decision diamonds to the right
# - YES flows straight down from diamond to next block
# - NO goes right to EXIT
# - Input arrows point directly to blocks (labels only for now)
# """

# from typing import Dict, Any, Optional
# from .layout import (
#     SECTION_MAIN_LOOP_Y,
#     PAD, HEADER_HEIGHT,
#     CORNER_R, ARROW_H, ARROW_W, GAP, CONN_R, STROKE,
#     Bounds, DiamondBounds,
# )
# from .flow import (
#     BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY, ORANGE, UNSELECTED,
#     Layers, line_v, line_h, arrow_down,
#     corner_dr, corner_dl, corner_rd, corner_ld,
# )


# def main_loop_section(data: Dict[str, Any]) -> str:
#     """Generate the MAIN LOOP section with ladder-style flow."""
    
#     init_a = data.get('init_a', data.get('a', 0.5))
#     init_2c = data.get('init_2c', data.get('2c', 2.0))
#     paris = data.get('paris', {'m1': 4.30, 'm2': 3.00, 'dk_th': 57})
#     final_kr = data.get('final_kr', None)
#     final_lr = data.get('final_lr', None)
#     life_color = data.get('life_color', GRAY)
#     wt = data.get('wt', 31.75)
    
#     m1 = paris.get('m1', 4.30)
#     m2 = paris.get('m2', 3.00)
#     dk_th = paris.get('dk_th', 57)
    
#     z0 = _loop_z0(init_a, init_2c, wt, m1, m2, dk_th, final_kr, final_lr, life_color)
#     z1 = _loop_z1(init_a, init_2c, wt, m1, m2, dk_th, final_kr, final_lr, life_color)
    
#     return f'''
# <g class="main-loop-section" transform="translate(30, {SECTION_MAIN_LOOP_Y})">
#     <g class="zoom-1-only">{z0}</g>
#     <g class="zoom-2">{z1}</g>
# </g>
# '''


# def _arrow_right(x1: int, y: int, x2: int, color: str) -> str:
#     """Horizontal arrow pointing right."""
#     return f'''<line x1="{x1}" y1="{y}" x2="{x2-6}" y2="{y}" stroke="{color}" stroke-width="1.5"/>
# <path d="M{x2-8} {y-4} L{x2} {y} L{x2-8} {y+4}" fill="{color}"/>'''


# def _arrow_down(x: int, y1: int, y2: int, color: str) -> str:
#     """Vertical arrow pointing down."""
#     return f'''<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2-6}" stroke="{color}" stroke-width="1.5"/>
# <path d="M{x-4} {y2-8} L{x} {y2} L{x+4} {y2-8}" fill="{color}"/>'''


# def _conn_dot(x: int, y: int, color: str) -> str:
#     """Connection dot."""
#     return f'<circle cx="{x}" cy="{y}" r="{CONN_R}" fill="{color}"/>'


# def _input_arrow(x1: int, y: int, x2: int, color: str, label: str) -> str:
#     """Dashed input arrow with label."""
#     return f'''<path d="M{x1} {y} L{x2-8} {y}" stroke="{color}" stroke-width="1.5" stroke-dasharray="5,3" fill="none"/>
# <path d="M{x2-10} {y-4} L{x2} {y} L{x2-10} {y+4}" fill="{color}"/>
# <text x="{x1+5}" y="{y-5}" fill="{color}" font-size="7" font-weight="600">{label}</text>'''


# def _loop_z0(init_a: float, init_2c: float, wt: float,
#              m1: float, m2: float, dk_th: float,
#              kr: Optional[float], lr: Optional[float], life_color: str) -> str:
#     """Compact ladder-style flowchart."""
    
#     kr_str = f'{kr:.3f}' if kr else '--'
#     lr_str = f'{lr:.3f}' if lr else '--'
    
#     # Layout
#     block_x = 120      # Block left edge
#     block_w = 130      # Block width
#     diamond_x = 310    # Diamond center
#     exit_x = 390       # Exit box left
    
#     # FAD point for mini curve
#     fad_point = ''
#     if kr and lr:
#         fad_cx = min(lr/1.2, 1) * 35
#         fad_cy = 24 - min(kr, 1) * 18
#         fad_point = f'<circle cx="{fad_cx}" cy="{fad_cy}" r="2" fill="{life_color}"/>'
    
#     return f'''
# <!-- Section Header -->
# <text x="0" y="18" fill="{PURPLE}" font-size="11" font-weight="700" letter-spacing="0.1em">🔄 MAIN CALCULATION LOOP</text>

# <!-- ================================================================== -->
# <!-- START NODE -->
# <!-- ================================================================== -->
# {_input_arrow(20, 52, block_x, GREEN, "Col 3: a₀, c₀")}
# <g transform="translate({block_x}, 40)">
#     <rect width="{block_w}" height="28" rx="14" fill="{GREEN}15" stroke="{GREEN}" stroke-width="2"/>
#     <text x="{block_w//2}" y="18" fill="{GREEN}" font-size="9" text-anchor="middle" font-weight="600">START</text>
# </g>

# <!-- Arrow down -->
# {_conn_dot(block_x + block_w//2, 68, GREEN)}
# {_arrow_down(block_x + block_w//2, 68, 90, GREEN)}

# <!-- ================================================================== -->
# <!-- LOOP CONTAINER -->
# <!-- ================================================================== -->
# <g transform="translate({block_x - 15}, 95)">
#     <rect width="330" height="380" rx="8" fill="#faf5ff05" stroke="{PURPLE}" stroke-width="1.5" stroke-dasharray="6,3"/>
#     <rect x="6" y="4" width="70" height="16" rx="3" fill="{PURPLE}"/>
#     <text x="41" y="15" fill="white" font-size="7" text-anchor="middle" font-weight="600">YEAR LOOP</text>
#     <text x="82" y="15" fill="{PURPLE}" font-size="6">&lt; 60 years</text>

#     <!-- ================================================================ -->
#     <!-- ROW 1: FAD Assessment -> Safe? diamond -> EXIT -->
#     <!-- ================================================================ -->
    
#     <!-- Input arrow -->
#     <g transform="translate(-85, 35)">
#         {_input_arrow(0, 22, 100, PURPLE, "Col 1: Kmat, σy")}
#     </g>
    
#     <!-- FAD Block -->
#     <g transform="translate(15, 30)">
#         <rect width="{block_w}" height="48" rx="6" fill="white" stroke="{GREEN}" stroke-width="1.5"/>
#         <rect width="{block_w}" height="18" rx="6" fill="{GREEN}"/>
#         <rect y="12" width="{block_w}" height="6" fill="{GREEN}"/>
#         <circle cx="12" cy="9" r="7" fill="white"/>
#         <text x="12" y="12" fill="{GREEN}" font-size="7" text-anchor="middle" font-weight="700">1</text>
#         <text x="72" y="12" fill="white" font-size="7" text-anchor="middle" font-weight="600">FAD Assessment</text>
#         <text x="8" y="32" fill="#334155" font-size="6">Kr = K/Kmat, Lr = σref/σy</text>
#         <text x="8" y="43" fill="#94a3b8" font-size="5">Static: Pm₀=444</text>
#         <!-- Mini FAD -->
#         <g transform="translate(90, 20)">
#             <path d="M0 24 Q8 4 18 7 Q32 14 38 24" fill="{GREEN}20" stroke="{GREEN}" stroke-width="0.8"/>
#             {fad_point}
#         </g>
#     </g>
    
#     <!-- Arrow to diamond -->
#     {_arrow_right(145, 54, 175, GREEN)}
    
#     <!-- Safe? Diamond -->
#     <g transform="translate(195, 54)">
#         <g transform="rotate(45)">
#             <rect x="-14" y="-14" width="28" height="28" rx="3" fill="#fef3c7" stroke="{AMBER}" stroke-width="1.5"/>
#         </g>
#         <text y="4" fill="#92400e" font-size="6" text-anchor="middle" font-weight="600">Safe?</text>
#     </g>
    
#     <!-- NO -> EXIT -->
#     {_arrow_right(215, 54, 260, RED)}
#     <text x="230" y="48" fill="{RED}" font-size="6" font-weight="600">NO</text>
#     <g transform="translate(265, 42)">
#         <rect width="40" height="24" rx="4" fill="{RED}"/>
#         <text x="20" y="15" fill="white" font-size="7" text-anchor="middle" font-weight="600">EXIT</text>
#     </g>
    
#     <!-- YES ↓ (directly under diamond) -->
#     <line x1="195" y1="74" x2="195" y2="95" stroke="{GREEN}" stroke-width="1.5"/>
#     <text x="203" y="88" fill="{GREEN}" font-size="6" font-weight="600">YES</text>

#     <!-- ================================================================ -->
#     <!-- ROW 2: Geometry Check -> OK? diamond -> EXIT -->
#     <!-- ================================================================ -->
    
#     <!-- Input arrow -->
#     <g transform="translate(-85, 120)">
#         {_input_arrow(0, 22, 100, ORANGE, "Col 4: B, W")}
#     </g>
    
#     <!-- Geometry Block (under diamond) -->
#     <g transform="translate(130, 100)">
#         <rect width="{block_w}" height="48" rx="6" fill="white" stroke="{ORANGE}" stroke-width="1.5"/>
#         <rect width="{block_w}" height="18" rx="6" fill="{ORANGE}"/>
#         <rect y="12" width="{block_w}" height="6" fill="{ORANGE}"/>
#         <circle cx="12" cy="9" r="7" fill="white"/>
#         <text x="12" y="12" fill="{ORANGE}" font-size="7" text-anchor="middle" font-weight="700">2</text>
#         <text x="72" y="12" fill="white" font-size="7" text-anchor="middle" font-weight="600">Geometry Check</text>
#         <text x="8" y="32" fill="#334155" font-size="6">a ≥ B? a/c > 1?</text>
#         <text x="8" y="43" fill="#94a3b8" font-size="5">B = {wt:.1f} mm</text>
#         <!-- Mini pipe -->
#         <g transform="translate(95, 22)">
#             <ellipse cx="15" cy="10" rx="12" ry="7" fill="none" stroke="{ORANGE}" stroke-width="0.8"/>
#             <ellipse cx="15" cy="10" rx="8" ry="4" fill="white" stroke="{ORANGE}" stroke-width="0.5"/>
#             <line x1="15" y1="3" x2="15" y2="7" stroke="{RED}" stroke-width="1.5"/>
#         </g>
#     </g>
    
#     <!-- Arrow to diamond -->
#     {_arrow_right(260, 124, 290, ORANGE)}
    
#     <!-- OK? Diamond -->
#     <g transform="translate(310, 124)">
#         <g transform="rotate(45)">
#             <rect x="-14" y="-14" width="28" height="28" rx="3" fill="#fef3c7" stroke="{AMBER}" stroke-width="1.5"/>
#         </g>
#         <text y="4" fill="#92400e" font-size="6" text-anchor="middle" font-weight="600">OK?</text>
#     </g>
    
#     <!-- NO -> EXIT (shares with row above) -->
#     <line x1="310" y1="104" x2="310" y2="66" stroke="{RED}" stroke-width="1" stroke-dasharray="3,2"/>
#     <path d="M310 66 L285 66" fill="none" stroke="{RED}" stroke-width="1" stroke-dasharray="3,2"/>
#     <text x="295" y="60" fill="{RED}" font-size="5">NO</text>
    
#     <!-- YES ↓ -->
#     <line x1="310" y1="144" x2="310" y2="170" stroke="{GREEN}" stroke-width="1.5"/>
#     <text x="318" y="160" fill="{GREEN}" font-size="6" font-weight="600">YES</text>

#     <!-- ================================================================ -->
#     <!-- ROW 3: K Calculation (no decision, straight down) -->
#     <!-- ================================================================ -->
    
#     <!-- Input arrow -->
#     <g transform="translate(-85, 195)">
#         {_input_arrow(0, 18, 100, BLUE, "Col 2: K formula")}
#     </g>
    
#     <!-- K Calc Block (under previous diamond) -->
#     <g transform="translate(245, 175)">
#         <rect width="{block_w}" height="38" rx="6" fill="white" stroke="{PURPLE}" stroke-width="1.5"/>
#         <rect width="{block_w}" height="16" rx="6" fill="{PURPLE}"/>
#         <rect y="10" width="{block_w}" height="6" fill="{PURPLE}"/>
#         <circle cx="12" cy="8" r="6" fill="white"/>
#         <text x="12" y="11" fill="{PURPLE}" font-size="6" text-anchor="middle" font-weight="700">3</text>
#         <text x="72" y="11" fill="white" font-size="6" text-anchor="middle" font-weight="600">K Calculation</text>
#         <text x="65" y="30" fill="{PURPLE}" font-size="7" text-anchor="middle" font-style="italic">K = Yσ√(πa)</text>
#     </g>
    
#     <!-- Arrow down with ΔK -->
#     <line x1="310" y1="213" x2="310" y2="235" stroke="{PURPLE}" stroke-width="1.5"/>
#     <text x="318" y="228" fill="{PURPLE}" font-size="6">ΔK</text>

#     <!-- ================================================================ -->
#     <!-- ROW 4: Paris Law -->
#     <!-- ================================================================ -->
    
#     <!-- Input arrow -->
#     <g transform="translate(-85, 260)">
#         {_input_arrow(0, 18, 100, AMBER, "Col 5: C, m")}
#     </g>
    
#     <!-- Paris Block -->
#     <g transform="translate(245, 240)">
#         <rect width="{block_w}" height="38" rx="6" fill="white" stroke="{AMBER}" stroke-width="1.5"/>
#         <rect width="{block_w}" height="16" rx="6" fill="{AMBER}"/>
#         <rect y="10" width="{block_w}" height="6" fill="{AMBER}"/>
#         <circle cx="12" cy="8" r="6" fill="white"/>
#         <text x="12" y="11" fill="{AMBER}" font-size="6" text-anchor="middle" font-weight="700">4</text>
#         <text x="72" y="11" fill="white" font-size="6" text-anchor="middle" font-weight="600">Paris Law</text>
#         <text x="65" y="30" fill="{AMBER}" font-size="7" text-anchor="middle">da/dN = C·ΔK^m</text>
#     </g>

#     <!-- Arrow down with da/dN -->
#     <line x1="310" y1="278" x2="310" y2="300" stroke="{AMBER}" stroke-width="1.5"/>
#     <text x="318" y="292" fill="{AMBER}" font-size="5">da/dN</text>

#     <!-- ================================================================ -->
#     <!-- ROW 5: Grow Crack -->
#     <!-- ================================================================ -->
    
#     <!-- Input arrow -->
#     <g transform="translate(-85, 320)">
#         {_input_arrow(0, 12, 100, CYAN, "Col 6: N cycles")}
#     </g>
    
#     <!-- Grow Block -->
#     <g transform="translate(245, 305)">
#         <rect width="{block_w}" height="28" rx="5" fill="white" stroke="{CYAN}" stroke-width="1.5"/>
#         <rect width="{block_w}" height="14" rx="5" fill="{CYAN}"/>
#         <rect y="8" width="{block_w}" height="6" fill="{CYAN}"/>
#         <circle cx="12" cy="7" r="5" fill="white"/>
#         <text x="12" y="10" fill="{CYAN}" font-size="5" text-anchor="middle" font-weight="700">5</text>
#         <text x="72" y="10" fill="white" font-size="6" text-anchor="middle" font-weight="600">Grow Crack</text>
#         <text x="65" y="23" fill="#334155" font-size="5" text-anchor="middle">a += da/dN × dN</text>
#     </g>
    
#     <!-- Loop back arrow -->
#     <path d="M310 333 L310 355 L320 355 L320 20 L195 20 L195 30" fill="none" stroke="{PURPLE}" stroke-width="1" stroke-dasharray="4,2"/>
#     <text x="322" y="190" fill="{PURPLE}" font-size="6" transform="rotate(90 322 190)">next iteration -></text>

# </g>
# <!-- End LOOP CONTAINER -->

# <!-- Arrow to Results -->
# {_arrow_down(block_x + block_w//2, 475, 500, PURPLE)}

# <!-- ================================================================== -->
# <!-- RESULTS NODE -->
# <!-- ================================================================== -->
# <g transform="translate({block_x}, 505)">
#     <rect width="{block_w}" height="28" rx="14" fill="{life_color}15" stroke="{life_color}" stroke-width="2"/>
#     <text x="{block_w//2}" y="18" fill="{life_color}" font-size="9" text-anchor="middle" font-weight="600">RESULTS</text>
# </g>
# '''


# def _loop_z1(init_a: float, init_2c: float, wt: float,
#              m1: float, m2: float, dk_th: float,
#              kr: Optional[float], lr: Optional[float], life_color: str) -> str:
#     """Expanded ladder-style flowchart."""
    
#     kr_str = f'{kr:.3f}' if kr else '--'
#     lr_str = f'{lr:.3f}' if lr else '--'
    
#     # Layout - expanded
#     block_w = 200
#     diamond_gap = 60
    
#     # FAD point
#     fad_point = ''
#     if kr and lr:
#         fad_cx = 8 + min(lr/1.2, 1) * 65
#         fad_cy = 50 - min(kr, 1) * 40
#         fad_point = f'<circle cx="{fad_cx}" cy="{fad_cy}" r="4" fill="{life_color}" stroke="white" stroke-width="1"/>'
    
#     return f'''
# <!-- Section Header -->
# <text x="0" y="22" fill="{PURPLE}" font-size="13" font-weight="700" letter-spacing="0.1em">🔄 MAIN CALCULATION LOOP</text>
# <text x="300" y="22" fill="#94a3b8" font-size="10">Ladder decision structure</text>

# <!-- ================================================================== -->
# <!-- START NODE -->
# <!-- ================================================================== -->
# {_input_arrow(30, 67, 150, GREEN, "Col 3: Initial crack a₀, c₀")}
# <g transform="translate(150, 45)">
#     <rect width="{block_w}" height="45" rx="22" fill="{GREEN}15" stroke="{GREEN}" stroke-width="2"/>
#     <text x="{block_w//2}" y="20" fill="{GREEN}" font-size="11" text-anchor="middle" font-weight="600">START</text>
#     <text x="{block_w//2}" y="35" fill="#64748b" font-size="8" text-anchor="middle">a = {init_a:.2f}, 2c = {init_2c:.1f}</text>
# </g>

# <!-- Arrow down -->
# {_conn_dot(250, 90, GREEN)}
# {_arrow_down(250, 90, 125, GREEN)}

# <!-- ================================================================== -->
# <!-- LOOP CONTAINER -->
# <!-- ================================================================== -->
# <g transform="translate(100, 130)">
#     <rect width="550" height="700" rx="12" fill="#faf5ff03" stroke="{PURPLE}" stroke-width="2" stroke-dasharray="8,4"/>
#     <rect x="10" y="8" width="100" height="22" rx="5" fill="{PURPLE}"/>
#     <text x="60" y="23" fill="white" font-size="9" text-anchor="middle" font-weight="600">YEAR LOOP</text>
#     <text x="120" y="23" fill="{PURPLE}" font-size="8">while year &lt; 60</text>

#     <!-- Inner loop label -->
#     <g transform="translate(20, 40)">
#         <rect width="510" height="640" rx="10" fill="#f0f9ff03" stroke="{BLUE}" stroke-width="1.5" stroke-dasharray="6,3"/>
#         <rect x="8" y="5" width="140" height="20" rx="4" fill="{BLUE}"/>
#         <text x="78" y="18" fill="white" font-size="8" text-anchor="middle" font-weight="600">INCREMENT × BIN</text>
#         <text x="158" y="18" fill="{BLUE}" font-size="7">100 × 87 iterations</text>

#         <!-- ================================================================ -->
#         <!-- ROW 1: FAD Assessment -> Safe? -> EXIT -->
#         <!-- ================================================================ -->
        
#         <!-- Input arrow -->
#         {_input_arrow(-90, 75, 30, PURPLE, "Col 1: Kmat, σy, σu")}
        
#         <!-- FAD Block -->
#         <g transform="translate(30, 40)">
#             <rect width="{block_w}" height="85" rx="8" fill="white" stroke="{GREEN}" stroke-width="2" filter="url(#shadow)"/>
#             <rect width="{block_w}" height="26" rx="8" fill="{GREEN}"/>
#             <rect y="20" width="{block_w}" height="6" fill="{GREEN}"/>
#             <circle cx="16" cy="13" r="9" fill="white"/>
#             <text x="16" y="17" fill="{GREEN}" font-size="9" text-anchor="middle" font-weight="700">1</text>
#             <text x="110" y="17" fill="white" font-size="9" text-anchor="middle" font-weight="600">FAD Assessment</text>
#             <text x="12" y="45" fill="#334155" font-size="8">Kr = K(Pm₀) / Kmat</text>
#             <text x="12" y="60" fill="#334155" font-size="8">Lr = σref(Pm₀) / σy</text>
#             <text x="12" y="75" fill="#94a3b8" font-size="7">Static: Pm₀ = 444 MPa</text>
#             <!-- Embedded FAD curve -->
#             <g transform="translate(115, 32)">
#                 <rect width="78" height="50" rx="4" fill="{GREEN}08" stroke="{GREEN}" stroke-width="0.5"/>
#                 <path d="M8 42 Q25 8 42 15 Q65 25 72 42" fill="{GREEN}20" stroke="{GREEN}" stroke-width="1.2"/>
#                 <line x1="8" y1="42" x2="72" y2="42" stroke="#cbd5e1" stroke-width="0.5"/>
#                 <line x1="8" y1="42" x2="8" y2="8" stroke="#cbd5e1" stroke-width="0.5"/>
#                 {fad_point}
#             </g>
#         </g>
        
#         <!-- Arrow to diamond -->
#         {_arrow_right(230, 82, 280, GREEN)}
        
#         <!-- Safe? Diamond -->
#         <g transform="translate(305, 82)">
#             <g transform="rotate(45)">
#                 <rect x="-20" y="-20" width="40" height="40" rx="4" fill="#fef3c7" stroke="{AMBER}" stroke-width="2"/>
#             </g>
#             <text y="-2" fill="#92400e" font-size="8" text-anchor="middle" font-weight="600">Safe?</text>
#             <text y="10" fill="#92400e" font-size="6" text-anchor="middle">in FAD</text>
#         </g>
        
#         <!-- NO -> EXIT -->
#         {_arrow_right(330, 82, 400, RED)}
#         <text x="355" y="73" fill="{RED}" font-size="8" font-weight="700">NO</text>
#         <g transform="translate(405, 62)">
#             <rect width="55" height="40" rx="5" fill="{RED}"/>
#             <text x="27" y="18" fill="white" font-size="9" text-anchor="middle" font-weight="700">EXIT</text>
#             <text x="27" y="32" fill="#fecaca" font-size="6" text-anchor="middle">FAD_FAIL</text>
#         </g>
        
#         <!-- YES ↓ directly under diamond -->
#         <line x1="305" y1="107" x2="305" y2="155" stroke="{GREEN}" stroke-width="2"/>
#         <text x="315" y="135" fill="{GREEN}" font-size="8" font-weight="700">YES</text>

#         <!-- ================================================================ -->
#         <!-- ROW 2: Geometry Check -> OK? -> EXIT -->
#         <!-- ================================================================ -->
        
#         <!-- Input arrow -->
#         {_input_arrow(-90, 210, 130, ORANGE, "Col 4: B, W, ri, ro")}
        
#         <!-- Geometry Block (positioned under previous diamond) -->
#         <g transform="translate(130, 160)">
#             <rect width="{block_w}" height="85" rx="8" fill="white" stroke="{ORANGE}" stroke-width="2" filter="url(#shadow)"/>
#             <rect width="{block_w}" height="26" rx="8" fill="{ORANGE}"/>
#             <rect y="20" width="{block_w}" height="6" fill="{ORANGE}"/>
#             <circle cx="16" cy="13" r="9" fill="white"/>
#             <text x="16" y="17" fill="{ORANGE}" font-size="9" text-anchor="middle" font-weight="700">2</text>
#             <text x="110" y="17" fill="white" font-size="9" text-anchor="middle" font-weight="600">Geometry Check</text>
#             <text x="12" y="45" fill="#334155" font-size="8">• a ≥ B? (through-wall)</text>
#             <text x="12" y="60" fill="#334155" font-size="8">• a/c > 1.0? (invalid)</text>
#             <text x="12" y="75" fill="#94a3b8" font-size="7">B = {wt:.1f} mm (wall thickness)</text>
#             <!-- Embedded pipe visual -->
#             <g transform="translate(125, 35)">
#                 <rect width="68" height="45" rx="4" fill="{ORANGE}08" stroke="{ORANGE}" stroke-width="0.5"/>
#                 <ellipse cx="34" cy="22" rx="25" ry="15" fill="none" stroke="{ORANGE}" stroke-width="1.2"/>
#                 <ellipse cx="34" cy="22" rx="16" ry="8" fill="white" stroke="{ORANGE}" stroke-width="0.6"/>
#                 <line x1="34" y1="7" x2="34" y2="15" stroke="{RED}" stroke-width="2.5"/>
#                 <text x="42" y="14" fill="{RED}" font-size="7" font-weight="600">a</text>
#             </g>
#         </g>
        
#         <!-- Arrow to diamond -->
#         {_arrow_right(330, 202, 380, ORANGE)}
        
#         <!-- OK? Diamond -->
#         <g transform="translate(405, 202)">
#             <g transform="rotate(45)">
#                 <rect x="-20" y="-20" width="40" height="40" rx="4" fill="#fef3c7" stroke="{AMBER}" stroke-width="2"/>
#             </g>
#             <text y="-2" fill="#92400e" font-size="8" text-anchor="middle" font-weight="600">OK?</text>
#             <text y="10" fill="#92400e" font-size="6" text-anchor="middle">limits</text>
#         </g>
        
#         <!-- NO -> routes up to shared EXIT -->
#         <path d="M405 177 L405 102 L460 102" fill="none" stroke="{RED}" stroke-width="1.5" stroke-dasharray="4,2"/>
#         <text x="410" y="140" fill="{RED}" font-size="7">NO</text>
        
#         <!-- YES ↓ directly under diamond -->
#         <line x1="405" y1="227" x2="405" y2="280" stroke="{GREEN}" stroke-width="2"/>
#         <text x="415" y="260" fill="{GREEN}" font-size="8" font-weight="700">YES</text>

#         <!-- ================================================================ -->
#         <!-- ROW 3: K Calculation -->
#         <!-- ================================================================ -->
        
#         <!-- Input arrow -->
#         {_input_arrow(-90, 320, 230, BLUE, "Col 2: K formula, Mk")}
        
#         <!-- K Calc Block (under previous diamond) -->
#         <g transform="translate(230, 285)">
#             <rect width="{block_w}" height="70" rx="8" fill="white" stroke="{PURPLE}" stroke-width="2" filter="url(#shadow)"/>
#             <rect width="{block_w}" height="26" rx="8" fill="{PURPLE}"/>
#             <rect y="20" width="{block_w}" height="6" fill="{PURPLE}"/>
#             <circle cx="16" cy="13" r="9" fill="white"/>
#             <text x="16" y="17" fill="{PURPLE}" font-size="9" text-anchor="middle" font-weight="700">3</text>
#             <text x="110" y="17" fill="white" font-size="9" text-anchor="middle" font-weight="600">K Calculation</text>
#             <!-- Formula box -->
#             <g transform="translate(10, 32)">
#                 <rect width="180" height="30" rx="4" fill="{PURPLE}08"/>
#                 <text x="90" y="14" fill="{PURPLE}" font-size="10" text-anchor="middle" font-weight="600" font-style="italic">K = M·fw·kt·Mk·Mm·σ√πa</text>
#                 <text x="90" y="26" fill="#64748b" font-size="6" text-anchor="middle">K₉₀ (depth) &amp; K₀ (surface)</text>
#             </g>
#         </g>
        
#         <!-- Arrow down with ΔK -->
#         <line x1="405" y1="355" x2="405" y2="400" stroke="{PURPLE}" stroke-width="2"/>
#         <text x="415" y="382" fill="{PURPLE}" font-size="8" font-weight="600">ΔK</text>

#         <!-- ================================================================ -->
#         <!-- ROW 4: Paris Law -->
#         <!-- ================================================================ -->
        
#         <!-- Input arrow -->
#         {_input_arrow(-90, 445, 230, AMBER, "Col 5: C, m, ΔKth")}
        
#         <!-- Paris Block -->
#         <g transform="translate(230, 405)">
#             <rect width="{block_w}" height="70" rx="8" fill="white" stroke="{AMBER}" stroke-width="2" filter="url(#shadow)"/>
#             <rect width="{block_w}" height="26" rx="8" fill="{AMBER}"/>
#             <rect y="20" width="{block_w}" height="6" fill="{AMBER}"/>
#             <circle cx="16" cy="13" r="9" fill="white"/>
#             <text x="16" y="17" fill="{AMBER}" font-size="9" text-anchor="middle" font-weight="700">4</text>
#             <text x="110" y="17" fill="white" font-size="9" text-anchor="middle" font-weight="600">Paris Law</text>
#             <text x="15" y="45" fill="{AMBER}" font-size="10" font-weight="600">da/dN = C · ΔK^m</text>
#             <text x="15" y="60" fill="#64748b" font-size="7">m₁={m1:.2f}, m₂={m2:.2f}, ΔKth={dk_th}</text>
#         </g>

#         <!-- Arrow down with da/dN -->
#         <line x1="405" y1="475" x2="405" y2="515" stroke="{AMBER}" stroke-width="2"/>
#         <text x="415" y="500" fill="{AMBER}" font-size="7">da/dN</text>

#         <!-- ================================================================ -->
#         <!-- ROW 5: Grow Crack -->
#         <!-- ================================================================ -->
        
#         <!-- Input arrow -->
#         {_input_arrow(-90, 555, 230, CYAN, "Col 6: N cycles per bin")}
        
#         <!-- Grow Block -->
#         <g transform="translate(230, 520)">
#             <rect width="{block_w}" height="50" rx="8" fill="white" stroke="{CYAN}" stroke-width="2"/>
#             <rect width="{block_w}" height="24" rx="8" fill="{CYAN}"/>
#             <rect y="18" width="{block_w}" height="6" fill="{CYAN}"/>
#             <circle cx="16" cy="12" r="8" fill="white"/>
#             <text x="16" y="16" fill="{CYAN}" font-size="8" text-anchor="middle" font-weight="700">5</text>
#             <text x="110" y="15" fill="white" font-size="8" text-anchor="middle" font-weight="600">Grow Crack</text>
#             <text x="100" y="40" fill="#334155" font-size="8" text-anchor="middle" font-family="monospace">a += da/dN × dN</text>
#         </g>
        
#         <!-- Loop back arrow -->
#         <path d="M430 545 L480 545 L480 15 L305 15 L305 35" fill="none" stroke="{BLUE}" stroke-width="1.5" stroke-dasharray="5,3"/>
#         <text x="485" y="280" fill="{BLUE}" font-size="8" transform="rotate(90 485 280)">next bin / increment -></text>
        
#     </g>
#     <!-- End inner loop -->
    
#     <!-- Year loop back -->
#     <path d="M535 660 L540 660 L540 8 L150 8 L150 35" fill="none" stroke="{PURPLE}" stroke-width="2" stroke-dasharray="6,4"/>
#     <text x="545" y="340" fill="{PURPLE}" font-size="9" transform="rotate(90 545 340)">next year -></text>

# </g>
# <!-- End LOOP CONTAINER -->

# <!-- Arrow to Results -->
# {_arrow_down(250, 830, 865, PURPLE)}

# <!-- ================================================================== -->
# <!-- RESULTS NODE -->
# <!-- ================================================================== -->
# <g transform="translate(150, 870)">
#     <rect width="{block_w}" height="50" rx="25" fill="{life_color}15" stroke="{life_color}" stroke-width="2"/>
#     <text x="{block_w//2}" y="22" fill="{life_color}" font-size="11" text-anchor="middle" font-weight="600">RESULTS</text>
#     <text x="{block_w//2}" y="38" fill="#64748b" font-size="8" text-anchor="middle">Kr = {kr_str}, Lr = {lr_str}</text>
# </g>
# '''



















# """
# Main Loop Section - Using Standard Library Patterns

# Properly uses:
# - Layers class for organized rendering
# - conn_arrow, add_dot for connections (circle -> arrow head)
# - render_box, render_diamond, render_result for elements
# - Standard sizing consistent with input columns
# """

# from typing import Dict, Any, Optional
# from .layout import (
#     SECTION_MAIN_LOOP_Y,
#     PAD, HEADER_HEIGHT, HEADER_HEIGHT_SM,
#     CORNER_R, ARROW_H, ARROW_W, GAP, CONN_R, STROKE,
#     FLOW_DIAMOND_R, FLOW_DIAMOND_SM_R,
#     Bounds, DiamondBounds,
# )
# from .flow import (
#     BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY, ORANGE, UNSELECTED,
#     Layers, line_v, line_h, arrow_down, arrow_right,
#     corner_dr, corner_dl, corner_rd, corner_ld,
# )
# from .input_helpers import (
#     add_dot, conn_arrow, conn_line,
#     render_box, render_diamond, render_result,
# )


# def main_loop_section(data: Dict[str, Any]) -> str:
#     """Generate the MAIN LOOP section."""
    
#     init_a = data.get('init_a', data.get('a', 0.5))
#     init_2c = data.get('init_2c', data.get('2c', 2.0))
#     paris = data.get('paris', {'m1': 4.30, 'm2': 3.00, 'dk_th': 57})
#     final_kr = data.get('final_kr', None)
#     final_lr = data.get('final_lr', None)
#     life_color = data.get('life_color', GRAY)
#     wt = data.get('wt', 31.75)
    
#     m1 = paris.get('m1', 4.30)
#     m2 = paris.get('m2', 3.00)
#     dk_th = paris.get('dk_th', 57)
    
#     z0 = _loop_z0(init_a, init_2c, wt, m1, m2, dk_th, final_kr, final_lr, life_color)
#     z1 = _loop_z1(init_a, init_2c, wt, m1, m2, dk_th, final_kr, final_lr, life_color)
    
#     return f'''
# <g class="main-loop-section" transform="translate(30, {SECTION_MAIN_LOOP_Y})">
#     <g class="zoom-1-only">{z0}</g>
#     <g class="zoom-2">{z1}</g>
# </g>
# '''


# def _render_process_card(x: int, y: int, w: int, h: int, color: str,
#                          num: str, title: str, lines: list, hdr_h: int = 28) -> str:
#     """Render a numbered process card with header."""
#     content = '\n'.join([
#         f'<text x="12" y="{hdr_h + 18 + i*14}" fill="#334155" font-size="9">{line}</text>'
#         for i, line in enumerate(lines)
#     ])
    
#     return f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="{w}" height="{hdr_h}" rx="8" fill="{color}"/>
# <rect y="{hdr_h-8}" width="{w}" height="8" fill="{color}"/>
# <circle cx="20" cy="{hdr_h//2}" r="12" fill="white"/>
# <text x="20" y="{hdr_h//2+5}" fill="{color}" font-size="11" text-anchor="middle" font-weight="700">{num}</text>
# <text x="{w//2 + 15}" y="{hdr_h//2+5}" fill="white" font-size="11" text-anchor="middle" font-weight="600">{title}</text>
# {content}
# </g>'''


# def _render_exit_box(x: int, y: int, label: str) -> str:
#     """Render red EXIT box."""
#     return f'''<g transform="translate({x},{y})">
# <rect width="70" height="45" rx="6" fill="{RED}"/>
# <text x="35" y="20" fill="white" font-size="11" text-anchor="middle" font-weight="700">EXIT</text>
# <text x="35" y="35" fill="#fecaca" font-size="8" text-anchor="middle">{label}</text>
# </g>'''


# def _loop_z0(init_a: float, init_2c: float, wt: float,
#              m1: float, m2: float, dk_th: float,
#              kr: Optional[float], lr: Optional[float], life_color: str) -> str:
#     """Compact main loop view."""
    
#     layers = Layers()
    
#     kr_str = f'{kr:.3f}' if kr else '--'
#     lr_str = f'{lr:.3f}' if lr else '--'
    
#     # Layout constants
#     cx = 250  # Center x for main flow
#     card_w = 200
#     card_h = 90
#     diamond_r = FLOW_DIAMOND_R
    
#     # Header
#     header = f'''
# <text x="0" y="18" fill="{PURPLE}" font-size="12" font-weight="700" letter-spacing="0.08em">🔄 MAIN CALCULATION LOOP</text>
# <text x="280" y="18" fill="#94a3b8" font-size="9">Years -> Increments -> Bins</text>
# '''
    
#     # ===============================================================
#     # START pill
#     # ===============================================================
#     start_y = 45
#     layers.add_elem(f'''<g transform="translate({cx - 70},{start_y})">
# <rect width="140" height="45" rx="22" fill="{GREEN}15" stroke="{GREEN}" stroke-width="2"/>
# <text x="70" y="20" fill="{GREEN}" font-size="11" text-anchor="middle" font-weight="600">START</text>
# <text x="70" y="35" fill="#64748b" font-size="8" text-anchor="middle">a₀={init_a:.2f}, 2c₀={init_2c:.1f}</text>
# </g>''')
    
#     # Input arrow from Col 3
#     layers.add_elem(f'''
# <text x="30" y="{start_y + 20}" fill="{GREEN}" font-size="8" font-weight="600">Col 3</text>
# <line x1="60" y1="{start_y + 17}" x2="{cx - 75}" y2="{start_y + 17}" stroke="{GREEN}" stroke-width="1.5" stroke-dasharray="5,3"/>
# <circle cx="60" cy="{start_y + 17}" r="{CONN_R}" fill="{GREEN}"/>
# ''')
    
#     # Arrow START -> Loop
#     conn_arrow(layers, cx, start_y + 45, start_y + 100, GREEN)
    
#     # ===============================================================
#     # LOOP CONTAINER
#     # ===============================================================
#     loop_y = start_y + 105
#     loop_h = 420
    
#     layers.add_elem(f'''<g transform="translate(50, {loop_y})">
# <rect width="480" height="{loop_h}" rx="10" fill="#faf5ff05" stroke="{PURPLE}" stroke-width="2" stroke-dasharray="6,3"/>
# <rect x="8" y="6" width="90" height="22" rx="4" fill="{PURPLE}"/>
# <text x="53" y="21" fill="white" font-size="9" text-anchor="middle" font-weight="600">YEAR LOOP</text>
# <text x="108" y="21" fill="{PURPLE}" font-size="8">&lt; 60 years</text>
# </g>''')
    
#     # ===============================================================
#     # ROW 1: FAD Assessment
#     # ===============================================================
#     fad_y = loop_y + 45
#     fad_x = 70
    
#     # Input arrow Col 1
#     layers.add_elem(f'''
# <text x="10" y="{fad_y + 45}" fill="{PURPLE}" font-size="7" font-weight="600">Col 1</text>
# <text x="10" y="{fad_y + 55}" fill="#94a3b8" font-size="6">Kmat, σy</text>
# <line x1="35" y1="{fad_y + 50}" x2="{fad_x - 5}" y2="{fad_y + 50}" stroke="{PURPLE}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <circle cx="35" cy="{fad_y + 50}" r="{CONN_R}" fill="{PURPLE}"/>
# ''')
    
#     layers.add_elem(_render_process_card(fad_x, fad_y, card_w, card_h, GREEN, "1", "FAD Assessment", [
#         "Kr = K(Pm₀) / Kmat",
#         "Lr = σref(Pm₀) / σy",
#         "! Static: Pm₀=444 MPa",
#         "Check: Kr ≤ f(Lr)"
#     ]))
    
#     # FAD -> Diamond
#     fad_diamond_x = fad_x + card_w + 60
#     fad_diamond_y = fad_y + card_h // 2
#     add_dot(layers, fad_x + card_w, fad_diamond_y, GREEN)
#     layers.add_conn(f'''
# {line_h(fad_x + card_w + CONN_R, fad_diamond_y, fad_diamond_x - diamond_r - 5, GREEN)}
# {arrow_right(fad_diamond_x - diamond_r, fad_diamond_y, GREEN)}
# ''', True)
    
#     d1_svg, d1_b = render_diamond(fad_diamond_x, fad_diamond_y, diamond_r, AMBER, "Safe?")
#     layers.add_elem(d1_svg)
    
#     # NO -> EXIT
#     exit_x = fad_diamond_x + diamond_r + 50
#     add_dot(layers, fad_diamond_x + diamond_r, fad_diamond_y, RED)
#     layers.add_conn(f'''
# {line_h(fad_diamond_x + diamond_r + CONN_R, fad_diamond_y, exit_x - 5, RED)}
# {arrow_right(exit_x, fad_diamond_y, RED)}
# ''', True)
#     layers.add_elem(f'<text x="{fad_diamond_x + diamond_r + 15}" y="{fad_diamond_y - 8}" fill="{RED}" font-size="9" font-weight="600">NO</text>')
#     layers.add_elem(_render_exit_box(exit_x + 5, fad_diamond_y - 22, "FAD_FAIL"))
    
#     # YES ↓
#     geom_y = fad_y + card_h + 50
#     add_dot(layers, fad_diamond_x, fad_diamond_y + diamond_r, GREEN)
#     layers.add_conn(f'''
# {line_v(fad_diamond_x, fad_diamond_y + diamond_r + CONN_R, geom_y - 5 - ARROW_H, GREEN)}
# {arrow_down(fad_diamond_x, geom_y - 5, GREEN)}
# ''', True)
#     layers.add_elem(f'<text x="{fad_diamond_x + 8}" y="{fad_diamond_y + diamond_r + 20}" fill="{GREEN}" font-size="9" font-weight="600">YES</text>')
    
#     # ===============================================================
#     # ROW 2: Geometry Check
#     # ===============================================================
#     geom_x = fad_diamond_x - card_w // 2
    
#     # Input arrow Col 4
#     layers.add_elem(f'''
# <text x="10" y="{geom_y + 45}" fill="{ORANGE}" font-size="7" font-weight="600">Col 4</text>
# <text x="10" y="{geom_y + 55}" fill="#94a3b8" font-size="6">B, W</text>
# <line x1="35" y1="{geom_y + 50}" x2="{geom_x - 5}" y2="{geom_y + 50}" stroke="{ORANGE}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <circle cx="35" cy="{geom_y + 50}" r="{CONN_R}" fill="{ORANGE}"/>
# ''')
    
#     layers.add_elem(_render_process_card(geom_x, geom_y, card_w, card_h, ORANGE, "2", "Geometry Check", [
#         "a ≥ B -> through-wall",
#         "a/c > 1.0 -> invalid shape",
#         f"B = {wt:.1f} mm (wall)",
#         "Limits per BS7910"
#     ]))
    
#     # Geometry -> Diamond
#     geom_diamond_x = geom_x + card_w + 60
#     geom_diamond_y = geom_y + card_h // 2
#     add_dot(layers, geom_x + card_w, geom_diamond_y, ORANGE)
#     layers.add_conn(f'''
# {line_h(geom_x + card_w + CONN_R, geom_diamond_y, geom_diamond_x - diamond_r - 5, ORANGE)}
# {arrow_right(geom_diamond_x - diamond_r, geom_diamond_y, ORANGE)}
# ''', True)
    
#     d2_svg, d2_b = render_diamond(geom_diamond_x, geom_diamond_y, diamond_r, AMBER, "OK?")
#     layers.add_elem(d2_svg)
    
#     # NO -> EXIT (route up to shared exit)
#     layers.add_conn(f'''
# <path d="M{geom_diamond_x} {geom_diamond_y - diamond_r} L{geom_diamond_x} {fad_diamond_y + 22} L{exit_x + 75} {fad_diamond_y + 22}" 
#       fill="none" stroke="{RED}" stroke-width="1.5" stroke-dasharray="4,2"/>
# ''', True)
#     layers.add_elem(f'<text x="{geom_diamond_x + 8}" y="{geom_diamond_y - diamond_r - 5}" fill="{RED}" font-size="8">NO</text>')
    
#     # YES ↓
#     k_y = geom_y + card_h + 45
#     add_dot(layers, geom_diamond_x, geom_diamond_y + diamond_r, GREEN)
#     layers.add_conn(f'''
# {line_v(geom_diamond_x, geom_diamond_y + diamond_r + CONN_R, k_y - 5 - ARROW_H, GREEN)}
# {arrow_down(geom_diamond_x, k_y - 5, GREEN)}
# ''', True)
#     layers.add_elem(f'<text x="{geom_diamond_x + 8}" y="{geom_diamond_y + diamond_r + 20}" fill="{GREEN}" font-size="9" font-weight="600">YES</text>')
    
#     # ===============================================================
#     # ROW 3: K Calculation
#     # ===============================================================
#     k_x = geom_diamond_x - card_w // 2
#     k_h = 70
    
#     # Input arrow Col 2
#     layers.add_elem(f'''
# <text x="10" y="{k_y + 35}" fill="{BLUE}" font-size="7" font-weight="600">Col 2</text>
# <text x="10" y="{k_y + 45}" fill="#94a3b8" font-size="6">K formula</text>
# <line x1="35" y1="{k_y + 40}" x2="{k_x - 5}" y2="{k_y + 40}" stroke="{BLUE}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <circle cx="35" cy="{k_y + 40}" r="{CONN_R}" fill="{BLUE}"/>
# ''')
    
#     layers.add_elem(_render_process_card(k_x, k_y, card_w, k_h, PURPLE, "3", "K Calculation", [
#         "K = M·fw·kt·Mk·Mm·σ√πa",
#         "K₉₀ (depth), K₀ (surface)"
#     ]))
    
#     # Arrow K -> Paris
#     paris_y = k_y + k_h + 35
#     conn_arrow(layers, k_x + card_w // 2, k_y + k_h, paris_y, PURPLE)
#     layers.add_elem(f'<text x="{k_x + card_w // 2 + 10}" y="{k_y + k_h + 20}" fill="{PURPLE}" font-size="8" font-weight="600">ΔK</text>')
    
#     # ===============================================================
#     # ROW 4: Paris Law
#     # ===============================================================
#     paris_x = k_x
#     paris_h = 70
    
#     # Input arrow Col 5
#     layers.add_elem(f'''
# <text x="10" y="{paris_y + 35}" fill="{AMBER}" font-size="7" font-weight="600">Col 5</text>
# <text x="10" y="{paris_y + 45}" fill="#94a3b8" font-size="6">C, m</text>
# <line x1="35" y1="{paris_y + 40}" x2="{paris_x - 5}" y2="{paris_y + 40}" stroke="{AMBER}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <circle cx="35" cy="{paris_y + 40}" r="{CONN_R}" fill="{AMBER}"/>
# ''')
    
#     layers.add_elem(_render_process_card(paris_x, paris_y, card_w, paris_h, AMBER, "4", "Paris Law", [
#         "da/dN = C · ΔK^m",
#         f"ΔKth = {dk_th} MPa√m"
#     ]))
    
#     # Arrow Paris -> Grow
#     grow_y = paris_y + paris_h + 35
#     conn_arrow(layers, paris_x + card_w // 2, paris_y + paris_h, grow_y, AMBER)
#     layers.add_elem(f'<text x="{paris_x + card_w // 2 + 10}" y="{paris_y + paris_h + 20}" fill="{AMBER}" font-size="7">da/dN</text>')
    
#     # ===============================================================
#     # ROW 5: Grow Crack
#     # ===============================================================
#     grow_x = paris_x
#     grow_h = 55
    
#     # Input arrow Col 6
#     layers.add_elem(f'''
# <text x="10" y="{grow_y + 28}" fill="{CYAN}" font-size="7" font-weight="600">Col 6</text>
# <text x="10" y="{grow_y + 38}" fill="#94a3b8" font-size="6">N cycles</text>
# <line x1="35" y1="{grow_y + 33}" x2="{grow_x - 5}" y2="{grow_y + 33}" stroke="{CYAN}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <circle cx="35" cy="{grow_y + 33}" r="{CONN_R}" fill="{CYAN}"/>
# ''')
    
#     layers.add_elem(_render_process_card(grow_x, grow_y, card_w, grow_h, CYAN, "5", "Grow Crack", [
#         "a += da/dN × dN"
#     ]))
    
#     # ===============================================================
#     # Loop back arrow (outside cards)
#     # ===============================================================
#     loop_back_x = 520
#     layers.add_elem(f'''
# <path d="M{grow_x + card_w // 2} {grow_y + grow_h + 5} 
#          L{grow_x + card_w // 2} {grow_y + grow_h + 20}
#          L{loop_back_x} {grow_y + grow_h + 20}
#          L{loop_back_x} {loop_y + 15}
#          L{cx} {loop_y + 15}
#          L{cx} {loop_y + 30}" 
#       fill="none" stroke="{PURPLE}" stroke-width="1.5" stroke-dasharray="5,3"/>
# <circle cx="{grow_x + card_w // 2}" cy="{grow_y + grow_h + 5}" r="{CONN_R}" fill="{PURPLE}"/>
# {arrow_down(cx, loop_y + 35, PURPLE)}
# <text x="{loop_back_x + 5}" y="{(loop_y + grow_y + grow_h) // 2}" fill="{PURPLE}" font-size="7" transform="rotate(90 {loop_back_x + 5} {(loop_y + grow_y + grow_h) // 2})">next iteration -></text>
# ''')
    
#     # ===============================================================
#     # RESULTS
#     # ===============================================================
#     results_y = loop_y + loop_h + 30
    
#     conn_arrow(layers, cx, loop_y + loop_h, results_y, PURPLE)
    
#     layers.add_elem(f'''<g transform="translate({cx - 90},{results_y})">
# <rect width="180" height="55" rx="27" fill="{life_color}15" stroke="{life_color}" stroke-width="2"/>
# <text x="90" y="22" fill="{life_color}" font-size="12" text-anchor="middle" font-weight="600">RESULTS</text>
# <text x="90" y="40" fill="#64748b" font-size="8" text-anchor="middle">Kr={kr_str} Lr={lr_str} -> Output</text>
# </g>''')
    
#     return header + layers.render()


# def _loop_z1(init_a: float, init_2c: float, wt: float,
#              m1: float, m2: float, dk_th: float,
#              kr: Optional[float], lr: Optional[float], life_color: str) -> str:
#     """Expanded main loop view with full details."""
    
#     layers = Layers()
    
#     kr_str = f'{kr:.3f}' if kr else '--'
#     lr_str = f'{lr:.3f}' if lr else '--'
    
#     # Layout constants - larger for expanded view
#     cx = 320
#     card_w = 260
#     card_h = 130
#     diamond_r = FLOW_DIAMOND_R + 5
    
#     # FAD curve mini visual
#     fad_point = ''
#     if kr and lr:
#         fad_px = 15 + min(lr/1.2, 1) * 80
#         fad_py = 75 - min(kr, 1) * 55
#         fad_point = f'<circle cx="{fad_px}" cy="{fad_py}" r="5" fill="{life_color}" stroke="white" stroke-width="1.5"/>'
    
#     header = f'''
# <text x="0" y="22" fill="{PURPLE}" font-size="14" font-weight="700" letter-spacing="0.08em">🔄 MAIN CALCULATION LOOP</text>
# <text x="320" y="22" fill="#94a3b8" font-size="10">fCrackGrow6: Years -> Increments (100) -> Bins (87)</text>
# '''
    
#     # ===============================================================
#     # START pill
#     # ===============================================================
#     start_y = 55
#     layers.add_elem(f'''<g transform="translate({cx - 90},{start_y})">
# <rect width="180" height="55" rx="27" fill="{GREEN}15" stroke="{GREEN}" stroke-width="2"/>
# <text x="90" y="22" fill="{GREEN}" font-size="12" text-anchor="middle" font-weight="600">INITIALIZATION</text>
# <text x="90" y="40" fill="#334155" font-size="9" text-anchor="middle">a₀ = {init_a:.2f} mm, 2c₀ = {init_2c:.1f} mm</text>
# </g>''')
    
#     # Input arrow from Col 3
#     layers.add_elem(f'''
# <g transform="translate(20, {start_y + 5})">
# <rect width="100" height="45" rx="6" fill="{GREEN}10" stroke="{GREEN}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <text x="50" y="18" fill="{GREEN}" font-size="8" text-anchor="middle" font-weight="600">Col 3: Initial Crack</text>
# <text x="50" y="32" fill="#64748b" font-size="7" text-anchor="middle">a₀, c₀ values</text>
# </g>
# <line x1="120" y1="{start_y + 27}" x2="{cx - 95}" y2="{start_y + 27}" stroke="{GREEN}" stroke-width="1.5" stroke-dasharray="5,3"/>
# <circle cx="120" cy="{start_y + 27}" r="{CONN_R}" fill="{GREEN}"/>
# {arrow_right(cx - 90, start_y + 27, GREEN)}
# ''')
    
#     # Arrow START -> Loop
#     conn_arrow(layers, cx, start_y + 55, start_y + 125, GREEN)
    
#     # ===============================================================
#     # LOOP CONTAINER
#     # ===============================================================
#     loop_y = start_y + 130
#     loop_h = 750
#     loop_w = 620
    
#     layers.add_elem(f'''<g transform="translate(40, {loop_y})">
# <rect width="{loop_w}" height="{loop_h}" rx="12" fill="#faf5ff03" stroke="{PURPLE}" stroke-width="2" stroke-dasharray="8,4"/>
# <rect x="10" y="8" width="110" height="26" rx="5" fill="{PURPLE}"/>
# <text x="65" y="25" fill="white" font-size="10" text-anchor="middle" font-weight="600">YEAR LOOP</text>
# <text x="130" y="25" fill="{PURPLE}" font-size="9">while is_stable AND year &lt; 60</text>
# </g>''')
    
#     # Inner loop container
#     inner_y = loop_y + 45
#     inner_h = 685
#     layers.add_elem(f'''<g transform="translate(55, {inner_y})">
# <rect width="{loop_w - 30}" height="{inner_h}" rx="10" fill="#f0f9ff03" stroke="{BLUE}" stroke-width="1.5" stroke-dasharray="6,3"/>
# <rect x="8" y="5" width="170" height="22" rx="4" fill="{BLUE}"/>
# <text x="93" y="19" fill="white" font-size="9" text-anchor="middle" font-weight="600">INCREMENT × BIN LOOP</text>
# <text x="190" y="19" fill="{BLUE}" font-size="8">100 × 87 = 8,700 iter/year</text>
# </g>''')
    
#     # ===============================================================
#     # ROW 1: FAD Assessment
#     # ===============================================================
#     fad_y = inner_y + 40
#     fad_x = 75
    
#     # Input card Col 1
#     layers.add_elem(f'''
# <g transform="translate(10, {fad_y + 30})">
# <rect width="55" height="70" rx="5" fill="{PURPLE}10" stroke="{PURPLE}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <text x="27" y="15" fill="{PURPLE}" font-size="7" text-anchor="middle" font-weight="600">Col 1</text>
# <text x="27" y="28" fill="#64748b" font-size="6" text-anchor="middle">Weld</text>
# <text x="27" y="42" fill="#94a3b8" font-size="6" text-anchor="middle">Kmat</text>
# <text x="27" y="54" fill="#94a3b8" font-size="6" text-anchor="middle">σy, σu</text>
# </g>
# <line x1="65" y1="{fad_y + 65}" x2="{fad_x - 5}" y2="{fad_y + 65}" stroke="{PURPLE}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <circle cx="65" cy="{fad_y + 65}" r="{CONN_R}" fill="{PURPLE}"/>
# {arrow_right(fad_x, fad_y + 65, PURPLE)}
# ''')
    
#     # FAD card with embedded FAD curve
#     fad_h = 145
#     layers.add_elem(f'''<g transform="translate({fad_x},{fad_y})">
# <rect width="{card_w}" height="{fad_h}" rx="10" fill="white" stroke="{GREEN}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="{card_w}" height="32" rx="10" fill="{GREEN}"/>
# <rect y="24" width="{card_w}" height="8" fill="{GREEN}"/>
# <circle cx="22" cy="16" r="12" fill="white"/>
# <text x="22" y="21" fill="{GREEN}" font-size="12" text-anchor="middle" font-weight="700">1</text>
# <text x="{card_w//2 + 15}" y="21" fill="white" font-size="12" text-anchor="middle" font-weight="600">FAD Assessment</text>

# <!-- Warning -->
# <rect x="10" y="40" width="145" height="18" rx="3" fill="#fef3c7"/>
# <text x="82" y="53" fill="#92400e" font-size="8" text-anchor="middle">! Static: Pm₀=444, Pb₀=0 MPa</text>

# <text x="15" y="75" fill="#334155" font-size="9" font-weight="500">Kr = K(Pm₀) / Kmat</text>
# <text x="20" y="90" fill="#94a3b8" font-size="8">Kmat from weld material</text>
# <text x="15" y="108" fill="#334155" font-size="9" font-weight="500">Lr = σref(Pm₀) / σy</text>
# <text x="20" y="123" fill="#94a3b8" font-size="8">σy from weld yield strength</text>

# <rect x="10" y="128" width="90" height="14" rx="3" fill="{GREEN}15"/>
# <text x="55" y="139" fill="{GREEN}" font-size="8" text-anchor="middle" font-weight="500">Check: Kr ≤ f(Lr)</text>

# <!-- Embedded FAD curve -->
# <g transform="translate({card_w - 105}, 42)">
# <rect width="95" height="95" rx="5" fill="{GREEN}08" stroke="{GREEN}" stroke-width="0.5"/>
# <path d="M15 80 Q40 20 60 30 Q85 50 90 80" fill="{GREEN}15" stroke="{GREEN}" stroke-width="1.5"/>
# <line x1="15" y1="80" x2="90" y2="80" stroke="#cbd5e1" stroke-width="0.5"/>
# <line x1="15" y1="80" x2="15" y2="15" stroke="#cbd5e1" stroke-width="0.5"/>
# <text x="45" y="55" fill="{GREEN}" font-size="8" text-anchor="middle">Safe</text>
# <text x="75" y="30" fill="{RED}" font-size="7">Unsafe</text>
# <text x="50" y="92" fill="#94a3b8" font-size="6" text-anchor="middle">Lr</text>
# <text x="8" y="50" fill="#94a3b8" font-size="6" transform="rotate(-90 8 50)">Kr</text>
# {fad_point}
# </g>
# </g>''')
    
#     # FAD -> Diamond
#     fad_diamond_x = fad_x + card_w + 70
#     fad_diamond_y = fad_y + fad_h // 2
#     add_dot(layers, fad_x + card_w, fad_diamond_y, GREEN)
#     layers.add_conn(f'''
# {line_h(fad_x + card_w + CONN_R, fad_diamond_y, fad_diamond_x - diamond_r - 5, GREEN)}
# {arrow_right(fad_diamond_x - diamond_r, fad_diamond_y, GREEN)}
# ''', True)
    
#     d1_svg, d1_b = render_diamond(fad_diamond_x, fad_diamond_y, diamond_r, AMBER, "Safe?")
#     layers.add_elem(d1_svg)
    
#     # NO -> EXIT
#     exit_x = fad_diamond_x + diamond_r + 60
#     add_dot(layers, fad_diamond_x + diamond_r, fad_diamond_y, RED)
#     layers.add_conn(f'''
# {line_h(fad_diamond_x + diamond_r + CONN_R, fad_diamond_y, exit_x - 5, RED)}
# {arrow_right(exit_x, fad_diamond_y, RED)}
# ''', True)
#     layers.add_elem(f'<text x="{fad_diamond_x + diamond_r + 20}" y="{fad_diamond_y - 10}" fill="{RED}" font-size="10" font-weight="700">NO</text>')
#     layers.add_elem(_render_exit_box(exit_x + 5, fad_diamond_y - 22, "FAD_FAIL"))
    
#     # YES ↓
#     geom_y = fad_y + fad_h + 55
#     add_dot(layers, fad_diamond_x, fad_diamond_y + diamond_r, GREEN)
#     layers.add_conn(f'''
# {line_v(fad_diamond_x, fad_diamond_y + diamond_r + CONN_R, geom_y - 5 - ARROW_H, GREEN)}
# {arrow_down(fad_diamond_x, geom_y - 5, GREEN)}
# ''', True)
#     layers.add_elem(f'<text x="{fad_diamond_x + 10}" y="{fad_diamond_y + diamond_r + 25}" fill="{GREEN}" font-size="10" font-weight="700">YES</text>')
    
#     # ===============================================================
#     # ROW 2: Geometry Check
#     # ===============================================================
#     geom_x = fad_diamond_x - card_w // 2
#     geom_h = 130
    
#     # Input card Col 4
#     layers.add_elem(f'''
# <g transform="translate(10, {geom_y + 30})">
# <rect width="55" height="70" rx="5" fill="{ORANGE}10" stroke="{ORANGE}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <text x="27" y="15" fill="{ORANGE}" font-size="7" text-anchor="middle" font-weight="600">Col 4</text>
# <text x="27" y="28" fill="#64748b" font-size="6" text-anchor="middle">Geometry</text>
# <text x="27" y="42" fill="#94a3b8" font-size="6" text-anchor="middle">B, W</text>
# <text x="27" y="54" fill="#94a3b8" font-size="6" text-anchor="middle">ri, ro</text>
# </g>
# <line x1="65" y1="{geom_y + 65}" x2="{geom_x - 5}" y2="{geom_y + 65}" stroke="{ORANGE}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <circle cx="65" cy="{geom_y + 65}" r="{CONN_R}" fill="{ORANGE}"/>
# {arrow_right(geom_x, geom_y + 65, ORANGE)}
# ''')
    
#     # Geometry card with pipe visual
#     layers.add_elem(f'''<g transform="translate({geom_x},{geom_y})">
# <rect width="{card_w}" height="{geom_h}" rx="10" fill="white" stroke="{ORANGE}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="{card_w}" height="32" rx="10" fill="{ORANGE}"/>
# <rect y="24" width="{card_w}" height="8" fill="{ORANGE}"/>
# <circle cx="22" cy="16" r="12" fill="white"/>
# <text x="22" y="21" fill="{ORANGE}" font-size="12" text-anchor="middle" font-weight="700">2</text>
# <text x="{card_w//2 + 15}" y="21" fill="white" font-size="12" text-anchor="middle" font-weight="600">Geometry Check</text>

# <text x="15" y="52" fill="#334155" font-size="9" font-weight="500">Check limits per BS7910:</text>
# <text x="20" y="68" fill="#64748b" font-size="8">• a ≥ B -> through-wall failure</text>
# <text x="20" y="83" fill="#64748b" font-size="8">• a/c > 1.0 -> invalid crack shape</text>
# <text x="20" y="98" fill="#64748b" font-size="8">• 2c > W -> exceeds plate width</text>
# <text x="15" y="118" fill="#94a3b8" font-size="8">B = {wt:.1f} mm (wall thickness)</text>

# <!-- Pipe cross-section visual -->
# <g transform="translate({card_w - 80}, 45)">
# <rect width="70" height="75" rx="5" fill="{ORANGE}08" stroke="{ORANGE}" stroke-width="0.5"/>
# <ellipse cx="35" cy="40" rx="28" ry="22" fill="none" stroke="{ORANGE}" stroke-width="1.5"/>
# <ellipse cx="35" cy="40" rx="18" ry="12" fill="white" stroke="{ORANGE}" stroke-width="1"/>
# <line x1="35" y1="18" x2="35" y2="30" stroke="{RED}" stroke-width="3"/>
# <text x="45" y="25" fill="{RED}" font-size="8" font-weight="600">a</text>
# <text x="58" y="42" fill="#64748b" font-size="7">B</text>
# </g>
# </g>''')
    
#     # Geometry -> Diamond
#     geom_diamond_x = geom_x + card_w + 70
#     geom_diamond_y = geom_y + geom_h // 2
#     add_dot(layers, geom_x + card_w, geom_diamond_y, ORANGE)
#     layers.add_conn(f'''
# {line_h(geom_x + card_w + CONN_R, geom_diamond_y, geom_diamond_x - diamond_r - 5, ORANGE)}
# {arrow_right(geom_diamond_x - diamond_r, geom_diamond_y, ORANGE)}
# ''', True)
    
#     d2_svg, d2_b = render_diamond(geom_diamond_x, geom_diamond_y, diamond_r, AMBER, "OK?")
#     layers.add_elem(d2_svg)
    
#     # NO -> route up to shared EXIT
#     layers.add_conn(f'''
# <path d="M{geom_diamond_x} {geom_diamond_y - diamond_r} 
#          L{geom_diamond_x} {fad_diamond_y + 23}
#          L{exit_x + 75} {fad_diamond_y + 23}" 
#       fill="none" stroke="{RED}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <circle cx="{geom_diamond_x}" cy="{geom_diamond_y - diamond_r}" r="{CONN_R}" fill="{RED}"/>
# ''', True)
#     layers.add_elem(f'<text x="{geom_diamond_x + 8}" y="{geom_diamond_y - diamond_r - 8}" fill="{RED}" font-size="9" font-weight="600">NO</text>')
    
#     # YES ↓
#     k_y = geom_y + geom_h + 55
#     add_dot(layers, geom_diamond_x, geom_diamond_y + diamond_r, GREEN)
#     layers.add_conn(f'''
# {line_v(geom_diamond_x, geom_diamond_y + diamond_r + CONN_R, k_y - 5 - ARROW_H, GREEN)}
# {arrow_down(geom_diamond_x, k_y - 5, GREEN)}
# ''', True)
#     layers.add_elem(f'<text x="{geom_diamond_x + 10}" y="{geom_diamond_y + diamond_r + 25}" fill="{GREEN}" font-size="10" font-weight="700">YES</text>')
    
#     # ===============================================================
#     # ROW 3: K Calculation
#     # ===============================================================
#     k_x = geom_diamond_x - card_w // 2
#     k_h = 110
    
#     # Input card Col 2
#     layers.add_elem(f'''
# <g transform="translate(10, {k_y + 25})">
# <rect width="55" height="60" rx="5" fill="{BLUE}10" stroke="{BLUE}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <text x="27" y="15" fill="{BLUE}" font-size="7" text-anchor="middle" font-weight="600">Col 2</text>
# <text x="27" y="28" fill="#64748b" font-size="6" text-anchor="middle">Location</text>
# <text x="27" y="42" fill="#94a3b8" font-size="6" text-anchor="middle">K formula</text>
# <text x="27" y="54" fill="#94a3b8" font-size="6" text-anchor="middle">Mk factors</text>
# </g>
# <line x1="65" y1="{k_y + 55}" x2="{k_x - 5}" y2="{k_y + 55}" stroke="{BLUE}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <circle cx="65" cy="{k_y + 55}" r="{CONN_R}" fill="{BLUE}"/>
# {arrow_right(k_x, k_y + 55, BLUE)}
# ''')
    
#     layers.add_elem(f'''<g transform="translate({k_x},{k_y})">
# <rect width="{card_w}" height="{k_h}" rx="10" fill="white" stroke="{PURPLE}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="{card_w}" height="32" rx="10" fill="{PURPLE}"/>
# <rect y="24" width="{card_w}" height="8" fill="{PURPLE}"/>
# <circle cx="22" cy="16" r="12" fill="white"/>
# <text x="22" y="21" fill="{PURPLE}" font-size="12" text-anchor="middle" font-weight="700">3</text>
# <text x="{card_w//2 + 15}" y="21" fill="white" font-size="12" text-anchor="middle" font-weight="600">K Calculation</text>

# <!-- Formula box -->
# <rect x="10" y="40" width="{card_w - 20}" height="28" rx="4" fill="{PURPLE}08"/>
# <text x="{card_w//2}" y="59" fill="{PURPLE}" font-size="11" text-anchor="middle" font-weight="600" font-style="italic">K = M · fw · kt · Mk · Mm · σ√πa</text>

# <text x="15" y="85" fill="#64748b" font-size="8">Factors from BS7910 Annex M:</text>
# <text x="20" y="100" fill="#334155" font-size="8">• Mm, Mb (geometry) • Mk (weld toe) • fw (width)</text>
# </g>''')
    
#     # Arrow K -> Paris
#     paris_y = k_y + k_h + 45
#     conn_arrow(layers, k_x + card_w // 2, k_y + k_h, paris_y, PURPLE)
#     layers.add_elem(f'<text x="{k_x + card_w // 2 + 12}" y="{k_y + k_h + 25}" fill="{PURPLE}" font-size="10" font-weight="600">ΔK</text>')
    
#     # ===============================================================
#     # ROW 4: Paris Law
#     # ===============================================================
#     paris_x = k_x
#     paris_h = 100
    
#     # Input card Col 5
#     layers.add_elem(f'''
# <g transform="translate(10, {paris_y + 20})">
# <rect width="55" height="60" rx="5" fill="{AMBER}10" stroke="{AMBER}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <text x="27" y="15" fill="{AMBER}" font-size="7" text-anchor="middle" font-weight="600">Col 5</text>
# <text x="27" y="28" fill="#64748b" font-size="6" text-anchor="middle">Environ</text>
# <text x="27" y="42" fill="#94a3b8" font-size="6" text-anchor="middle">C, m</text>
# <text x="27" y="54" fill="#94a3b8" font-size="6" text-anchor="middle">ΔKth</text>
# </g>
# <line x1="65" y1="{paris_y + 50}" x2="{paris_x - 5}" y2="{paris_y + 50}" stroke="{AMBER}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <circle cx="65" cy="{paris_y + 50}" r="{CONN_R}" fill="{AMBER}"/>
# {arrow_right(paris_x, paris_y + 50, AMBER)}
# ''')
    
#     layers.add_elem(f'''<g transform="translate({paris_x},{paris_y})">
# <rect width="{card_w}" height="{paris_h}" rx="10" fill="white" stroke="{AMBER}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="{card_w}" height="32" rx="10" fill="{AMBER}"/>
# <rect y="24" width="{card_w}" height="8" fill="{AMBER}"/>
# <circle cx="22" cy="16" r="12" fill="white"/>
# <text x="22" y="21" fill="{AMBER}" font-size="12" text-anchor="middle" font-weight="700">4</text>
# <text x="{card_w//2 + 15}" y="21" fill="white" font-size="12" text-anchor="middle" font-weight="600">Paris Law</text>

# <rect x="10" y="40" width="150" height="24" rx="4" fill="{AMBER}08"/>
# <text x="85" y="57" fill="{AMBER}" font-size="11" text-anchor="middle" font-weight="600">da/dN = C · ΔK^m</text>

# <text x="15" y="78" fill="#64748b" font-size="8">Two-stage (BS7910 8.2.3.6):</text>
# <text x="20" y="93" fill="#334155" font-size="8">• ΔK &lt; {dk_th}: da/dN=0 • m₁={m1:.2f} • m₂={m2:.2f}</text>
# </g>''')
    
#     # Arrow Paris -> Grow
#     grow_y = paris_y + paris_h + 45
#     conn_arrow(layers, paris_x + card_w // 2, paris_y + paris_h, grow_y, AMBER)
#     layers.add_elem(f'<text x="{paris_x + card_w // 2 + 12}" y="{paris_y + paris_h + 25}" fill="{AMBER}" font-size="9" font-weight="500">da/dN</text>')
    
#     # ===============================================================
#     # ROW 5: Grow Crack
#     # ===============================================================
#     grow_x = paris_x
#     grow_h = 85
    
#     # Input card Col 6
#     layers.add_elem(f'''
# <g transform="translate(10, {grow_y + 15})">
# <rect width="55" height="55" rx="5" fill="{CYAN}10" stroke="{CYAN}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <text x="27" y="15" fill="{CYAN}" font-size="7" text-anchor="middle" font-weight="600">Col 6</text>
# <text x="27" y="28" fill="#64748b" font-size="6" text-anchor="middle">Histogram</text>
# <text x="27" y="42" fill="#94a3b8" font-size="6" text-anchor="middle">Pm, Pb, N</text>
# </g>
# <line x1="65" y1="{grow_y + 43}" x2="{grow_x - 5}" y2="{grow_y + 43}" stroke="{CYAN}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <circle cx="65" cy="{grow_y + 43}" r="{CONN_R}" fill="{CYAN}"/>
# {arrow_right(grow_x, grow_y + 43, CYAN)}
# ''')
    
#     layers.add_elem(f'''<g transform="translate({grow_x},{grow_y})">
# <rect width="{card_w}" height="{grow_h}" rx="10" fill="white" stroke="{CYAN}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="{card_w}" height="30" rx="10" fill="{CYAN}"/>
# <rect y="22" width="{card_w}" height="8" fill="{CYAN}"/>
# <circle cx="22" cy="15" r="11" fill="white"/>
# <text x="22" y="20" fill="{CYAN}" font-size="11" text-anchor="middle" font-weight="700">5</text>
# <text x="{card_w//2 + 15}" y="20" fill="white" font-size="11" text-anchor="middle" font-weight="600">Grow Crack</text>

# <text x="15" y="50" fill="#334155" font-size="9">dN = N / (n_increments × n_blocks)</text>
# <text x="15" y="68" fill="#64748b" font-size="8">Update: a += da/dN × dN, c += dc/dN × dN</text>
# <text x="15" y="82" fill="#94a3b8" font-size="8">Nc += dN (accumulate cycles)</text>
# </g>''')
    
#     # ===============================================================
#     # Loop back arrows (outside cards, on right edge)
#     # ===============================================================
#     loop_back_x = 665
    
#     # Inner loop back (bin/increment)
#     layers.add_elem(f'''
# <path d="M{grow_x + card_w // 2} {grow_y + grow_h + 8} 
#          L{grow_x + card_w // 2} {grow_y + grow_h + 25}
#          L{loop_back_x - 15} {grow_y + grow_h + 25}
#          L{loop_back_x - 15} {inner_y + 15}
#          L{fad_diamond_x} {inner_y + 15}
#          L{fad_diamond_x} {inner_y + 32}" 
#       fill="none" stroke="{BLUE}" stroke-width="1.5" stroke-dasharray="5,3"/>
# <circle cx="{grow_x + card_w // 2}" cy="{grow_y + grow_h + 8}" r="{CONN_R}" fill="{BLUE}"/>
# {arrow_down(fad_diamond_x, inner_y + 37, BLUE)}
# <text x="{loop_back_x - 10}" y="{(inner_y + grow_y) // 2 + 50}" fill="{BLUE}" font-size="8" transform="rotate(90 {loop_back_x - 10} {(inner_y + grow_y) // 2 + 50})">next bin -></text>
# ''')
    
#     # Outer loop back (year)
#     layers.add_elem(f'''
# <path d="M{loop_back_x - 15} {grow_y + grow_h + 25}
#          L{loop_back_x} {grow_y + grow_h + 25}
#          L{loop_back_x} {loop_y + 12}
#          L{cx} {loop_y + 12}
#          L{cx} {loop_y + 35}" 
#       fill="none" stroke="{PURPLE}" stroke-width="2" stroke-dasharray="6,4"/>
# {arrow_down(cx, loop_y + 40, PURPLE)}
# <text x="{loop_back_x + 5}" y="{(loop_y + grow_y) // 2 + 100}" fill="{PURPLE}" font-size="9" transform="rotate(90 {loop_back_x + 5} {(loop_y + grow_y) // 2 + 100})">next year -></text>
# ''')
    
#     # Safety exit note
#     layers.add_elem(f'''
# <g transform="translate({loop_back_x - 130}, {loop_y + 5})">
# <rect width="120" height="28" rx="4" fill="#fee2e2" stroke="{RED}" stroke-width="1"/>
# <text x="60" y="12" fill="{RED}" font-size="7" text-anchor="middle">if loops × blocks &gt; 5000</text>
# <text x="60" y="23" fill="{RED}" font-size="8" text-anchor="middle" font-weight="700">-> EXIT (safety)</text>
# </g>
# ''')
    
#     # ===============================================================
#     # RESULTS SECTION
#     # ===============================================================
#     results_y = loop_y + loop_h + 40
    
#     conn_arrow(layers, cx, loop_y + loop_h, results_y, PURPLE)
    
#     # Main results pill
#     layers.add_elem(f'''<g transform="translate({cx - 110},{results_y})">
# <rect width="220" height="65" rx="32" fill="{life_color}15" stroke="{life_color}" stroke-width="2"/>
# <text x="110" y="25" fill="{life_color}" font-size="13" text-anchor="middle" font-weight="600">RESULTS</text>
# <text x="110" y="45" fill="#334155" font-size="9" text-anchor="middle">Kr = {kr_str}, Lr = {lr_str}</text>
# <text x="110" y="58" fill="#94a3b8" font-size="8" text-anchor="middle">years, failure_mode -> Output Section</text>
# </g>''')
    
#     # Exit conditions legend
#     layers.add_elem(f'''<g transform="translate({cx + 130},{results_y})">
# <rect width="170" height="65" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>
# <text x="85" y="15" fill="#64748b" font-size="8" text-anchor="middle" font-weight="600">Exit Conditions</text>
# <text x="10" y="30" fill="{RED}" font-size="7">• FAD_FAIL (Kr > f(Lr))</text>
# <text x="10" y="42" fill="{ORANGE}" font-size="7">• GEOM_FAIL (a≥B, a/c>1)</text>
# <text x="10" y="54" fill="{PURPLE}" font-size="7">• MAX_YEARS (60 yrs)</text>
# </g>''')
    
#     return header + layers.render()













# """
# Main Loop Section - Accurate Algorithm Representation

# Properly depicts the actual fCrackGrow6 algorithm with:
# - All 3 nested loops (Year -> Increment -> Bin)
# - Proper loop structure: condition at TOP, body below, loop-back arrows
# - All arrows connect to elements (no floating arrows)
# - Educational annotations explaining each step
# """

# from typing import Dict, Any, Optional
# from .layout import (
#     SECTION_MAIN_LOOP_Y,
#     PAD, HEADER_HEIGHT, HEADER_HEIGHT_SM,
#     CORNER_R, ARROW_H, ARROW_W, GAP, CONN_R, STROKE,
#     FLOW_DIAMOND_R, FLOW_DIAMOND_SM_R,
#     Bounds, DiamondBounds,
# )
# from .flow import (
#     BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY, ORANGE, UNSELECTED,
#     Layers, line_v, line_h, arrow_down, arrow_right, arrow_left,
#     corner_dr, corner_dl, corner_rd, corner_ld,
# )
# from .input_helpers import add_dot, conn_arrow, conn_line, render_diamond


# def main_loop_section(data: Dict[str, Any]) -> str:
#     """Generate the MAIN LOOP section with accurate algorithm representation."""
    
#     init_a = data.get('init_a', data.get('a', 0.5))
#     init_2c = data.get('init_2c', data.get('2c', 2.0))
#     paris = data.get('paris', {'m1': 4.30, 'm2': 3.00, 'dk_th': 57})
#     final_kr = data.get('final_kr', None)
#     final_lr = data.get('final_lr', None)
#     life_color = data.get('life_color', GRAY)
#     wt = data.get('wt', 31.75)
    
#     m1 = paris.get('m1', 4.30)
#     m2 = paris.get('m2', 3.00)
#     dk_th = paris.get('dk_th', 57)
    
#     z0 = _loop_z0(init_a, init_2c, wt, m1, m2, dk_th, final_kr, final_lr, life_color)
#     z1 = _loop_z1(init_a, init_2c, wt, m1, m2, dk_th, final_kr, final_lr, life_color)
    
#     return f'''
# <g class="main-loop-section" transform="translate(30, {SECTION_MAIN_LOOP_Y})">
#     <g class="zoom-1-only">{z0}</g>
#     <g class="zoom-2">{z1}</g>
# </g>
# '''


# # ===============================================================================
# # RENDERING HELPERS
# # ===============================================================================

# def _pill(x: int, y: int, w: int, h: int, color: str, text: str, subtext: str = "") -> str:
#     """Render a pill/capsule shape (for start/end nodes)."""
#     sub = f'<text x="{w//2}" y="{h//2+12}" fill="#64748b" font-size="8" text-anchor="middle">{subtext}</text>' if subtext else ''
#     ty = h//2 + 4 if not subtext else h//2 - 2
#     return f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="{h//2}" fill="{color}15" stroke="{color}" stroke-width="2"/>
# <text x="{w//2}" y="{ty}" fill="{color}" font-size="10" text-anchor="middle" font-weight="600">{text}</text>
# {sub}
# </g>'''


# def _diamond(cx: int, cy: int, r: int, color: str, text: str, subtext: str = "") -> str:
#     """Render a decision diamond centered at cx, cy."""
#     inner = int(r * 0.71)
#     sub = f'<text y="14" fill="#64748b" font-size="7" text-anchor="middle">{subtext}</text>' if subtext else ''
#     return f'''<g transform="translate({cx},{cy})">
# <g transform="rotate(45)">
# <rect x="{-inner}" y="{-inner}" width="{inner*2}" height="{inner*2}" rx="4" fill="#fef3c7" stroke="{color}" stroke-width="1.5"/>
# </g>
# <text y="4" fill="#92400e" font-size="9" text-anchor="middle" font-weight="600">{text}</text>
# {sub}
# </g>'''


# def _process_card(x: int, y: int, w: int, h: int, color: str, 
#                   num: str, title: str, lines: list, hdr_h: int = 28) -> str:
#     """Render a numbered process card."""
#     content = '\n'.join([
#         f'<text x="12" y="{hdr_h + 16 + i*13}" fill="#334155" font-size="8">{line}</text>'
#         for i, line in enumerate(lines)
#     ])
#     return f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="{w}" height="{hdr_h}" rx="8" fill="{color}"/>
# <rect y="{hdr_h-8}" width="{w}" height="8" fill="{color}"/>
# <circle cx="18" cy="{hdr_h//2}" r="10" fill="white"/>
# <text x="18" y="{hdr_h//2+4}" fill="{color}" font-size="10" text-anchor="middle" font-weight="700">{num}</text>
# <text x="{w//2 + 12}" y="{hdr_h//2+4}" fill="white" font-size="10" text-anchor="middle" font-weight="600">{title}</text>
# {content}
# </g>'''


# def _exit_box(x: int, y: int, label: str, sublabel: str = "") -> str:
#     """Render EXIT box."""
#     sub = f'<text x="40" y="35" fill="#fecaca" font-size="7" text-anchor="middle">{sublabel}</text>' if sublabel else ''
#     return f'''<g transform="translate({x},{y})">
# <rect width="80" height="45" rx="6" fill="{RED}"/>
# <text x="40" y="20" fill="white" font-size="11" text-anchor="middle" font-weight="700">EXIT</text>
# <text x="40" y="32" fill="#fecaca" font-size="8" text-anchor="middle">{label}</text>
# {sub}
# </g>'''


# def _loop_container(x: int, y: int, w: int, h: int, color: str, 
#                     title: str, subtitle: str = "") -> str:
#     """Render a loop container box."""
#     sub = f'<text x="125" y="19" fill="{color}" font-size="8">{subtitle}</text>' if subtitle else ''
#     return f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="10" fill="{color}03" stroke="{color}" stroke-width="2" stroke-dasharray="8,4"/>
# <rect x="8" y="6" width="110" height="24" rx="5" fill="{color}"/>
# <text x="63" y="22" fill="white" font-size="9" text-anchor="middle" font-weight="600">{title}</text>
# {sub}
# </g>'''


# def _arrow_v(layers: Layers, x: int, y1: int, y2: int, color: str, label: str = "", label_side: str = "right"):
#     """Vertical arrow with optional label. Arrow goes from y1 to y2."""
#     add_dot(layers, x, y1, color)
#     layers.add_conn(f'''
# {line_v(x, y1 + CONN_R, y2 - ARROW_H, color)}
# {arrow_down(x, y2, color)}
# ''', True)
#     if label:
#         lx = x + 8 if label_side == "right" else x - 8
#         anchor = "start" if label_side == "right" else "end"
#         layers.add_label(f'<text x="{lx}" y="{(y1+y2)//2}" fill="{color}" font-size="8" text-anchor="{anchor}" font-weight="600">{label}</text>')


# def _arrow_h(layers: Layers, x1: int, y: int, x2: int, color: str, label: str = "", label_above: bool = True):
#     """Horizontal arrow with optional label. Arrow goes from x1 to x2."""
#     add_dot(layers, x1, y, color)
#     if x2 > x1:  # Arrow pointing right
#         layers.add_conn(f'''
# {line_h(x1 + CONN_R, y, x2 - ARROW_H, color)}
# {arrow_right(x2, y, color)}
# ''', True)
#     else:  # Arrow pointing left
#         layers.add_conn(f'''
# {line_h(x2 + ARROW_H, y, x1 - CONN_R, color)}
# {arrow_left(x2, y, color)}
# ''', True)
#     if label:
#         ly = y - 8 if label_above else y + 14
#         layers.add_label(f'<text x="{(x1+x2)//2}" y="{ly}" fill="{color}" font-size="9" text-anchor="middle" font-weight="600">{label}</text>')


# def _loop_back_arrow(layers: Layers, x_start: int, y_start: int, 
#                      x_side: int, y_target: int, color: str, label: str = ""):
#     """Draw a loop-back arrow: down -> right -> up -> left -> into target."""
#     # Path: start -> down a bit -> right to side -> up to target level -> left to target
#     mid_y = y_start + 15
    
#     add_dot(layers, x_start, y_start, color)
#     path = f'''<path d="M{x_start} {y_start + CONN_R} 
#                L{x_start} {mid_y}
#                Q{x_start} {mid_y + 8} {x_start + 8} {mid_y + 8}
#                L{x_side - 8} {mid_y + 8}
#                Q{x_side} {mid_y + 8} {x_side} {mid_y}
#                L{x_side} {y_target + 8}
#                Q{x_side} {y_target} {x_side - 8} {y_target}
#                L{x_start + ARROW_H + 5} {y_target}"
#                fill="none" stroke="{color}" stroke-width="1.5"/>'''
#     layers.add_conn(path, True)
#     # Arrow head pointing left into the target
#     layers.add_conn(arrow_left(x_start + 5, y_target, color), True)
    
#     if label:
#         layers.add_label(f'<text x="{x_side + 5}" y="{(y_start + y_target)//2}" fill="{color}" font-size="7" transform="rotate(90 {x_side + 5} {(y_start + y_target)//2})">{label}</text>')


# # ===============================================================================
# # COMPACT VIEW (zoom level 0)
# # ===============================================================================

# def _loop_z0(init_a: float, init_2c: float, wt: float,
#              m1: float, m2: float, dk_th: float,
#              kr: Optional[float], lr: Optional[float], life_color: str) -> str:
#     """Compact main loop view - simplified but accurate."""
    
#     layers = Layers()
#     kr_str = f'{kr:.3f}' if kr else '--'
#     lr_str = f'{lr:.3f}' if lr else '--'
    
#     # Layout
#     cx = 280  # Main flow center
#     card_w = 180
#     card_h = 65
#     dia_r = 28
    
#     # Header
#     header = f'''
# <text x="0" y="18" fill="{PURPLE}" font-size="12" font-weight="700">🔄 MAIN CALCULATION LOOP</text>
# <text x="290" y="18" fill="#94a3b8" font-size="9">fCrackGrow6: Year -> Increment -> Bin</text>
# '''
    
#     # ===============================================================
#     # START
#     # ===============================================================
#     start_y = 40
#     layers.add_elem(_pill(cx - 65, start_y, 130, 40, GREEN, "INITIALIZE", f"a₀={init_a:.2f}, 2c₀={init_2c:.1f}"))
    
#     # Input from Col 3
#     layers.add_elem(f'''
# <text x="50" y="{start_y + 18}" fill="{GREEN}" font-size="8"><- Col 3</text>
# <line x1="75" y1="{start_y + 15}" x2="{cx - 70}" y2="{start_y + 15}" stroke="{GREEN}" stroke-width="1" stroke-dasharray="4,2"/>
# ''')
    
#     # ===============================================================
#     # YEAR LOOP CONTAINER
#     # ===============================================================
#     loop_y = start_y + 55
#     loop_h = 380
#     loop_w = 480
    
#     _arrow_v(layers, cx, start_y + 40, loop_y + 45, GREEN)
    
#     layers.add_elem(_loop_container(50, loop_y, loop_w, loop_h, PURPLE, "YEAR LOOP", "while is_stable"))
    
#     # ===============================================================
#     # YEAR CONDITION (at top of loop)
#     # ===============================================================
#     year_dia_y = loop_y + 60
#     layers.add_elem(_diamond(cx, year_dia_y, dia_r, AMBER, "year<60?"))
    
#     # NO -> EXIT
#     exit_x = cx + dia_r + 100
#     _arrow_h(layers, cx + dia_r, year_dia_y, exit_x, RED, "NO")
#     layers.add_elem(_exit_box(exit_x + 5, year_dia_y - 22, "MAX_YEARS"))
    
#     # YES ↓
#     _arrow_v(layers, cx, year_dia_y + dia_r, year_dia_y + dia_r + 35, GREEN, "YES")
    
#     # ===============================================================
#     # INNER LOOPS (simplified as single container)
#     # ===============================================================
#     inner_y = year_dia_y + dia_r + 40
#     inner_h = 230
#     layers.add_elem(_loop_container(70, inner_y, loop_w - 40, inner_h, BLUE, "INCREMENT × BIN", "100 × 87 iterations"))
    
#     # Row 1: Get Histogram + FAD Check
#     row1_y = inner_y + 40
#     card1_w = 150
    
#     # Get Histogram
#     layers.add_elem(_process_card(90, row1_y, card1_w, 50, CYAN, "1", "Get Histogram", [
#         "Pm, Pb, N <- bin[i]"
#     ]))
    
#     _arrow_v(layers, 90 + card1_w//2, row1_y + 50, row1_y + 75, CYAN)
    
#     # FAD Check
#     fad_y = row1_y + 80
#     layers.add_elem(_process_card(90, fad_y, card1_w, 55, GREEN, "2", "FAD Check", [
#         "Kr,Lr from Pm₀=444",
#         "Check: Kr ≤ f(Lr)"
#     ]))
    
#     # FAD -> Diamond
#     fad_dia_x = 90 + card1_w + 50
#     fad_dia_y = fad_y + 27
#     _arrow_h(layers, 90 + card1_w, fad_dia_y, fad_dia_x - dia_r, GREEN)
#     layers.add_elem(_diamond(fad_dia_x, fad_dia_y, dia_r - 3, AMBER, "Safe?"))
    
#     # FAD NO -> EXIT  
#     _arrow_h(layers, fad_dia_x + dia_r - 3, fad_dia_y, exit_x, RED, "NO")
#     layers.add_elem(f'<line x1="{exit_x}" y1="{fad_dia_y}" x2="{exit_x}" y2="{year_dia_y + 23}" stroke="{RED}" stroke-width="1.5" stroke-dasharray="3,2"/>')
    
#     # FAD YES ↓
#     geom_y = fad_y + 70
#     _arrow_v(layers, fad_dia_x, fad_dia_y + dia_r - 3, geom_y, GREEN, "YES")
    
#     # Row 2: Geometry + K Calc
#     # Geometry Check
#     layers.add_elem(_process_card(280, geom_y, card1_w, 45, ORANGE, "3", "Geometry", [
#         "a<B, a/c limits"
#     ]))
    
#     geom_dia_x = 280 + card1_w + 40
#     geom_dia_y = geom_y + 22
#     _arrow_h(layers, 280 + card1_w, geom_dia_y, geom_dia_x - dia_r + 5, ORANGE)
#     layers.add_elem(_diamond(geom_dia_x, geom_dia_y, dia_r - 5, AMBER, "OK?"))
    
#     # Geometry NO -> links to EXIT
#     layers.add_elem(f'''
# <line x1="{geom_dia_x + dia_r - 5}" y1="{geom_dia_y}" x2="{exit_x + 40}" y2="{geom_dia_y}" stroke="{RED}" stroke-width="1.5"/>
# <line x1="{exit_x + 40}" y1="{geom_dia_y}" x2="{exit_x + 40}" y2="{year_dia_y + 23}" stroke="{RED}" stroke-width="1.5" stroke-dasharray="3,2"/>
# <text x="{geom_dia_x + dia_r + 5}" y="{geom_dia_y - 5}" fill="{RED}" font-size="8">NO</text>
# ''')
    
#     # Row 3: K Calc + Paris + Grow (compressed)
#     row3_y = geom_y + 55
#     _arrow_v(layers, geom_dia_x, geom_dia_y + dia_r - 5, row3_y, GREEN, "YES")
    
#     layers.add_elem(_process_card(90, row3_y, 190, 55, PURPLE, "4", "K -> Paris -> Grow", [
#         "K90,K0 = f(Pm,Pb)",
#         "da/dN = C·ΔK^m",
#         "a += da/dN·dN"
#     ]))
    
#     # Loop back from Grow to top of inner loop
#     grow_bottom = row3_y + 55
#     inner_top = inner_y + 35
#     _loop_back_arrow(layers, 90 + 95, grow_bottom, loop_w - 5, inner_top, BLUE, "next bin/inc")
    
#     # ===============================================================
#     # YEAR INCREMENT + SAFETY CHECK
#     # ===============================================================
#     year_inc_y = inner_y + inner_h + 15
#     layers.add_elem(f'''<g transform="translate({cx - 50},{year_inc_y})">
# <rect width="100" height="30" rx="5" fill="{PURPLE}15" stroke="{PURPLE}" stroke-width="1.5"/>
# <text x="50" y="19" fill="{PURPLE}" font-size="9" text-anchor="middle" font-weight="500">year++</text>
# </g>''')
    
#     _arrow_v(layers, cx, inner_y + inner_h, year_inc_y, PURPLE)
    
#     # Safety diamond
#     safety_y = year_inc_y + 45
#     layers.add_elem(_diamond(cx, safety_y, dia_r - 3, AMBER, "safe?"))
#     _arrow_v(layers, cx, year_inc_y + 30, safety_y - dia_r + 3, PURPLE)
    
#     # Safety NO -> EXIT
#     layers.add_elem(f'''
# <line x1="{cx + dia_r - 3}" y1="{safety_y}" x2="{exit_x + 40}" y2="{safety_y}" stroke="{RED}" stroke-width="1.5"/>
# <text x="{cx + dia_r + 5}" y="{safety_y - 5}" fill="{RED}" font-size="8">NO</text>
# <text x="{exit_x + 45}" y="{safety_y + 4}" fill="{RED}" font-size="7">loops×blocks&gt;5000</text>
# ''')
    
#     # Safety YES -> loop back to year condition
#     year_loop_back_x = 45
#     layers.add_elem(f'''
# <circle cx="{cx}" cy="{safety_y + dia_r - 3}" r="{CONN_R}" fill="{GREEN}"/>
# <path d="M{cx} {safety_y + dia_r - 3 + CONN_R}
#          L{cx} {safety_y + dia_r + 12}
#          Q{cx} {safety_y + dia_r + 20} {cx - 8} {safety_y + dia_r + 20}
#          L{year_loop_back_x + 8} {safety_y + dia_r + 20}
#          Q{year_loop_back_x} {safety_y + dia_r + 20} {year_loop_back_x} {safety_y + dia_r + 12}
#          L{year_loop_back_x} {year_dia_y + 8}
#          Q{year_loop_back_x} {year_dia_y} {year_loop_back_x + 8} {year_dia_y}
#          L{cx - dia_r - ARROW_H} {year_dia_y}"
#       fill="none" stroke="{GREEN}" stroke-width="1.5"/>
# {arrow_right(cx - dia_r, year_dia_y, GREEN)}
# <text x="{cx + 8}" y="{safety_y + dia_r + 8}" fill="{GREEN}" font-size="8" font-weight="600">YES</text>
# <text x="{year_loop_back_x - 5}" y="{(year_dia_y + safety_y)//2}" fill="{PURPLE}" font-size="7" transform="rotate(-90 {year_loop_back_x - 5} {(year_dia_y + safety_y)//2})">next year -></text>
# ''')
    
#     # ===============================================================
#     # RESULTS
#     # ===============================================================
#     results_y = loop_y + loop_h + 25
    
#     # Arrow from EXIT to RESULTS
#     layers.add_elem(f'''
# <line x1="{exit_x + 40}" y1="{year_dia_y + 23}" x2="{exit_x + 40}" y2="{results_y + 25}" stroke="{RED}" stroke-width="1.5"/>
# {arrow_down(exit_x + 40, results_y + 25, RED)}
# ''')
    
#     layers.add_elem(_pill(cx - 80, results_y, 160, 50, life_color, "RESULTS", f"Kr={kr_str}, Lr={lr_str}"))
    
#     # Merge line from exit to results
#     layers.add_elem(f'''
# <line x1="{exit_x + 40}" y1="{results_y + 25}" x2="{cx + 80}" y2="{results_y + 25}" stroke="{life_color}" stroke-width="1.5"/>
# ''')
    
#     return header + layers.render()


# # ===============================================================================
# # EXPANDED VIEW (zoom level 1) - Full detail
# # ===============================================================================

# def _loop_z1(init_a: float, init_2c: float, wt: float,
#              m1: float, m2: float, dk_th: float,
#              kr: Optional[float], lr: Optional[float], life_color: str) -> str:
#     """Expanded main loop view - full algorithm detail."""
    
#     layers = Layers()
#     kr_str = f'{kr:.3f}' if kr else '--'
#     lr_str = f'{lr:.3f}' if lr else '--'
    
#     # Layout
#     cx = 350
#     card_w = 220
#     dia_r = 32
    
#     # Header
#     header = f'''
# <text x="0" y="22" fill="{PURPLE}" font-size="14" font-weight="700">🔄 CRACK GROWTH ALGORITHM</text>
# <text x="320" y="22" fill="#94a3b8" font-size="10">fCrackGrow6.m - 3 nested loops</text>
# '''
    
#     # ===============================================================
#     # START / INITIALIZE
#     # ===============================================================
#     start_y = 50
#     layers.add_elem(f'''<g transform="translate({cx - 100},{start_y})">
# <rect width="200" height="60" rx="30" fill="{GREEN}15" stroke="{GREEN}" stroke-width="2"/>
# <text x="100" y="24" fill="{GREEN}" font-size="12" text-anchor="middle" font-weight="600">INITIALIZE</text>
# <text x="100" y="42" fill="#334155" font-size="9" text-anchor="middle">a = {init_a:.2f}mm, 2c = {init_2c:.1f}mm</text>
# <text x="100" y="54" fill="#64748b" font-size="8" text-anchor="middle">Nc = 0, loops = 0, p = embedment</text>
# </g>''')
    
#     # Input label Col 3
#     layers.add_elem(f'''
# <g transform="translate(30, {start_y + 10})">
# <rect width="80" height="40" rx="5" fill="{GREEN}10" stroke="{GREEN}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <text x="40" y="18" fill="{GREEN}" font-size="8" text-anchor="middle" font-weight="600">Col 3</text>
# <text x="40" y="32" fill="#64748b" font-size="7" text-anchor="middle">Initial Crack</text>
# </g>
# <line x1="110" y1="{start_y + 30}" x2="{cx - 105}" y2="{start_y + 30}" stroke="{GREEN}" stroke-width="1.5" stroke-dasharray="5,3"/>
# <circle cx="110" cy="{start_y + 30}" r="{CONN_R}" fill="{GREEN}"/>
# {arrow_right(cx - 100, start_y + 30, GREEN)}
# ''')
    
#     # Arrow to Year Loop
#     _arrow_v(layers, cx, start_y + 60, start_y + 115, GREEN)
    
#     # ===============================================================
#     # YEAR LOOP CONTAINER
#     # ===============================================================
#     loop_y = start_y + 120
#     loop_h = 720
#     loop_w = 620
    
#     layers.add_elem(_loop_container(40, loop_y, loop_w, loop_h, PURPLE, "YEAR LOOP", "while is_stable AND year < 60"))
    
#     # ===============================================================
#     # YEAR CONDITION DIAMOND (at TOP of loop body)
#     # ===============================================================
#     year_dia_y = loop_y + 60
#     layers.add_elem(_diamond(cx, year_dia_y, dia_r, AMBER, "year < 60?"))
    
#     # NO -> EXIT (MAX_YEARS)
#     exit_x = cx + dia_r + 150
#     add_dot(layers, cx + dia_r, year_dia_y, RED)
#     layers.add_conn(f'''
# {line_h(cx + dia_r + CONN_R, year_dia_y, exit_x - ARROW_H, RED)}
# {arrow_right(exit_x, year_dia_y, RED)}
# ''', True)
#     layers.add_label(f'<text x="{cx + dia_r + 20}" y="{year_dia_y - 10}" fill="{RED}" font-size="10" font-weight="700">NO</text>')
#     layers.add_elem(_exit_box(exit_x + 5, year_dia_y - 22, "MAX_YEARS", "60 year limit"))
    
#     # YES ↓ to increment loop
#     _arrow_v(layers, cx, year_dia_y + dia_r, year_dia_y + dia_r + 45, GREEN, "YES")
    
#     # ===============================================================
#     # INCREMENT LOOP CONTAINER
#     # ===============================================================
#     inc_loop_y = year_dia_y + dia_r + 50
#     inc_loop_h = 520
#     layers.add_elem(_loop_container(60, inc_loop_y, loop_w - 40, inc_loop_h, BLUE, "INCREMENT LOOP", "for i = 1 to 100"))
    
#     # ===============================================================
#     # BIN LOOP CONTAINER
#     # ===============================================================
#     bin_loop_y = inc_loop_y + 40
#     bin_loop_h = 460
#     layers.add_elem(_loop_container(80, bin_loop_y, loop_w - 80, bin_loop_h, CYAN, "BIN LOOP", "for j = 1 to 87 (histogram bins)"))
    
#     # ===============================================================
#     # STEP 1: GET HISTOGRAM
#     # ===============================================================
#     step1_y = bin_loop_y + 45
#     step1_x = 100
    
#     layers.add_elem(_process_card(step1_x, step1_y, card_w, 70, CYAN, "1", "Get Histogram Stresses", [
#         "Pm = loadHisto[j, 0]  (membrane)",
#         "Pb = loadHisto[j, 1]  (bending)",
#         "N = loadHisto[j, 2]   (cycles)"
#     ]))
    
#     # Input Col 6
#     layers.add_elem(f'''
# <g transform="translate(10, {step1_y + 15})">
# <rect width="60" height="40" rx="4" fill="{CYAN}10" stroke="{CYAN}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <text x="30" y="16" fill="{CYAN}" font-size="7" text-anchor="middle" font-weight="600">Col 6</text>
# <text x="30" y="30" fill="#64748b" font-size="6" text-anchor="middle">Histogram</text>
# </g>
# <line x1="70" y1="{step1_y + 35}" x2="{step1_x - 5}" y2="{step1_y + 35}" stroke="{CYAN}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <circle cx="70" cy="{step1_y + 35}" r="{CONN_R}" fill="{CYAN}"/>
# {arrow_right(step1_x, step1_y + 35, CYAN)}
# ''')
    
#     # Arrow Step 1 -> Step 2
#     _arrow_v(layers, step1_x + card_w//2, step1_y + 70, step1_y + 95, CYAN)
    
#     # ===============================================================
#     # STEP 2: STATIC FAD CHECK
#     # ===============================================================
#     step2_y = step1_y + 100
    
#     # FAD curve mini visual
#     fad_point = ''
#     if kr and lr:
#         fad_px = 175 + min(lr/1.2, 1) * 70
#         fad_py = step2_y + 75 - min(kr, 1) * 50
#         fad_point = f'<circle cx="{fad_px}" cy="{fad_py}" r="4" fill="{life_color}" stroke="white" stroke-width="1"/>'
    
#     layers.add_elem(f'''<g transform="translate({step1_x},{step2_y})">
# <rect width="{card_w}" height="100" rx="8" fill="white" stroke="{GREEN}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="{card_w}" height="28" rx="8" fill="{GREEN}"/>
# <rect y="20" width="{card_w}" height="8" fill="{GREEN}"/>
# <circle cx="18" cy="14" r="10" fill="white"/>
# <text x="18" y="18" fill="{GREEN}" font-size="10" text-anchor="middle" font-weight="700">2</text>
# <text x="{card_w//2 + 12}" y="18" fill="white" font-size="10" text-anchor="middle" font-weight="600">Static FAD Check</text>

# <rect x="10" y="35" width="130" height="16" rx="3" fill="#fef3c7"/>
# <text x="75" y="47" fill="#92400e" font-size="8" text-anchor="middle">! Uses Pm₀=444, Pb₀=0</text>

# <text x="12" y="68" fill="#334155" font-size="8">Kr = K(Pm₀,Pb₀) / Kmat</text>
# <text x="12" y="82" fill="#334155" font-size="8">Lr = σref(Pm₀,Pb₀) / σy</text>
# <text x="12" y="95" fill="{GREEN}" font-size="8" font-weight="500">Check: Kr ≤ f(Lr)</text>

# <!-- Mini FAD curve -->
# <g transform="translate(150, 38)">
# <rect width="65" height="58" rx="4" fill="{GREEN}08" stroke="{GREEN}" stroke-width="0.5"/>
# <path d="M8 50 Q25 12 40 18 Q58 30 60 50" fill="{GREEN}12" stroke="{GREEN}" stroke-width="1"/>
# <text x="25" y="35" fill="{GREEN}" font-size="6">Safe</text>
# </g>
# </g>''')
#     layers.add_elem(fad_point)
    
#     # Input Col 1
#     layers.add_elem(f'''
# <g transform="translate(10, {step2_y + 35})">
# <rect width="60" height="55" rx="4" fill="{PURPLE}10" stroke="{PURPLE}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <text x="30" y="14" fill="{PURPLE}" font-size="7" text-anchor="middle" font-weight="600">Col 1</text>
# <text x="30" y="28" fill="#64748b" font-size="6" text-anchor="middle">Weld Type</text>
# <text x="30" y="40" fill="#94a3b8" font-size="6" text-anchor="middle">Kmat, σy</text>
# </g>
# <line x1="70" y1="{step2_y + 62}" x2="{step1_x - 5}" y2="{step2_y + 62}" stroke="{PURPLE}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <circle cx="70" cy="{step2_y + 62}" r="{CONN_R}" fill="{PURPLE}"/>
# {arrow_right(step1_x, step2_y + 62, PURPLE)}
# ''')
    
#     # FAD -> Diamond
#     fad_dia_x = step1_x + card_w + 70
#     fad_dia_y = step2_y + 50
#     add_dot(layers, step1_x + card_w, fad_dia_y, GREEN)
#     layers.add_conn(f'''
# {line_h(step1_x + card_w + CONN_R, fad_dia_y, fad_dia_x - dia_r - 5, GREEN)}
# {arrow_right(fad_dia_x - dia_r, fad_dia_y, GREEN)}
# ''', True)
    
#     layers.add_elem(_diamond(fad_dia_x, fad_dia_y, dia_r, AMBER, "Safe?"))
    
#     # FAD NO -> EXIT
#     add_dot(layers, fad_dia_x + dia_r, fad_dia_y, RED)
#     layers.add_conn(f'''
# {line_h(fad_dia_x + dia_r + CONN_R, fad_dia_y, exit_x - ARROW_H, RED)}
# {arrow_right(exit_x, fad_dia_y, RED)}
# ''', True)
#     layers.add_label(f'<text x="{fad_dia_x + dia_r + 15}" y="{fad_dia_y - 10}" fill="{RED}" font-size="10" font-weight="700">NO</text>')
#     layers.add_elem(_exit_box(exit_x + 5, fad_dia_y - 22, "FAD_FAIL", "Kr > f(Lr)"))
    
#     # FAD YES ↓
#     _arrow_v(layers, fad_dia_x, fad_dia_y + dia_r, fad_dia_y + dia_r + 40, GREEN, "YES")
    
#     # ===============================================================
#     # STEP 3: GEOMETRY CHECK
#     # ===============================================================
#     step3_y = step2_y + 140
#     step3_x = fad_dia_x - card_w//2
    
#     layers.add_elem(_process_card(step3_x, step3_y, card_w, 75, ORANGE, "3", "Geometry Check", [
#         "a ≥ B -> through-wall",
#         "a/c > 1.0 -> invalid shape",
#         "2c > W -> exceeds width",
#         f"B = {wt:.1f}mm (wall)"
#     ]))
    
#     # Input Col 4
#     layers.add_elem(f'''
# <g transform="translate(10, {step3_y + 20})">
# <rect width="60" height="45" rx="4" fill="{ORANGE}10" stroke="{ORANGE}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <text x="30" y="14" fill="{ORANGE}" font-size="7" text-anchor="middle" font-weight="600">Col 4</text>
# <text x="30" y="28" fill="#64748b" font-size="6" text-anchor="middle">Geometry</text>
# <text x="30" y="40" fill="#94a3b8" font-size="6" text-anchor="middle">B, W, ri</text>
# </g>
# <line x1="70" y1="{step3_y + 42}" x2="{step3_x - 5}" y2="{step3_y + 42}" stroke="{ORANGE}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <circle cx="70" cy="{step3_y + 42}" r="{CONN_R}" fill="{ORANGE}"/>
# {arrow_right(step3_x, step3_y + 42, ORANGE)}
# ''')
    
#     # Geometry -> Diamond
#     geom_dia_x = step3_x + card_w + 60
#     geom_dia_y = step3_y + 37
#     add_dot(layers, step3_x + card_w, geom_dia_y, ORANGE)
#     layers.add_conn(f'''
# {line_h(step3_x + card_w + CONN_R, geom_dia_y, geom_dia_x - dia_r - 5, ORANGE)}
# {arrow_right(geom_dia_x - dia_r, geom_dia_y, ORANGE)}
# ''', True)
    
#     layers.add_elem(_diamond(geom_dia_x, geom_dia_y, dia_r - 2, AMBER, "OK?"))
    
#     # Geometry NO -> route to EXIT area
#     layers.add_elem(f'''
# <circle cx="{geom_dia_x + dia_r - 2}" cy="{geom_dia_y}" r="{CONN_R}" fill="{RED}"/>
# <line x1="{geom_dia_x + dia_r - 2 + CONN_R}" y1="{geom_dia_y}" x2="{exit_x + 90}" y2="{geom_dia_y}" stroke="{RED}" stroke-width="1.5"/>
# <line x1="{exit_x + 90}" y1="{geom_dia_y}" x2="{exit_x + 90}" y2="{fad_dia_y + 23}" stroke="{RED}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <text x="{geom_dia_x + dia_r + 8}" y="{geom_dia_y - 8}" fill="{RED}" font-size="9" font-weight="600">NO</text>
# <text x="{exit_x + 95}" y="{geom_dia_y}" fill="{RED}" font-size="7">GEOM_FAIL</text>
# ''')
    
#     # Geometry YES ↓
#     _arrow_v(layers, geom_dia_x, geom_dia_y + dia_r - 2, step3_y + 105, GREEN, "YES")
    
#     # ===============================================================
#     # STEP 4: CALCULATE K
#     # ===============================================================
#     step4_y = step3_y + 110
#     step4_x = geom_dia_x - card_w//2
    
#     layers.add_elem(f'''<g transform="translate({step4_x},{step4_y})">
# <rect width="{card_w}" height="85" rx="8" fill="white" stroke="{PURPLE}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="{card_w}" height="28" rx="8" fill="{PURPLE}"/>
# <rect y="20" width="{card_w}" height="8" fill="{PURPLE}"/>
# <circle cx="18" cy="14" r="10" fill="white"/>
# <text x="18" y="18" fill="{PURPLE}" font-size="10" text-anchor="middle" font-weight="700">4</text>
# <text x="{card_w//2 + 12}" y="18" fill="white" font-size="10" text-anchor="middle" font-weight="600">Calculate K</text>

# <rect x="10" y="35" width="{card_w - 20}" height="20" rx="3" fill="{PURPLE}08"/>
# <text x="{card_w//2}" y="49" fill="{PURPLE}" font-size="9" text-anchor="middle" font-weight="600" font-style="italic">K = M · fw · kt · Mk · Mm · σ√πa</text>

# <text x="12" y="68" fill="#334155" font-size="8">K90 (depth), K0 (surface)</text>
# <text x="12" y="80" fill="#64748b" font-size="7">Using histogram Pm, Pb (dynamic)</text>
# </g>''')
    
#     # Input Col 2
#     layers.add_elem(f'''
# <g transform="translate(10, {step4_y + 30})">
# <rect width="60" height="45" rx="4" fill="{BLUE}10" stroke="{BLUE}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <text x="30" y="14" fill="{BLUE}" font-size="7" text-anchor="middle" font-weight="600">Col 2</text>
# <text x="30" y="28" fill="#64748b" font-size="6" text-anchor="middle">Location</text>
# <text x="30" y="40" fill="#94a3b8" font-size="6" text-anchor="middle">K formula</text>
# </g>
# <line x1="70" y1="{step4_y + 52}" x2="{step4_x - 5}" y2="{step4_y + 52}" stroke="{BLUE}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <circle cx="70" cy="{step4_y + 52}" r="{CONN_R}" fill="{BLUE}"/>
# {arrow_right(step4_x, step4_y + 52, BLUE)}
# ''')
    
#     # Arrow K -> Paris
#     _arrow_v(layers, step4_x + card_w//2, step4_y + 85, step4_y + 110, PURPLE, "ΔK")
    
#     # ===============================================================
#     # STEP 5: PARIS LAW
#     # ===============================================================
#     step5_y = step4_y + 115
#     step5_x = step4_x
    
#     layers.add_elem(f'''<g transform="translate({step5_x},{step5_y})">
# <rect width="{card_w}" height="75" rx="8" fill="white" stroke="{AMBER}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="{card_w}" height="28" rx="8" fill="{AMBER}"/>
# <rect y="20" width="{card_w}" height="8" fill="{AMBER}"/>
# <circle cx="18" cy="14" r="10" fill="white"/>
# <text x="18" y="18" fill="{AMBER}" font-size="10" text-anchor="middle" font-weight="700">5</text>
# <text x="{card_w//2 + 12}" y="18" fill="white" font-size="10" text-anchor="middle" font-weight="600">Paris Law</text>

# <rect x="10" y="35" width="130" height="18" rx="3" fill="{AMBER}08"/>
# <text x="75" y="48" fill="{AMBER}" font-size="10" text-anchor="middle" font-weight="600">da/dN = C · ΔK^m</text>

# <text x="12" y="65" fill="#334155" font-size="8">Two-stage: m₁={m1:.2f}, m₂={m2:.2f}</text>
# <text x="150" y="65" fill="#64748b" font-size="7">ΔKth={dk_th}</text>
# </g>''')
    
#     # Input Col 5
#     layers.add_elem(f'''
# <g transform="translate(10, {step5_y + 30})">
# <rect width="60" height="40" rx="4" fill="{AMBER}10" stroke="{AMBER}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <text x="30" y="14" fill="{AMBER}" font-size="7" text-anchor="middle" font-weight="600">Col 5</text>
# <text x="30" y="28" fill="#64748b" font-size="6" text-anchor="middle">C, m, ΔKth</text>
# </g>
# <line x1="70" y1="{step5_y + 50}" x2="{step5_x - 5}" y2="{step5_y + 50}" stroke="{AMBER}" stroke-width="1.5" stroke-dasharray="4,2"/>
# <circle cx="70" cy="{step5_y + 50}" r="{CONN_R}" fill="{AMBER}"/>
# {arrow_right(step5_x, step5_y + 50, AMBER)}
# ''')
    
#     # Arrow Paris -> Grow
#     _arrow_v(layers, step5_x + card_w//2, step5_y + 75, step5_y + 100, AMBER, "da/dN")
    
#     # ===============================================================
#     # STEP 6: GROW CRACK
#     # ===============================================================
#     step6_y = step5_y + 105
#     step6_x = step5_x
    
#     layers.add_elem(_process_card(step6_x, step6_y, card_w, 70, CYAN, "6", "Grow Crack", [
#         "dN = N / (increments × blocks)",
#         "a += da/dN × dN",
#         "c += dc/dN × dN",
#         "Nc += dN (accumulate)"
#     ]))
    
#     # ===============================================================
#     # BIN LOOP BACK ARROW
#     # ===============================================================
#     bin_loop_back_x = loop_w - 20
#     bin_loop_target_y = bin_loop_y + 35
    
#     layers.add_elem(f'''
# <circle cx="{step6_x + card_w//2}" cy="{step6_y + 70}" r="{CONN_R}" fill="{CYAN}"/>
# <path d="M{step6_x + card_w//2} {step6_y + 70 + CONN_R}
#          L{step6_x + card_w//2} {step6_y + 85}
#          Q{step6_x + card_w//2} {step6_y + 93} {step6_x + card_w//2 + 8} {step6_y + 93}
#          L{bin_loop_back_x - 8} {step6_y + 93}
#          Q{bin_loop_back_x} {step6_y + 93} {bin_loop_back_x} {step6_y + 85}
#          L{bin_loop_back_x} {bin_loop_target_y + 8}
#          Q{bin_loop_back_x} {bin_loop_target_y} {bin_loop_back_x - 8} {bin_loop_target_y}
#          L{step1_x + card_w//2 + ARROW_H + 5} {bin_loop_target_y}"
#       fill="none" stroke="{CYAN}" stroke-width="1.5"/>
# {arrow_left(step1_x + card_w//2 + 5, bin_loop_target_y, CYAN)}
# <text x="{bin_loop_back_x + 5}" y="{(bin_loop_target_y + step6_y + 75)//2}" fill="{CYAN}" font-size="8" transform="rotate(90 {bin_loop_back_x + 5} {(bin_loop_target_y + step6_y + 75)//2})">next bin -></text>
# ''')
    
#     # ===============================================================
#     # INCREMENT LOOP BACK (outside bin loop)
#     # ===============================================================
#     inc_loop_back_x = loop_w - 5
#     inc_loop_target_y = inc_loop_y + 32
    
#     layers.add_elem(f'''
# <path d="M{bin_loop_back_x} {step6_y + 93}
#          L{inc_loop_back_x - 8} {step6_y + 93}
#          Q{inc_loop_back_x} {step6_y + 93} {inc_loop_back_x} {step6_y + 85}
#          L{inc_loop_back_x} {inc_loop_target_y + 8}
#          Q{inc_loop_back_x} {inc_loop_target_y} {inc_loop_back_x - 8} {inc_loop_target_y}
#          L{cx + ARROW_H + 5} {inc_loop_target_y}"
#       fill="none" stroke="{BLUE}" stroke-width="1.5" stroke-dasharray="5,3"/>
# {arrow_left(cx + 5, inc_loop_target_y, BLUE)}
# <text x="{inc_loop_back_x + 5}" y="{(inc_loop_target_y + step6_y + 85)//2}" fill="{BLUE}" font-size="8" transform="rotate(90 {inc_loop_back_x + 5} {(inc_loop_target_y + step6_y + 85)//2})">next increment -></text>
# ''')
    
#     # ===============================================================
#     # YEAR INCREMENT + SAFETY CHECK
#     # ===============================================================
#     year_inc_y = inc_loop_y + inc_loop_h + 15
    
#     layers.add_elem(f'''<g transform="translate({cx - 70},{year_inc_y})">
# <rect width="140" height="35" rx="6" fill="{PURPLE}15" stroke="{PURPLE}" stroke-width="1.5"/>
# <text x="70" y="15" fill="{PURPLE}" font-size="9" text-anchor="middle" font-weight="600">Year Increment</text>
# <text x="70" y="28" fill="#64748b" font-size="8" text-anchor="middle">n_hist_loops++</text>
# </g>''')
    
#     _arrow_v(layers, cx, inc_loop_y + inc_loop_h, year_inc_y, PURPLE)
    
#     # Safety Check Diamond
#     safety_dia_y = year_inc_y + 55
#     layers.add_elem(_diamond(cx, safety_dia_y, dia_r, AMBER, "safe?"))
#     _arrow_v(layers, cx, year_inc_y + 35, safety_dia_y - dia_r, PURPLE)
    
#     # Safety NO -> EXIT
#     layers.add_elem(f'''
# <circle cx="{cx + dia_r}" cy="{safety_dia_y}" r="{CONN_R}" fill="{RED}"/>
# <line x1="{cx + dia_r + CONN_R}" y1="{safety_dia_y}" x2="{exit_x + 90}" y2="{safety_dia_y}" stroke="{RED}" stroke-width="1.5"/>
# <text x="{cx + dia_r + 12}" y="{safety_dia_y - 8}" fill="{RED}" font-size="9" font-weight="600">NO</text>
# <text x="{exit_x + 45}" y="{safety_dia_y - 8}" fill="{RED}" font-size="7">loops×blocks &gt; 5000</text>
# <line x1="{exit_x + 90}" y1="{safety_dia_y}" x2="{exit_x + 90}" y2="{fad_dia_y + 23}" stroke="{RED}" stroke-width="1.5" stroke-dasharray="4,2"/>
# ''')
    
#     # Safety YES -> Year Loop Back
#     year_loop_back_x = 35
#     layers.add_elem(f'''
# <circle cx="{cx}" cy="{safety_dia_y + dia_r}" r="{CONN_R}" fill="{GREEN}"/>
# <path d="M{cx} {safety_dia_y + dia_r + CONN_R}
#          L{cx} {safety_dia_y + dia_r + 18}
#          Q{cx} {safety_dia_y + dia_r + 26} {cx - 8} {safety_dia_y + dia_r + 26}
#          L{year_loop_back_x + 8} {safety_dia_y + dia_r + 26}
#          Q{year_loop_back_x} {safety_dia_y + dia_r + 26} {year_loop_back_x} {safety_dia_y + dia_r + 18}
#          L{year_loop_back_x} {year_dia_y + 8}
#          Q{year_loop_back_x} {year_dia_y} {year_loop_back_x + 8} {year_dia_y}
#          L{cx - dia_r - ARROW_H} {year_dia_y}"
#       fill="none" stroke="{GREEN}" stroke-width="2"/>
# {arrow_right(cx - dia_r, year_dia_y, GREEN)}
# <text x="{cx + 10}" y="{safety_dia_y + dia_r + 14}" fill="{GREEN}" font-size="9" font-weight="600">YES</text>
# <text x="{year_loop_back_x - 5}" y="{(year_dia_y + safety_dia_y)//2}" fill="{PURPLE}" font-size="8" font-weight="600" transform="rotate(-90 {year_loop_back_x - 5} {(year_dia_y + safety_dia_y)//2})">next year -></text>
# ''')
    
#     # ===============================================================
#     # RESULTS (after loop exits)
#     # ===============================================================
#     results_y = loop_y + loop_h + 35
    
#     # Exit paths merge to results
#     layers.add_elem(f'''
# <line x1="{exit_x + 90}" y1="{fad_dia_y + 23}" x2="{exit_x + 90}" y2="{results_y + 30}" stroke="{RED}" stroke-width="1.5"/>
# {arrow_down(exit_x + 90, results_y + 30, RED)}
# ''')
    
#     layers.add_elem(f'''<g transform="translate({cx - 120},{results_y})">
# <rect width="240" height="60" rx="30" fill="{life_color}15" stroke="{life_color}" stroke-width="2"/>
# <text x="120" y="24" fill="{life_color}" font-size="13" text-anchor="middle" font-weight="600">RESULTS</text>
# <text x="120" y="42" fill="#334155" font-size="9" text-anchor="middle">Kr = {kr_str}, Lr = {lr_str}</text>
# <text x="120" y="54" fill="#64748b" font-size="8" text-anchor="middle">years, failure_mode -> Output Section</text>
# </g>''')
    
#     # Connect exit to results
#     layers.add_elem(f'''
# <line x1="{exit_x + 90}" y1="{results_y + 30}" x2="{cx + 120}" y2="{results_y + 30}" stroke="{life_color}" stroke-width="1.5"/>
# ''')
    
#     # Legend
#     layers.add_elem(f'''<g transform="translate({exit_x - 30},{results_y})">
# <rect width="150" height="60" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>
# <text x="75" y="15" fill="#64748b" font-size="8" text-anchor="middle" font-weight="600">Exit Conditions</text>
# <text x="10" y="30" fill="{RED}" font-size="7">• FAD_FAIL: Kr &gt; f(Lr)</text>
# <text x="10" y="42" fill="{ORANGE}" font-size="7">• GEOM_FAIL: a≥B, a/c&gt;1</text>
# <text x="10" y="54" fill="{PURPLE}" font-size="7">• MAX_YEARS: 60 yrs or 5000 loops</text>
# </g>''')
    
#     return header + layers.render()






































# """
# Main Loop Section - Standardized Layout System

# LAYOUT GRID:
# - All measurements based on standard units
# - Consistent spacing prevents collisions
# - Both zoom levels show SAME structure, different detail

# LOOP PATTERN (all 3 loops follow this):
#     +---> [CONDITION] --NO---> [EXIT/NEXT]
#     |         |
#     |        YES
#     |         ↓
#     |    [BODY...]
#     |         |
#     +---------+
# """

# from typing import Dict, Any, Optional
# from .layout import (
#     SECTION_MAIN_LOOP_Y,
#     PAD, HEADER_HEIGHT, CORNER_R, ARROW_H, ARROW_W, GAP, CONN_R, STROKE,
#     FLOW_DIAMOND_R, FLOW_DIAMOND_SM_R,
#     Bounds, DiamondBounds,
# )
# from .flow import (
#     BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY, ORANGE, UNSELECTED,
#     Layers, line_v, line_h, arrow_down, arrow_right, arrow_left,
#     corner_dr, corner_dl, corner_rd, corner_ld,
# )
# from .input_helpers import add_dot, conn_arrow, conn_line


# # ===============================================================================
# # STANDARDIZED DIMENSIONS
# # ===============================================================================

# class Dims:
#     """Standardized dimensions for consistent layout."""
    
#     # COMPACT (z0)
#     class Z0:
#         CARD_W = 155
#         CARD_H_SM = 40      # Small card (1-2 lines)
#         CARD_H_MD = 55      # Medium card (3-4 lines)
#         CARD_H_LG = 70      # Large card (5+ lines)
#         DIAMOND_R = 20
        
#         V_GAP = 12          # Vertical gap between elements
#         H_GAP = 40          # Horizontal gap (card to diamond)
#         EXIT_GAP = 55       # Gap to exit box
        
#         LOOP_PAD = 12       # Padding inside loop container
#         LOOP_HEADER = 22    # Loop header height
        
#         LOOPBACK_OFFSET = 18  # Distance of loopback arrow from content
        
#         INPUT_W = 45        # Input label width
#         INPUT_GAP = 8       # Gap from input to card
        
#         FONT_TITLE = 9
#         FONT_BODY = 7
#         FONT_LABEL = 6
    
#     # EXPANDED (z1)
#     class Z1:
#         CARD_W = 210
#         CARD_H_SM = 55
#         CARD_H_MD = 80
#         CARD_H_LG = 110
#         DIAMOND_R = 26
        
#         V_GAP = 18
#         H_GAP = 55
#         EXIT_GAP = 70
        
#         LOOP_PAD = 18
#         LOOP_HEADER = 28
        
#         LOOPBACK_OFFSET = 22
        
#         INPUT_W = 55
#         INPUT_GAP = 10
        
#         FONT_TITLE = 10
#         FONT_BODY = 8
#         FONT_LABEL = 7


# # ===============================================================================
# # STANDARDIZED RENDERERS
# # ===============================================================================

# def _pill(x: int, y: int, w: int, h: int, color: str, text: str, subtext: str = "", font: int = 10) -> str:
#     """Rounded pill shape for start/end nodes."""
#     sub = f'<text x="{w//2}" y="{h//2+11}" fill="#64748b" font-size="{font-2}" text-anchor="middle">{subtext}</text>' if subtext else ''
#     ty = h//2 + 3 if not subtext else h//2 - 3
#     return f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="{h//2}" fill="{color}15" stroke="{color}" stroke-width="1.5"/>
# <text x="{w//2}" y="{ty}" fill="{color}" font-size="{font}" text-anchor="middle" font-weight="600">{text}</text>
# {sub}
# </g>'''


# def _diamond(cx: int, cy: int, r: int, color: str, text: str, font: int = 8) -> str:
#     """Decision diamond centered at (cx, cy)."""
#     inner = int(r * 0.71)
#     return f'''<g transform="translate({cx},{cy})">
# <g transform="rotate(45)">
# <rect x="{-inner}" y="{-inner}" width="{inner*2}" height="{inner*2}" rx="3" fill="#fef3c7" stroke="{color}" stroke-width="1.5"/>
# </g>
# <text y="3" fill="#92400e" font-size="{font}" text-anchor="middle" font-weight="600">{text}</text>
# </g>'''


# def _card(x: int, y: int, w: int, h: int, color: str, num: str, title: str, 
#           lines: list, font_title: int = 9, font_body: int = 7, hdr_h: int = 24) -> str:
#     """Process card with numbered header."""
#     content = '\n'.join([
#         f'<text x="10" y="{hdr_h + 12 + i*11}" fill="#334155" font-size="{font_body}">{line}</text>'
#         for i, line in enumerate(lines)
#     ])
#     return f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="6" fill="white" stroke="{color}" stroke-width="1.5" filter="url(#shadow)"/>
# <rect width="{w}" height="{hdr_h}" rx="6" fill="{color}"/>
# <rect y="{hdr_h-6}" width="{w}" height="6" fill="{color}"/>
# <circle cx="14" cy="{hdr_h//2}" r="8" fill="white"/>
# <text x="14" y="{hdr_h//2+3}" fill="{color}" font-size="{font_title-1}" text-anchor="middle" font-weight="700">{num}</text>
# <text x="{w//2+8}" y="{hdr_h//2+3}" fill="white" font-size="{font_title}" text-anchor="middle" font-weight="600">{title}</text>
# {content}
# </g>'''


# def _exit_box(x: int, y: int, w: int, h: int, label: str, font: int = 8) -> str:
#     """Red exit box."""
#     return f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="4" fill="{RED}"/>
# <text x="{w//2}" y="{h//2-3}" fill="white" font-size="{font+1}" text-anchor="middle" font-weight="700">EXIT</text>
# <text x="{w//2}" y="{h//2+9}" fill="#fecaca" font-size="{font-1}" text-anchor="middle">{label}</text>
# </g>'''


# def _loop_box(x: int, y: int, w: int, h: int, color: str, title: str, 
#               hdr_h: int = 22, font: int = 8) -> str:
#     """Loop container with header label."""
#     return f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="8" fill="{color}03" stroke="{color}" stroke-width="1.5" stroke-dasharray="6,3"/>
# <rect x="6" y="4" width="{len(title)*6+16}" height="{hdr_h}" rx="4" fill="{color}"/>
# <text x="{len(title)*3+14}" y="{hdr_h//2+7}" fill="white" font-size="{font}" text-anchor="middle" font-weight="600">{title}</text>
# </g>'''


# def _input_label(x: int, y: int, w: int, h: int, color: str, col: str, name: str, font: int = 7) -> str:
#     """Input source label box."""
#     return f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="3" fill="{color}10" stroke="{color}" stroke-width="1" stroke-dasharray="3,2"/>
# <text x="{w//2}" y="{h//2-2}" fill="{color}" font-size="{font}" text-anchor="middle" font-weight="600">{col}</text>
# <text x="{w//2}" y="{h//2+8}" fill="#64748b" font-size="{font-1}" text-anchor="middle">{name}</text>
# </g>'''


# def _arrow_v(layers: Layers, x: int, y1: int, y2: int, color: str):
#     """Vertical arrow from y1 to y2."""
#     add_dot(layers, x, y1, color)
#     layers.add_conn(f'{line_v(x, y1 + CONN_R, y2 - ARROW_H, color)}{arrow_down(x, y2, color)}', True)


# def _arrow_h(layers: Layers, x1: int, y: int, x2: int, color: str):
#     """Horizontal arrow from x1 to x2 (x2 > x1 = right, else left)."""
#     add_dot(layers, x1, y, color)
#     if x2 > x1:
#         layers.add_conn(f'{line_h(x1 + CONN_R, y, x2 - ARROW_H, color)}{arrow_right(x2, y, color)}', True)
#     else:
#         layers.add_conn(f'{line_h(x2 + ARROW_H, y, x1 - CONN_R, color)}{arrow_left(x2, y, color)}', True)


# def _label(layers: Layers, x: int, y: int, text: str, color: str, font: int = 8, anchor: str = "start"):
#     """Add text label."""
#     layers.add_label(f'<text x="{x}" y="{y}" fill="{color}" font-size="{font}" text-anchor="{anchor}" font-weight="600">{text}</text>')


# # ===============================================================================
# # MAIN ENTRY POINT
# # ===============================================================================

# def main_loop_section(data: Dict[str, Any]) -> str:
#     """Generate main loop section with both zoom levels."""
    
#     init_a = data.get('init_a', data.get('a', 0.5))
#     init_2c = data.get('init_2c', data.get('2c', 2.0))
#     paris = data.get('paris', {'m1': 4.30, 'm2': 3.00, 'dk_th': 57})
#     final_kr = data.get('final_kr', None)
#     final_lr = data.get('final_lr', None)
#     life_color = data.get('life_color', GRAY)
#     wt = data.get('wt', 31.75)
    
#     m1 = paris.get('m1', 4.30)
#     m2 = paris.get('m2', 3.00)
#     dk_th = paris.get('dk_th', 57)
    
#     z0 = _render_loop(Dims.Z0, init_a, init_2c, wt, m1, m2, dk_th, final_kr, final_lr, life_color)
#     z1 = _render_loop(Dims.Z1, init_a, init_2c, wt, m1, m2, dk_th, final_kr, final_lr, life_color)
    
#     return f'''
# <g class="main-loop-section" transform="translate(30, {SECTION_MAIN_LOOP_Y})">
#     <g class="zoom-1-only">{z0}</g>
#     <g class="zoom-2">{z1}</g>
# </g>
# '''


# # ===============================================================================
# # UNIFIED RENDERER (works for both zoom levels)
# # ===============================================================================

# def _render_loop(D, init_a: float, init_2c: float, wt: float,
#                  m1: float, m2: float, dk_th: float,
#                  kr: Optional[float], lr: Optional[float], life_color: str) -> str:
#     """
#     Render the complete algorithm with standardized spacing.
#     D = Dims.Z0 or Dims.Z1 for different detail levels.
#     """
    
#     layers = Layers()
#     kr_str = f'{kr:.3f}' if kr else '--'
#     lr_str = f'{lr:.3f}' if lr else '--'
    
#     # ===============================================================
#     # LAYOUT CALCULATION
#     # All positions calculated from standardized dimensions
#     # ===============================================================
    
#     # Left margin for loopback arrows
#     LEFT_MARGIN = D.LOOPBACK_OFFSET + 10
    
#     # Main content area
#     CONTENT_X = LEFT_MARGIN + D.INPUT_W + D.INPUT_GAP
#     CARD_CENTER = CONTENT_X + D.CARD_W // 2
    
#     # Diamond position (to right of cards)
#     DIA_X = CONTENT_X + D.CARD_W + D.H_GAP
    
#     # Exit box position
#     EXIT_X = DIA_X + D.DIAMOND_R + D.EXIT_GAP
#     EXIT_W = 65 if D == Dims.Z0 else 80
#     EXIT_H = 35 if D == Dims.Z0 else 42
    
#     # Total width
#     TOTAL_W = EXIT_X + EXIT_W + D.LOOP_PAD
    
#     # Loopback X positions
#     YEAR_LOOPBACK_X = LEFT_MARGIN - D.LOOPBACK_OFFSET
#     INC_LOOPBACK_X = TOTAL_W + 5
#     BIN_LOOPBACK_X = TOTAL_W - D.LOOPBACK_OFFSET
    
#     # ===============================================================
#     # HEADER
#     # ===============================================================
#     header = f'''
# <text x="0" y="16" fill="{PURPLE}" font-size="{D.FONT_TITLE + 2}" font-weight="700">🔄 MAIN CALCULATION LOOP</text>
# <text x="280" y="16" fill="#94a3b8" font-size="{D.FONT_BODY}">fCrackGrow6: Year -> Increment -> Bin</text>
# '''
    
#     y = 35  # Current Y position (tracks vertical progress)
    
#     # ===============================================================
#     # INITIALIZE
#     # ===============================================================
#     init_h = 35 if D == Dims.Z0 else 45
#     layers.add_elem(_pill(CARD_CENTER - 60, y, 120, init_h, GREEN, 
#                           "INITIALIZE", f"a₀={init_a:.2f}, 2c₀={init_2c:.1f}", D.FONT_TITLE))
    
#     # Input Col 3
#     layers.add_elem(_input_label(LEFT_MARGIN, y + 5, D.INPUT_W, 25, GREEN, "Col 3", "Crack", D.FONT_LABEL))
#     layers.add_elem(f'''
# <line x1="{LEFT_MARGIN + D.INPUT_W}" y1="{y + 17}" x2="{CARD_CENTER - 65}" y2="{y + 17}" 
#       stroke="{GREEN}" stroke-width="1" stroke-dasharray="3,2"/>
# <circle cx="{LEFT_MARGIN + D.INPUT_W}" cy="{y + 17}" r="{CONN_R}" fill="{GREEN}"/>
# ''')
    
#     y += init_h + D.V_GAP
    
#     # ===============================================================
#     # YEAR LOOP START
#     # ===============================================================
#     year_loop_y = y
#     year_loop_h = 0  # Will calculate after adding content
    
#     # Year condition diamond
#     y += D.LOOP_PAD + D.LOOP_HEADER
#     _arrow_v(layers, CARD_CENTER, year_loop_y - D.V_GAP + init_h, y, PURPLE)
    
#     year_dia_y = y + D.DIAMOND_R
#     layers.add_elem(_diamond(DIA_X, year_dia_y, D.DIAMOND_R, AMBER, "yr<60?", D.FONT_BODY))
    
#     # Arrow into year diamond
#     _arrow_h(layers, CARD_CENTER, year_dia_y, DIA_X - D.DIAMOND_R, PURPLE)
    
#     # Year NO -> EXIT
#     _arrow_h(layers, DIA_X + D.DIAMOND_R, year_dia_y, EXIT_X, RED)
#     _label(layers, DIA_X + D.DIAMOND_R + 5, year_dia_y - 8, "NO", RED, D.FONT_LABEL)
#     layers.add_elem(_exit_box(EXIT_X, year_dia_y - EXIT_H//2, EXIT_W, EXIT_H, "MAX_YRS", D.FONT_BODY))
    
#     # Year YES ↓
#     y += D.DIAMOND_R * 2 + D.V_GAP
#     _arrow_v(layers, DIA_X, year_dia_y + D.DIAMOND_R, y, GREEN)
#     _label(layers, DIA_X + 5, year_dia_y + D.DIAMOND_R + 10, "YES", GREEN, D.FONT_LABEL)
    
#     # ===============================================================
#     # INCREMENT LOOP START
#     # ===============================================================
#     inc_loop_y = y
    
#     # Increment condition diamond
#     y += D.LOOP_PAD + D.LOOP_HEADER
    
#     inc_dia_y = y + D.DIAMOND_R
#     layers.add_elem(_diamond(DIA_X, inc_dia_y, D.DIAMOND_R, AMBER, "i<100?", D.FONT_BODY))
    
#     # Arrow into increment diamond  
#     _arrow_h(layers, CARD_CENTER, inc_dia_y, DIA_X - D.DIAMOND_R, BLUE)
    
#     # Increment complete -> goes up to year increment
#     _label(layers, DIA_X + D.DIAMOND_R + 5, inc_dia_y - 8, "NO", BLUE, D.FONT_LABEL)
    
#     # Increment YES ↓
#     y += D.DIAMOND_R * 2 + D.V_GAP
#     _arrow_v(layers, DIA_X, inc_dia_y + D.DIAMOND_R, y, GREEN)
#     _label(layers, DIA_X + 5, inc_dia_y + D.DIAMOND_R + 10, "YES", GREEN, D.FONT_LABEL)
    
#     # ===============================================================
#     # BIN LOOP START
#     # ===============================================================
#     bin_loop_y = y
    
#     # Bin condition diamond
#     y += D.LOOP_PAD + D.LOOP_HEADER
    
#     bin_dia_y = y + D.DIAMOND_R
#     layers.add_elem(_diamond(DIA_X, bin_dia_y, D.DIAMOND_R, AMBER, "j<87?", D.FONT_BODY))
    
#     # Arrow into bin diamond
#     _arrow_h(layers, CARD_CENTER, bin_dia_y, DIA_X - D.DIAMOND_R, CYAN)
    
#     # Bin complete -> goes to increment++
#     _label(layers, DIA_X + D.DIAMOND_R + 5, bin_dia_y - 8, "NO", CYAN, D.FONT_LABEL)
    
#     # Bin YES ↓
#     y += D.DIAMOND_R * 2 + D.V_GAP
#     _arrow_v(layers, DIA_X, bin_dia_y + D.DIAMOND_R, y, GREEN)
#     _label(layers, DIA_X + 5, bin_dia_y + D.DIAMOND_R + 10, "YES", GREEN, D.FONT_LABEL)
    
#     # ===============================================================
#     # STEP 1: GET HISTOGRAM
#     # ===============================================================
#     step1_y = y
#     step1_h = D.CARD_H_SM
#     layers.add_elem(_card(CONTENT_X, step1_y, D.CARD_W, step1_h, CYAN, "1", "Get Histogram",
#                           ["Pm, Pb, N <- bin[j]"], D.FONT_TITLE, D.FONT_BODY))
    
#     layers.add_elem(_input_label(LEFT_MARGIN, step1_y + 5, D.INPUT_W, 25, CYAN, "Col 6", "Histo", D.FONT_LABEL))
#     layers.add_elem(f'<line x1="{LEFT_MARGIN + D.INPUT_W}" y1="{step1_y + 17}" x2="{CONTENT_X}" y2="{step1_y + 17}" stroke="{CYAN}" stroke-width="1" stroke-dasharray="3,2"/>')
    
#     y += step1_h + D.V_GAP
#     _arrow_v(layers, CONTENT_X + D.CARD_W//2, step1_y + step1_h, y, CYAN)
    
#     # ===============================================================
#     # STEP 2: FAD CHECK
#     # ===============================================================
#     step2_y = y
#     step2_h = D.CARD_H_MD
    
#     if D == Dims.Z0:
#         step2_lines = ["Kr,Lr from Pm₀=444", "Check: Kr ≤ f(Lr)"]
#     else:
#         step2_lines = ["! Static: Pm₀=444, Pb₀=0", "Kr = K(Pm₀) / Kmat", "Lr = σref(Pm₀) / σy", "Check: Kr ≤ f(Lr)"]
    
#     layers.add_elem(_card(CONTENT_X, step2_y, D.CARD_W, step2_h, GREEN, "2", "FAD Check",
#                           step2_lines, D.FONT_TITLE, D.FONT_BODY))
    
#     layers.add_elem(_input_label(LEFT_MARGIN, step2_y + 5, D.INPUT_W, 25, PURPLE, "Col 1", "Weld", D.FONT_LABEL))
#     layers.add_elem(f'<line x1="{LEFT_MARGIN + D.INPUT_W}" y1="{step2_y + 17}" x2="{CONTENT_X}" y2="{step2_y + 17}" stroke="{PURPLE}" stroke-width="1" stroke-dasharray="3,2"/>')
    
#     # FAD -> Diamond
#     fad_dia_y = step2_y + step2_h // 2
#     _arrow_h(layers, CONTENT_X + D.CARD_W, fad_dia_y, DIA_X - D.DIAMOND_R, GREEN)
#     layers.add_elem(_diamond(DIA_X, fad_dia_y, D.DIAMOND_R, AMBER, "Safe?", D.FONT_BODY))
    
#     # FAD NO -> EXIT
#     fad_exit_y = year_dia_y + EXIT_H//2 + 8
#     add_dot(layers, DIA_X + D.DIAMOND_R, fad_dia_y, RED)
#     layers.add_conn(f'''
# {line_h(DIA_X + D.DIAMOND_R + CONN_R, fad_dia_y, EXIT_X + EXIT_W//2, RED)}
# <line x1="{EXIT_X + EXIT_W//2}" y1="{fad_dia_y}" x2="{EXIT_X + EXIT_W//2}" y2="{fad_exit_y}" stroke="{RED}" stroke-width="1.5" stroke-dasharray="3,2"/>
# ''', True)
#     _label(layers, DIA_X + D.DIAMOND_R + 5, fad_dia_y - 8, "NO", RED, D.FONT_LABEL)
    
#     # FAD YES ↓
#     y += step2_h + D.V_GAP
#     _arrow_v(layers, DIA_X, fad_dia_y + D.DIAMOND_R, y, GREEN)
#     _label(layers, DIA_X + 5, fad_dia_y + D.DIAMOND_R + 10, "YES", GREEN, D.FONT_LABEL)
    
#     # ===============================================================
#     # STEP 3: GEOMETRY CHECK
#     # ===============================================================
#     step3_y = y
#     step3_h = D.CARD_H_SM if D == Dims.Z0 else D.CARD_H_MD
    
#     if D == Dims.Z0:
#         step3_lines = ["a<B, a/c<1, 2c<W"]
#     else:
#         step3_lines = ["a ≥ B -> through-wall", "a/c > 1.0 -> invalid", f"B = {wt:.1f}mm"]
    
#     # Center under diamond
#     step3_x = DIA_X - D.CARD_W//2
#     layers.add_elem(_card(step3_x, step3_y, D.CARD_W, step3_h, ORANGE, "3", "Geometry",
#                           step3_lines, D.FONT_TITLE, D.FONT_BODY))
    
#     layers.add_elem(_input_label(LEFT_MARGIN, step3_y + 5, D.INPUT_W, 25, ORANGE, "Col 4", "Geom", D.FONT_LABEL))
#     layers.add_elem(f'<line x1="{LEFT_MARGIN + D.INPUT_W}" y1="{step3_y + 17}" x2="{step3_x}" y2="{step3_y + 17}" stroke="{ORANGE}" stroke-width="1" stroke-dasharray="3,2"/>')
    
#     # Geometry -> Diamond
#     geom_dia_x = step3_x + D.CARD_W + D.H_GAP
#     geom_dia_y = step3_y + step3_h // 2
#     _arrow_h(layers, step3_x + D.CARD_W, geom_dia_y, geom_dia_x - D.DIAMOND_R, ORANGE)
#     layers.add_elem(_diamond(geom_dia_x, geom_dia_y, D.DIAMOND_R, AMBER, "OK?", D.FONT_BODY))
    
#     # Geometry NO -> routes to exit area
#     add_dot(layers, geom_dia_x + D.DIAMOND_R, geom_dia_y, RED)
#     layers.add_conn(f'''
# {line_h(geom_dia_x + D.DIAMOND_R + CONN_R, geom_dia_y, EXIT_X + EXIT_W + 10, RED)}
# <line x1="{EXIT_X + EXIT_W + 10}" y1="{geom_dia_y}" x2="{EXIT_X + EXIT_W + 10}" y2="{fad_exit_y}" stroke="{RED}" stroke-width="1.5" stroke-dasharray="3,2"/>
# ''', True)
#     _label(layers, geom_dia_x + D.DIAMOND_R + 5, geom_dia_y - 8, "NO", RED, D.FONT_LABEL)
    
#     # Geometry YES ↓
#     y += step3_h + D.V_GAP
#     _arrow_v(layers, geom_dia_x, geom_dia_y + D.DIAMOND_R, y, GREEN)
#     _label(layers, geom_dia_x + 5, geom_dia_y + D.DIAMOND_R + 10, "YES", GREEN, D.FONT_LABEL)
    
#     # ===============================================================
#     # STEP 4: CALCULATE K
#     # ===============================================================
#     step4_y = y
#     step4_h = D.CARD_H_SM if D == Dims.Z0 else D.CARD_H_MD
#     step4_x = geom_dia_x - D.CARD_W//2
    
#     if D == Dims.Z0:
#         step4_lines = ["K90,K0 = f(Pm,Pb)"]
#     else:
#         step4_lines = ["K = M·fw·kt·Mk·Mm·σ√πa", "K90 (depth), K0 (surface)"]
    
#     layers.add_elem(_card(step4_x, step4_y, D.CARD_W, step4_h, PURPLE, "4", "Calculate K",
#                           step4_lines, D.FONT_TITLE, D.FONT_BODY))
    
#     layers.add_elem(_input_label(LEFT_MARGIN, step4_y + 5, D.INPUT_W, 25, BLUE, "Col 2", "Loc", D.FONT_LABEL))
#     layers.add_elem(f'<line x1="{LEFT_MARGIN + D.INPUT_W}" y1="{step4_y + 17}" x2="{step4_x}" y2="{step4_y + 17}" stroke="{BLUE}" stroke-width="1" stroke-dasharray="3,2"/>')
    
#     y += step4_h + D.V_GAP
#     _arrow_v(layers, step4_x + D.CARD_W//2, step4_y + step4_h, y, PURPLE)
#     _label(layers, step4_x + D.CARD_W//2 + 8, step4_y + step4_h + D.V_GAP//2, "ΔK", PURPLE, D.FONT_LABEL)
    
#     # ===============================================================
#     # STEP 5: PARIS LAW
#     # ===============================================================
#     step5_y = y
#     step5_h = D.CARD_H_SM if D == Dims.Z0 else D.CARD_H_MD
#     step5_x = step4_x
    
#     if D == Dims.Z0:
#         step5_lines = ["da/dN = C·ΔK^m"]
#     else:
#         step5_lines = ["da/dN = C · ΔK^m", f"m₁={m1:.2f}, m₂={m2:.2f}, ΔKth={dk_th}"]
    
#     layers.add_elem(_card(step5_x, step5_y, D.CARD_W, step5_h, AMBER, "5", "Paris Law",
#                           step5_lines, D.FONT_TITLE, D.FONT_BODY))
    
#     layers.add_elem(_input_label(LEFT_MARGIN, step5_y + 5, D.INPUT_W, 25, AMBER, "Col 5", "Env", D.FONT_LABEL))
#     layers.add_elem(f'<line x1="{LEFT_MARGIN + D.INPUT_W}" y1="{step5_y + 17}" x2="{step5_x}" y2="{step5_y + 17}" stroke="{AMBER}" stroke-width="1" stroke-dasharray="3,2"/>')
    
#     y += step5_h + D.V_GAP
#     _arrow_v(layers, step5_x + D.CARD_W//2, step5_y + step5_h, y, AMBER)
    
#     # ===============================================================
#     # STEP 6: GROW CRACK
#     # ===============================================================
#     step6_y = y
#     step6_h = D.CARD_H_SM if D == Dims.Z0 else D.CARD_H_MD
#     step6_x = step5_x
    
#     if D == Dims.Z0:
#         step6_lines = ["a += da/dN·dN"]
#     else:
#         step6_lines = ["a += da/dN × dN", "c += dc/dN × dN", "Nc += dN"]
    
#     layers.add_elem(_card(step6_x, step6_y, D.CARD_W, step6_h, CYAN, "6", "Grow Crack",
#                           step6_lines, D.FONT_TITLE, D.FONT_BODY))
    
#     bin_body_end_y = step6_y + step6_h
#     y = bin_body_end_y + D.V_GAP
    
#     # ===============================================================
#     # BIN LOOP BACK (j++)
#     # ===============================================================
#     bin_inc_y = y
#     bin_inc_h = 22 if D == Dims.Z0 else 28
#     layers.add_elem(f'''<g transform="translate({step6_x},{bin_inc_y})">
# <rect width="{D.CARD_W}" height="{bin_inc_h}" rx="4" fill="{CYAN}15" stroke="{CYAN}" stroke-width="1"/>
# <text x="{D.CARD_W//2}" y="{bin_inc_h//2+3}" fill="{CYAN}" font-size="{D.FONT_BODY}" text-anchor="middle" font-weight="500">j++</text>
# </g>''')
    
#     _arrow_v(layers, step6_x + D.CARD_W//2, bin_body_end_y, bin_inc_y, CYAN)
    
#     # Bin loopback arrow (right side, back to bin condition)
#     bin_loopback_y = bin_inc_y + bin_inc_h
#     layers.add_elem(f'''
# <circle cx="{step6_x + D.CARD_W//2}" cy="{bin_loopback_y}" r="{CONN_R}" fill="{CYAN}"/>
# <path d="M{step6_x + D.CARD_W//2} {bin_loopback_y + CONN_R}
#          L{step6_x + D.CARD_W//2} {bin_loopback_y + 10}
#          L{BIN_LOOPBACK_X} {bin_loopback_y + 10}
#          L{BIN_LOOPBACK_X} {bin_dia_y}
#          L{DIA_X + D.DIAMOND_R + ARROW_H} {bin_dia_y}"
#       fill="none" stroke="{CYAN}" stroke-width="1.5"/>
# {arrow_left(DIA_X + D.DIAMOND_R, bin_dia_y, CYAN)}
# ''')
    
#     y = bin_loopback_y + D.V_GAP + 15
#     bin_loop_end_y = y
    
#     # ===============================================================
#     # INCREMENT LOOP BACK (i++) - triggered by bin NO
#     # ===============================================================
#     inc_inc_y = y
#     inc_inc_h = 22 if D == Dims.Z0 else 28
#     layers.add_elem(f'''<g transform="translate({CONTENT_X},{inc_inc_y})">
# <rect width="{D.CARD_W}" height="{inc_inc_h}" rx="4" fill="{BLUE}15" stroke="{BLUE}" stroke-width="1"/>
# <text x="{D.CARD_W//2}" y="{inc_inc_h//2+3}" fill="{BLUE}" font-size="{D.FONT_BODY}" text-anchor="middle" font-weight="500">i++</text>
# </g>''')
    
#     # Arrow from bin NO to i++
#     add_dot(layers, DIA_X + D.DIAMOND_R, bin_dia_y, CYAN)
#     layers.add_conn(f'''
# <path d="M{DIA_X + D.DIAMOND_R + CONN_R} {bin_dia_y}
#          L{BIN_LOOPBACK_X + 15} {bin_dia_y}
#          L{BIN_LOOPBACK_X + 15} {inc_inc_y + inc_inc_h//2}
#          L{CONTENT_X + D.CARD_W + ARROW_H} {inc_inc_y + inc_inc_h//2}"
#       fill="none" stroke="{CYAN}" stroke-width="1.5"/>
# {arrow_left(CONTENT_X + D.CARD_W, inc_inc_y + inc_inc_h//2, CYAN)}
# ''', True)
    
#     # Inc loopback arrow (further right, back to inc condition)
#     inc_loopback_y = inc_inc_y + inc_inc_h
#     layers.add_elem(f'''
# <circle cx="{CONTENT_X + D.CARD_W//2}" cy="{inc_loopback_y}" r="{CONN_R}" fill="{BLUE}"/>
# <path d="M{CONTENT_X + D.CARD_W//2} {inc_loopback_y + CONN_R}
#          L{CONTENT_X + D.CARD_W//2} {inc_loopback_y + 10}
#          L{INC_LOOPBACK_X} {inc_loopback_y + 10}
#          L{INC_LOOPBACK_X} {inc_dia_y}
#          L{DIA_X + D.DIAMOND_R + ARROW_H} {inc_dia_y}"
#       fill="none" stroke="{BLUE}" stroke-width="1.5"/>
# {arrow_left(DIA_X + D.DIAMOND_R, inc_dia_y, BLUE)}
# ''')
    
#     y = inc_loopback_y + D.V_GAP + 15
#     inc_loop_end_y = y
    
#     # ===============================================================
#     # YEAR LOOP BACK (year++) - triggered by inc NO
#     # ===============================================================
#     year_inc_y = y
#     year_inc_h = 22 if D == Dims.Z0 else 28
#     layers.add_elem(f'''<g transform="translate({CONTENT_X},{year_inc_y})">
# <rect width="{D.CARD_W}" height="{year_inc_h}" rx="4" fill="{PURPLE}15" stroke="{PURPLE}" stroke-width="1"/>
# <text x="{D.CARD_W//2}" y="{year_inc_h//2+3}" fill="{PURPLE}" font-size="{D.FONT_BODY}" text-anchor="middle" font-weight="500">year++ (loops++)</text>
# </g>''')
    
#     # Arrow from inc NO to year++
#     add_dot(layers, DIA_X + D.DIAMOND_R, inc_dia_y, BLUE)
#     layers.add_conn(f'''
# <path d="M{DIA_X + D.DIAMOND_R + CONN_R} {inc_dia_y}
#          L{INC_LOOPBACK_X + 10} {inc_dia_y}
#          L{INC_LOOPBACK_X + 10} {year_inc_y + year_inc_h//2}
#          L{CONTENT_X + D.CARD_W + ARROW_H} {year_inc_y + year_inc_h//2}"
#       fill="none" stroke="{BLUE}" stroke-width="1.5"/>
# {arrow_left(CONTENT_X + D.CARD_W, year_inc_y + year_inc_h//2, BLUE)}
# ''', True)
    
#     # Safety check diamond
#     safety_y = year_inc_y + year_inc_h + D.V_GAP
#     safety_dia_y = safety_y + D.DIAMOND_R
#     _arrow_v(layers, CONTENT_X + D.CARD_W//2, year_inc_y + year_inc_h, safety_dia_y - D.DIAMOND_R, PURPLE)
#     layers.add_elem(_diamond(CONTENT_X + D.CARD_W//2, safety_dia_y, D.DIAMOND_R, AMBER, "safe?", D.FONT_BODY))
    
#     # Safety NO -> EXIT
#     add_dot(layers, CONTENT_X + D.CARD_W//2 + D.DIAMOND_R, safety_dia_y, RED)
#     layers.add_conn(f'''
# {line_h(CONTENT_X + D.CARD_W//2 + D.DIAMOND_R + CONN_R, safety_dia_y, EXIT_X + EXIT_W + 10, RED)}
# <line x1="{EXIT_X + EXIT_W + 10}" y1="{safety_dia_y}" x2="{EXIT_X + EXIT_W + 10}" y2="{fad_exit_y}" stroke="{RED}" stroke-width="1.5" stroke-dasharray="3,2"/>
# ''', True)
#     _label(layers, CONTENT_X + D.CARD_W//2 + D.DIAMOND_R + 10, safety_dia_y - 8, "NO", RED, D.FONT_LABEL)
    
#     # Safety YES -> Year loopback (left side)
#     layers.add_elem(f'''
# <circle cx="{CONTENT_X + D.CARD_W//2}" cy="{safety_dia_y + D.DIAMOND_R}" r="{CONN_R}" fill="{GREEN}"/>
# <path d="M{CONTENT_X + D.CARD_W//2} {safety_dia_y + D.DIAMOND_R + CONN_R}
#          L{CONTENT_X + D.CARD_W//2} {safety_dia_y + D.DIAMOND_R + 12}
#          L{YEAR_LOOPBACK_X} {safety_dia_y + D.DIAMOND_R + 12}
#          L{YEAR_LOOPBACK_X} {year_dia_y}
#          L{DIA_X - D.DIAMOND_R - ARROW_H} {year_dia_y}"
#       fill="none" stroke="{GREEN}" stroke-width="1.5"/>
# {arrow_right(DIA_X - D.DIAMOND_R, year_dia_y, GREEN)}
# ''')
#     _label(layers, CONTENT_X + D.CARD_W//2 + 8, safety_dia_y + D.DIAMOND_R + 8, "YES", GREEN, D.FONT_LABEL)
    
#     year_loop_end_y = safety_dia_y + D.DIAMOND_R + 20
    
#     # ===============================================================
#     # LOOP CONTAINERS (draw after content so we know heights)
#     # ===============================================================
#     # Bin loop container
#     bin_loop_h = bin_loop_end_y - bin_loop_y
#     layers.add_elem(_loop_box(CONTENT_X - D.LOOP_PAD, bin_loop_y, 
#                               geom_dia_x + D.DIAMOND_R + D.H_GAP, bin_loop_h,
#                               CYAN, "BIN LOOP", D.LOOP_HEADER, D.FONT_BODY))
    
#     # Increment loop container  
#     inc_loop_h = inc_loop_end_y - inc_loop_y
#     layers.add_elem(_loop_box(CONTENT_X - D.LOOP_PAD * 2, inc_loop_y,
#                               BIN_LOOPBACK_X + 25 - (CONTENT_X - D.LOOP_PAD * 2), inc_loop_h,
#                               BLUE, "INCREMENT LOOP", D.LOOP_HEADER, D.FONT_BODY))
    
#     # Year loop container
#     year_loop_h = year_loop_end_y - year_loop_y
#     layers.add_elem(_loop_box(CONTENT_X - D.LOOP_PAD * 3, year_loop_y,
#                               INC_LOOPBACK_X + 20 - (CONTENT_X - D.LOOP_PAD * 3), year_loop_h,
#                               PURPLE, "YEAR LOOP", D.LOOP_HEADER, D.FONT_BODY))
    
#     # ===============================================================
#     # RESULTS
#     # ===============================================================
#     results_y = year_loop_end_y + D.V_GAP + 10
#     results_w = 140 if D == Dims.Z0 else 180
#     results_h = 40 if D == Dims.Z0 else 50
    
#     # Exit routes merge down to results
#     layers.add_elem(f'''
# <line x1="{EXIT_X + EXIT_W + 10}" y1="{fad_exit_y}" x2="{EXIT_X + EXIT_W + 10}" y2="{results_y + results_h//2}" stroke="{RED}" stroke-width="1.5"/>
# {arrow_left(CARD_CENTER + results_w//2, results_y + results_h//2, RED)}
# <line x1="{EXIT_X + EXIT_W + 10}" y1="{results_y + results_h//2}" x2="{CARD_CENTER + results_w//2 + ARROW_H}" y2="{results_y + results_h//2}" stroke="{life_color}" stroke-width="1.5"/>
# ''')
    
#     layers.add_elem(_pill(CARD_CENTER - results_w//2, results_y, results_w, results_h, life_color,
#                           "RESULTS", f"Kr={kr_str}, Lr={lr_str}", D.FONT_TITLE))
    
#     return header + layers.render()







# """
# Main Loop Section - True Flowchart with Diamond Branches

# PROPER FLOWCHART STYLE:
# - Each decision = Diamond
# - Each outcome = Separate card on its own path
# - YES/NO branches clearly visible
# - Selected path highlighted, others grayed

# Example for FAD Check:
#     +-------------+
#     | Calculate   |
#     | Kr, Lr      |
#     +------+------+
#            ▼
#          ◇---------------+
#        Safe?             |
#          |               |
#     +----+----+    +-----+-----+
#     |  YES    |    |    NO     |
#     | Continue|    |  EXIT     |
#     +----+----+    +-----------+
#          ▼
#     [Next Step]
# """

# from typing import Dict, Any, List, Tuple, Optional
# from dataclasses import dataclass
# from .layout import (
#     SECTION_MAIN_LOOP_Y, INPUT_COL_WIDTH, INPUT_COL_SPACING,
#     CONN_R, ARROW_H,
# )
# from .flow import (
#     BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY, ORANGE, UNSELECTED,
#     Layers, line_v, line_h, arrow_down, arrow_right, arrow_left, arrow_up,
# )
# from .input_helpers import add_dot


# # ===============================================================================
# # LAYOUT CONSTANTS
# # ===============================================================================

# TOTAL_WIDTH = 6 * INPUT_COL_SPACING


# @dataclass
# class FlowDims:
#     """Dimensions for flowchart layout."""
#     # Process boxes
#     box_w: int
#     box_h: int
    
#     # Option pills (branch outcomes)
#     pill_w: int
#     pill_h: int
    
#     # Diamonds
#     diamond_r: int
    
#     # Spacing
#     v_gap: int           # Vertical between elements
#     h_gap: int           # Horizontal between branches
#     branch_offset: int   # How far branches spread
    
#     # Loop
#     loop_pad: int
#     loop_header_h: int
    
#     # Fonts
#     font_title: int
#     font_body: int
#     font_label: int
#     font_small: int


# Z0 = FlowDims(
#     box_w=180, box_h=55,
#     pill_w=85, pill_h=38,
#     diamond_r=26,
#     v_gap=18, h_gap=25, branch_offset=110,
#     loop_pad=15, loop_header_h=26,
#     font_title=10, font_body=8, font_label=7, font_small=6
# )

# Z1 = FlowDims(
#     box_w=220, box_h=70,
#     pill_w=105, pill_h=48,
#     diamond_r=32,
#     v_gap=24, h_gap=35, branch_offset=140,
#     loop_pad=20, loop_header_h=32,
#     font_title=11, font_body=9, font_label=8, font_small=7
# )


# # ===============================================================================
# # FLOWCHART ELEMENTS
# # ===============================================================================

# def _process_box(x: int, y: int, w: int, h: int, color: str, num: str,
#                  title: str, subtitle: str, D: FlowDims,
#                  input_col: str = None, input_name: str = None) -> str:
#     """Process step box with number badge."""
#     hdr_h = 24
    
#     input_svg = ''
#     if input_col:
#         input_svg = f'''
# <rect x="-60" y="{h//2-12}" width="52" height="24" rx="4" fill="{color}10" stroke="{color}" stroke-dasharray="3,2"/>
# <text x="-34" y="{h//2-1}" fill="{color}" font-size="{D.font_label}" text-anchor="middle" font-weight="600">Col {input_col}</text>
# <text x="-34" y="{h//2+10}" fill="#64748b" font-size="{D.font_small}" text-anchor="middle">{input_name}</text>
# <line x1="-8" y1="{h//2}" x2="0" y2="{h//2}" stroke="{color}" stroke-dasharray="2,2"/>
# '''
    
#     return f'''<g transform="translate({x},{y})">
# {input_svg}
# <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="{w}" height="{hdr_h}" rx="8" fill="{color}"/>
# <rect y="{hdr_h-8}" width="{w}" height="8" fill="{color}"/>
# <circle cx="16" cy="{hdr_h//2}" r="10" fill="white"/>
# <text x="16" y="{hdr_h//2+4}" fill="{color}" font-size="{D.font_title}" text-anchor="middle" font-weight="700">{num}</text>
# <text x="{w//2+10}" y="{hdr_h//2+4}" fill="white" font-size="{D.font_title}" text-anchor="middle" font-weight="600">{title}</text>
# <text x="{w//2}" y="{h-12}" fill="#475569" font-size="{D.font_body}" text-anchor="middle">{subtitle}</text>
# </g>'''


# def _diamond(cx: int, cy: int, r: int, text: str, D: FlowDims) -> str:
#     """Decision diamond."""
#     inner = int(r * 0.71)
#     return f'''<g transform="translate({cx},{cy})">
# <g transform="rotate(45)">
# <rect x="{-inner-4}" y="{-inner-4}" width="{(inner+4)*2}" height="{(inner+4)*2}" rx="4" fill="{AMBER}20"/>
# <rect x="{-inner}" y="{-inner}" width="{inner*2}" height="{inner*2}" rx="4" fill="#fef3c7" stroke="{AMBER}" stroke-width="2"/>
# </g>
# <text y="5" fill="#92400e" font-size="{D.font_body}" text-anchor="middle" font-weight="700">{text}</text>
# </g>'''


# def _outcome_pill(x: int, y: int, w: int, h: int, color: str,
#                   text: str, subtext: str, selected: bool, D: FlowDims) -> str:
#     """Branch outcome pill - colored if selected, gray if not."""
#     fill = color if selected else UNSELECTED
#     text_color = "white" if selected else "#64748b"
#     opacity = "1" if selected else "0.6"
    
#     check = f'<text x="{w-10}" y="{h//2+4}" fill="white" font-size="10">OK</text>' if selected else ''
    
#     sub = f'<text x="{w//2}" y="{h//2+12}" fill="{text_color}" font-size="{D.font_small}" text-anchor="middle" opacity="0.85">{subtext}</text>' if subtext else ''
#     ty = h//2 + 4 if not subtext else h//2 - 2
    
#     return f'''<g transform="translate({x},{y})" opacity="{opacity}">
# <rect width="{w}" height="{h}" rx="{h//2}" fill="{fill}{'18' if not selected else ''}" stroke="{fill}" stroke-width="{'2' if selected else '1'}"/>
# <text x="{w//2}" y="{ty}" fill="{text_color}" font-size="{D.font_label}" text-anchor="middle" font-weight="600">{text}</text>
# {sub}
# {check}
# </g>'''


# def _exit_pill(x: int, y: int, w: int, h: int, label: str, D: FlowDims) -> str:
#     """Exit/failure pill."""
#     return f'''<g transform="translate({x},{y})" opacity="0.7">
# <rect width="{w}" height="{h}" rx="{h//2}" fill="{RED}20" stroke="{RED}" stroke-width="1.5"/>
# <text x="{w//2}" y="{h//2-3}" fill="{RED}" font-size="{D.font_label}" text-anchor="middle" font-weight="700">EXIT</text>
# <text x="{w//2}" y="{h//2+10}" fill="{RED}" font-size="{D.font_small}" text-anchor="middle">{label}</text>
# </g>'''


# def _loop_header(x: int, y: int, w: int, color: str, title: str, 
#                  condition: str, D: FlowDims) -> str:
#     """Loop header bar."""
#     return f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{D.loop_header_h}" rx="6" fill="{color}"/>
# <text x="12" y="{D.loop_header_h//2+4}" fill="white" font-size="{D.font_body}" font-weight="700">{title}</text>
# <rect x="{len(title)*8+20}" y="4" width="{len(condition)*6+16}" height="{D.loop_header_h-8}" rx="4" fill="white" opacity="0.2"/>
# <text x="{len(title)*8+28}" y="{D.loop_header_h//2+4}" fill="white" font-size="{D.font_label}">{condition}</text>
# </g>'''


# def _loop_increment(x: int, y: int, w: int, color: str, text: str, D: FlowDims) -> str:
#     """Loop increment box."""
#     h = 22
#     return f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="{h//2}" fill="{color}15" stroke="{color}"/>
# <text x="{w//2}" y="{h//2+4}" fill="{color}" font-size="{D.font_label}" text-anchor="middle">↺ {text}</text>
# </g>'''


# # ===============================================================================
# # ARROW HELPERS
# # ===============================================================================

# def _arrow_down(layers: Layers, x: int, y1: int, y2: int, color: str, selected: bool = True):
#     """Vertical arrow down."""
#     opacity = "1" if selected else "0.4"
#     add_dot(layers, x, y1, color if selected else UNSELECTED)
#     layers.add_conn(f'''
# <g opacity="{opacity}">
# {line_v(x, y1 + CONN_R, y2 - ARROW_H, color if selected else UNSELECTED)}
# {arrow_down(x, y2, color if selected else UNSELECTED)}
# </g>
# ''', selected)


# def _arrow_right(layers: Layers, x1: int, y: int, x2: int, color: str, selected: bool = True):
#     """Horizontal arrow right."""
#     opacity = "1" if selected else "0.4"
#     add_dot(layers, x1, y, color if selected else UNSELECTED)
#     layers.add_conn(f'''
# <g opacity="{opacity}">
# {line_h(x1 + CONN_R, y, x2 - ARROW_H, color if selected else UNSELECTED)}
# {arrow_right(x2, y, color if selected else UNSELECTED)}
# </g>
# ''', selected)


# def _branch_down_label(x: int, y: int, text: str, color: str, D: FlowDims) -> str:
#     """YES/NO label on vertical branch."""
#     return f'<text x="{x+6}" y="{y}" fill="{color}" font-size="{D.font_label}" font-weight="600">{text}</text>'


# def _branch_right_label(x: int, y: int, text: str, color: str, D: FlowDims) -> str:
#     """YES/NO label on horizontal branch."""
#     return f'<text x="{x}" y="{y-6}" fill="{color}" font-size="{D.font_label}" font-weight="600">{text}</text>'


# # ===============================================================================
# # MAIN RENDERER
# # ===============================================================================

# def _render_flowchart(D: FlowDims, data: Dict[str, Any]) -> str:
#     """
#     Render proper flowchart with diamond decisions and branch paths.
#     """
#     layers = Layers()
    
#     # Extract data
#     init_a = data.get('init_a', data.get('a', 2.0))
#     init_2c = data.get('init_2c', data.get('2c', 15.0))
#     wt = data.get('wt', 31.75)
#     paris = data.get('paris', {'m1': 4.30, 'm2': 3.00, 'dk_th': 57})
#     m1, m2, dk_th = paris.get('m1', 4.30), paris.get('m2', 3.00), paris.get('dk_th', 57)
#     kr = data.get('final_kr', 0.65)
#     lr = data.get('final_lr', 0.72)
#     life_color = data.get('life_color', GREEN)
#     n_bins = data.get('n_bins', 87)
#     crack_location = data.get('crack_location', 'EXTERNAL')
    
#     # Determine selected branches
#     is_fad_safe = kr < 0.95 if kr else True
#     a_over_B = init_a / wt
#     a_over_c = init_a / (init_2c / 2) if init_2c > 0 else 0.5
#     is_geom_ok = a_over_B < 1.0 and a_over_c <= 1.0
#     is_embedded = crack_location == 'EMBEDDED'
#     paris_regime = 'stage1'  # Default
    
#     # Layout
#     CENTER_X = TOTAL_WIDTH // 2
#     MAIN_X = 180  # Main flow column
    
#     y = 0
    
#     # ===========================================================================
#     # HEADER
#     # ===========================================================================
#     header = f'''
# <text x="{CENTER_X}" y="24" fill="{PURPLE}" font-size="{D.font_title + 5}" font-weight="700" text-anchor="middle">🔄 MAIN CALCULATION LOOP</text>
# <text x="{CENTER_X}" y="46" fill="#94a3b8" font-size="{D.font_body}" text-anchor="middle">Cycle-by-cycle crack growth: Year × Increment × Bin</text>
# '''
#     y = 65
    
#     # ===========================================================================
#     # INITIALIZE
#     # ===========================================================================
#     init_w, init_h = 160, 45
#     init_x = MAIN_X
    
#     layers.add_elem(f'''<g transform="translate({init_x},{y})">
# <rect width="{init_w}" height="{init_h}" rx="{init_h//2}" fill="{GREEN}12" stroke="{GREEN}" stroke-width="2"/>
# <text x="{init_w//2}" y="18" fill="{GREEN}" font-size="{D.font_title}" text-anchor="middle" font-weight="700">INITIALIZE</text>
# <text x="{init_w//2}" y="34" fill="#64748b" font-size="{D.font_body}" text-anchor="middle">a₀={init_a:.2f}, 2c₀={init_2c:.1f}</text>
# </g>''')
    
#     # Input label
#     layers.add_elem(f'''
# <rect x="{init_x - 68}" y="{y + 8}" width="55" height="28" rx="4" fill="{GREEN}10" stroke="{GREEN}" stroke-dasharray="3,2"/>
# <text x="{init_x - 40}" y="{y + 19}" fill="{GREEN}" font-size="{D.font_label}" text-anchor="middle" font-weight="600">Col ③</text>
# <text x="{init_x - 40}" y="{y + 31}" fill="#64748b" font-size="{D.font_small}" text-anchor="middle">Crack</text>
# <line x1="{init_x - 13}" y1="{y + init_h//2}" x2="{init_x}" y2="{y + init_h//2}" stroke="{GREEN}" stroke-dasharray="2,2"/>
# ''')
    
#     y += init_h + D.v_gap
    
#     # ===========================================================================
#     # YEAR LOOP HEADER
#     # ===========================================================================
#     year_loop_y = y
#     year_loop_w = TOTAL_WIDTH - 100
#     layers.add_elem(_loop_header(50, y, year_loop_w, PURPLE, "YEAR LOOP", "year < 60", D))
    
#     _arrow_down(layers, init_x + init_w//2, y - D.v_gap + init_h, y, GREEN)
    
#     y += D.loop_header_h + D.v_gap
    
#     # ===========================================================================
#     # INCREMENT LOOP HEADER
#     # ===========================================================================
#     inc_loop_y = y
#     inc_loop_w = year_loop_w - 40
#     layers.add_elem(_loop_header(70, y, inc_loop_w, BLUE, "INCREMENT LOOP", "i < 100", D))
#     y += D.loop_header_h + D.v_gap
    
#     # ===========================================================================
#     # BIN LOOP HEADER
#     # ===========================================================================
#     bin_loop_y = y
#     bin_loop_w = inc_loop_w - 40
#     layers.add_elem(_loop_header(90, y, bin_loop_w, CYAN, "BIN LOOP", f"j < {n_bins}", D))
#     y += D.loop_header_h + D.v_gap
    
#     # ===========================================================================
#     # STEP 1: GET HISTOGRAM
#     # ===========================================================================
#     s1_x = MAIN_X
#     s1_y = y
    
#     layers.add_elem(_process_box(s1_x, s1_y, D.box_w, D.box_h, AMBER, "1",
#                                   "Get Histogram", "σ, N <- bin[j]", D, "⑥", "Histo"))
    
#     y += D.box_h + D.v_gap
#     _arrow_down(layers, s1_x + D.box_w//2, s1_y + D.box_h, y, AMBER)
    
#     # ===========================================================================
#     # STEP 2: FAD CHECK with Diamond Branch
#     # ===========================================================================
#     s2_x = MAIN_X
#     s2_y = y
    
#     layers.add_elem(_process_box(s2_x, s2_y, D.box_w, D.box_h, GREEN, "2",
#                                   "FAD Check", "Kr, Lr (Pm₀=444)", D, "①", "Weld"))
    
#     # Warning
#     layers.add_elem(f'''
# <rect x="{s2_x + D.box_w + 10}" y="{s2_y + 10}" width="120" height="35" rx="4" fill="#fef3c7" stroke="#f59e0b"/>
# <text x="{s2_x + D.box_w + 70}" y="{s2_y + 24}" fill="#92400e" font-size="{D.font_small}" text-anchor="middle" font-weight="600">! STATIC LOAD</text>
# <text x="{s2_x + D.box_w + 70}" y="{s2_y + 38}" fill="#92400e" font-size="{D.font_small}" text-anchor="middle">Pm₀=444 MPa</text>
# ''')
    
#     y += D.box_h + D.v_gap
    
#     # Diamond: Safe?
#     fad_dia_x = s2_x + D.box_w//2
#     fad_dia_y = y + D.diamond_r
#     layers.add_elem(_diamond(fad_dia_x, fad_dia_y, D.diamond_r, "Safe?", D))
#     _arrow_down(layers, fad_dia_x, s2_y + D.box_h, fad_dia_y - D.diamond_r, GREEN)
    
#     # YES branch (down) - selected
#     yes_pill_y = fad_dia_y + D.diamond_r + D.v_gap
#     layers.add_elem(_outcome_pill(fad_dia_x - D.pill_w//2, yes_pill_y, D.pill_w, D.pill_h,
#                                    GREEN, "YES", "Continue", is_fad_safe, D))
#     _arrow_down(layers, fad_dia_x, fad_dia_y + D.diamond_r, yes_pill_y, GREEN, is_fad_safe)
#     layers.add_label(_branch_down_label(fad_dia_x, fad_dia_y + D.diamond_r + 12, "YES", GREEN, D))
    
#     # NO branch (right) - exit
#     no_x = fad_dia_x + D.branch_offset
#     layers.add_elem(_exit_pill(no_x, fad_dia_y - D.pill_h//2, D.pill_w, D.pill_h, "FAD", D))
#     _arrow_right(layers, fad_dia_x + D.diamond_r, fad_dia_y, no_x, RED, not is_fad_safe)
#     layers.add_label(_branch_right_label(fad_dia_x + D.diamond_r + 10, fad_dia_y, "NO", RED, D))
    
#     y = yes_pill_y + D.pill_h + D.v_gap
    
#     # ===========================================================================
#     # STEP 3: GEOMETRY CHECK with Diamond Branch
#     # ===========================================================================
#     s3_x = MAIN_X
#     s3_y = y
    
#     layers.add_elem(_process_box(s3_x, s3_y, D.box_w, D.box_h, ORANGE, "3",
#                                   "Geometry Check", f"a<B={wt:.0f}, a/c≤1", D, "④", "Geom"))
    
#     _arrow_down(layers, s3_x + D.box_w//2, yes_pill_y + D.pill_h, s3_y, GREEN, is_fad_safe)
    
#     y += D.box_h + D.v_gap
    
#     # Diamond: OK?
#     geom_dia_x = s3_x + D.box_w//2
#     geom_dia_y = y + D.diamond_r
#     layers.add_elem(_diamond(geom_dia_x, geom_dia_y, D.diamond_r, "OK?", D))
#     _arrow_down(layers, geom_dia_x, s3_y + D.box_h, geom_dia_y - D.diamond_r, ORANGE)
    
#     # YES branch (down)
#     geom_yes_y = geom_dia_y + D.diamond_r + D.v_gap
#     layers.add_elem(_outcome_pill(geom_dia_x - D.pill_w//2, geom_yes_y, D.pill_w, D.pill_h,
#                                    GREEN, "YES", "Continue", is_geom_ok, D))
#     _arrow_down(layers, geom_dia_x, geom_dia_y + D.diamond_r, geom_yes_y, GREEN, is_geom_ok)
#     layers.add_label(_branch_down_label(geom_dia_x, geom_dia_y + D.diamond_r + 12, "YES", GREEN, D))
    
#     # NO branches (right) - multiple failure modes
#     fail1_x = geom_dia_x + D.branch_offset
#     fail2_x = fail1_x + D.pill_w + 15
    
#     layers.add_elem(_exit_pill(fail1_x, geom_dia_y - D.pill_h - 5, D.pill_w, D.pill_h, "a≥B", D))
#     layers.add_elem(_exit_pill(fail2_x, geom_dia_y - D.pill_h - 5, D.pill_w, D.pill_h, "a/c>1", D))
    
#     _arrow_right(layers, geom_dia_x + D.diamond_r, geom_dia_y, fail1_x, RED, not is_geom_ok)
#     layers.add_label(_branch_right_label(geom_dia_x + D.diamond_r + 10, geom_dia_y, "NO", RED, D))
    
#     # Connect fail boxes
#     layers.add_conn(f'{line_h(fail1_x + D.pill_w, geom_dia_y, fail2_x, RED)}', False)
    
#     y = geom_yes_y + D.pill_h + D.v_gap
    
#     # ===========================================================================
#     # STEP 4: CALCULATE K
#     # ===========================================================================
#     s4_x = MAIN_X
#     s4_y = y
    
#     layers.add_elem(_process_box(s4_x, s4_y, D.box_w, D.box_h, PURPLE, "4",
#                                   "Calculate K", "K₉₀, K₀ = f(σ,a,c)", D, "②", "Loc"))
    
#     _arrow_down(layers, s4_x + D.box_w//2, geom_yes_y + D.pill_h, s4_y, GREEN, is_geom_ok)
    
#     # Output boxes for K90, K0
#     layers.add_elem(f'''
# <rect x="{s4_x + D.box_w + 15}" y="{s4_y + 5}" width="60" height="22" rx="4" fill="{PURPLE}15" stroke="{PURPLE}"/>
# <text x="{s4_x + D.box_w + 45}" y="{s4_y + 20}" fill="{PURPLE}" font-size="{D.font_label}" text-anchor="middle">K₉₀</text>
# <rect x="{s4_x + D.box_w + 15}" y="{s4_y + 30}" width="60" height="22" rx="4" fill="{PURPLE}15" stroke="{PURPLE}"/>
# <text x="{s4_x + D.box_w + 45}" y="{s4_y + 45}" fill="{PURPLE}" font-size="{D.font_label}" text-anchor="middle">K₀</text>
# ''')
    
#     y += D.box_h + D.v_gap
    
#     # ===========================================================================
#     # STEP 5: PARIS LAW with THREE-WAY Diamond
#     # ===========================================================================
#     s5_x = MAIN_X
#     s5_y = y
    
#     layers.add_elem(_process_box(s5_x, s5_y, D.box_w, D.box_h, AMBER, "5",
#                                   "Paris Law", "da/dN = f(ΔK)", D, "⑤", "Env"))
    
#     _arrow_down(layers, s5_x + D.box_w//2, s4_y + D.box_h, s5_y, PURPLE)
    
#     # ΔK label on arrow
#     layers.add_elem(f'''
# <rect x="{s5_x + D.box_w//2 + 8}" y="{s4_y + D.box_h + 5}" width="30" height="18" rx="4" fill="{PURPLE}15" stroke="{PURPLE}"/>
# <text x="{s5_x + D.box_w//2 + 23}" y="{s4_y + D.box_h + 17}" fill="{PURPLE}" font-size="{D.font_small}" text-anchor="middle">ΔK</text>
# ''')
    
#     y += D.box_h + D.v_gap
    
#     # Diamond: ΔK threshold check
#     paris_dia_x = s5_x + D.box_w//2
#     paris_dia_y = y + D.diamond_r
#     layers.add_elem(_diamond(paris_dia_x, paris_dia_y, D.diamond_r, "ΔK?", D))
#     _arrow_down(layers, paris_dia_x, s5_y + D.box_h, paris_dia_y - D.diamond_r, AMBER)
    
#     # Three branches for Paris law
#     # Left: < threshold (no growth)
#     left_x = paris_dia_x - D.branch_offset
#     layers.add_elem(_outcome_pill(left_x - D.pill_w//2, paris_dia_y + D.diamond_r + D.v_gap, 
#                                    D.pill_w, D.pill_h, GRAY, "< ΔKth", "da/dN=0", 
#                                    paris_regime == 'threshold', D))
#     add_dot(layers, paris_dia_x - D.diamond_r, paris_dia_y, GRAY if paris_regime != 'threshold' else AMBER)
#     layers.add_conn(f'''
# <path d="M{paris_dia_x - D.diamond_r - CONN_R} {paris_dia_y}
#          L{left_x} {paris_dia_y}
#          L{left_x} {paris_dia_y + D.diamond_r + D.v_gap - ARROW_H}"
#       fill="none" stroke="{GRAY if paris_regime != 'threshold' else AMBER}" stroke-width="1.5" opacity="{'0.4' if paris_regime != 'threshold' else '1'}"/>
# {arrow_down(left_x, paris_dia_y + D.diamond_r + D.v_gap, GRAY if paris_regime != 'threshold' else AMBER)}
# ''', paris_regime == 'threshold')
    
#     # Center: Stage 1
#     layers.add_elem(_outcome_pill(paris_dia_x - D.pill_w//2, paris_dia_y + D.diamond_r + D.v_gap,
#                                    D.pill_w, D.pill_h, AMBER, "Stage 1", f"C₁·ΔK^{m1:.1f}",
#                                    paris_regime == 'stage1', D))
#     _arrow_down(layers, paris_dia_x, paris_dia_y + D.diamond_r, 
#                 paris_dia_y + D.diamond_r + D.v_gap, AMBER, paris_regime == 'stage1')
    
#     # Right: Stage 2
#     right_x = paris_dia_x + D.branch_offset
#     layers.add_elem(_outcome_pill(right_x - D.pill_w//2, paris_dia_y + D.diamond_r + D.v_gap,
#                                    D.pill_w, D.pill_h, ORANGE, "Stage 2", f"C₂·ΔK^{m2:.1f}",
#                                    paris_regime == 'stage2', D))
#     add_dot(layers, paris_dia_x + D.diamond_r, paris_dia_y, ORANGE if paris_regime == 'stage2' else GRAY)
#     layers.add_conn(f'''
# <path d="M{paris_dia_x + D.diamond_r + CONN_R} {paris_dia_y}
#          L{right_x} {paris_dia_y}
#          L{right_x} {paris_dia_y + D.diamond_r + D.v_gap - ARROW_H}"
#       fill="none" stroke="{ORANGE if paris_regime == 'stage2' else GRAY}" stroke-width="1.5" opacity="{'1' if paris_regime == 'stage2' else '0.4'}"/>
# {arrow_down(right_x, paris_dia_y + D.diamond_r + D.v_gap, ORANGE if paris_regime == 'stage2' else GRAY)}
# ''', paris_regime == 'stage2')
    
#     y = paris_dia_y + D.diamond_r + D.v_gap + D.pill_h + D.v_gap
    
#     # Merge arrow from Paris branches
#     merge_y = y
#     layers.add_elem(f'''
# <path d="M{left_x} {paris_dia_y + D.diamond_r + D.v_gap + D.pill_h}
#          L{left_x} {merge_y - 10}
#          Q{left_x} {merge_y} {paris_dia_x - 30} {merge_y}"
#       fill="none" stroke="{GRAY}" stroke-width="1" stroke-dasharray="3,2" opacity="0.5"/>
# <path d="M{right_x} {paris_dia_y + D.diamond_r + D.v_gap + D.pill_h}
#          L{right_x} {merge_y - 10}
#          Q{right_x} {merge_y} {paris_dia_x + 30} {merge_y}"
#       fill="none" stroke="{GRAY}" stroke-width="1" stroke-dasharray="3,2" opacity="0.5"/>
# ''')
    
#     # ===========================================================================
#     # STEP 6: GROW CRACK with Diamond Branch
#     # ===========================================================================
#     s6_x = MAIN_X
#     s6_y = y + 15
    
#     layers.add_elem(_process_box(s6_x, s6_y, D.box_w, D.box_h, CYAN, "6",
#                                   "Grow Crack", "a += Δa, c += Δc", D))
    
#     _arrow_down(layers, paris_dia_x, paris_dia_y + D.diamond_r + D.v_gap + D.pill_h, s6_y, AMBER, paris_regime == 'stage1')
    
#     y += D.box_h + 15 + D.v_gap
    
#     # Diamond: Crack type?
#     grow_dia_x = s6_x + D.box_w//2
#     grow_dia_y = y + D.diamond_r
#     layers.add_elem(_diamond(grow_dia_x, grow_dia_y, D.diamond_r, "Type?", D))
#     _arrow_down(layers, grow_dia_x, s6_y + D.box_h, grow_dia_y - D.diamond_r, CYAN)
    
#     # Left: EMBEDDED (2× growth)
#     emb_x = grow_dia_x - D.branch_offset + 20
#     layers.add_elem(_outcome_pill(emb_x - D.pill_w//2, grow_dia_y + D.diamond_r + D.v_gap,
#                                    D.pill_w, D.pill_h, CYAN, "EMBEDDED", "2×, p↓",
#                                    is_embedded, D))
#     add_dot(layers, grow_dia_x - D.diamond_r, grow_dia_y, CYAN if is_embedded else GRAY)
#     layers.add_conn(f'''
# <path d="M{grow_dia_x - D.diamond_r - CONN_R} {grow_dia_y}
#          L{emb_x} {grow_dia_y}
#          L{emb_x} {grow_dia_y + D.diamond_r + D.v_gap - ARROW_H}"
#       fill="none" stroke="{CYAN if is_embedded else GRAY}" stroke-width="1.5" opacity="{'1' if is_embedded else '0.4'}"/>
# {arrow_down(emb_x, grow_dia_y + D.diamond_r + D.v_gap, CYAN if is_embedded else GRAY)}
# ''', is_embedded)
    
#     # Right: SURFACE (1× growth)
#     surf_x = grow_dia_x + D.branch_offset - 20
#     layers.add_elem(_outcome_pill(surf_x - D.pill_w//2, grow_dia_y + D.diamond_r + D.v_gap,
#                                    D.pill_w, D.pill_h, BLUE, "SURFACE", "1×",
#                                    not is_embedded, D))
#     add_dot(layers, grow_dia_x + D.diamond_r, grow_dia_y, BLUE if not is_embedded else GRAY)
#     layers.add_conn(f'''
# <path d="M{grow_dia_x + D.diamond_r + CONN_R} {grow_dia_y}
#          L{surf_x} {grow_dia_y}
#          L{surf_x} {grow_dia_y + D.diamond_r + D.v_gap - ARROW_H}"
#       fill="none" stroke="{BLUE if not is_embedded else GRAY}" stroke-width="1.5" opacity="{'1' if not is_embedded else '0.4'}"/>
# {arrow_down(surf_x, grow_dia_y + D.diamond_r + D.v_gap, BLUE if not is_embedded else GRAY)}
# ''', not is_embedded)
    
#     y = grow_dia_y + D.diamond_r + D.v_gap + D.pill_h + D.v_gap
#     bin_loop_end = y
    
#     # ===========================================================================
#     # LOOP INCREMENTS
#     # ===========================================================================
    
#     # Bin loop increment
#     layers.add_elem(_loop_increment(90, y, bin_loop_w, CYAN, "j++ next bin", D))
#     y += 30
#     inc_loop_end = y
    
#     # Increment loop increment  
#     layers.add_elem(_loop_increment(70, y, inc_loop_w, BLUE, "i++ next increment", D))
#     y += 30
    
#     # Year loop safety + increment
#     layers.add_elem(f'''
# <rect x="50" y="{y}" width="{year_loop_w}" height="28" rx="6" fill="{PURPLE}10" stroke="{PURPLE}" stroke-dasharray="4,2"/>
# <text x="65" y="{y+18}" fill="{PURPLE}" font-size="{D.font_body}">Safety: loops×blocks &lt; 5000</text>
# ''')
#     y += 35
    
#     layers.add_elem(_loop_increment(50, y, year_loop_w, PURPLE, "year++ next year", D))
#     y += 35
#     year_loop_end = y
    
#     # ===========================================================================
#     # LOOP CONTAINERS (background)
#     # ===========================================================================
    
#     layers.elements.insert(0, f'''
# <rect x="85" y="{bin_loop_y-5}" width="{bin_loop_w+10}" height="{bin_loop_end - bin_loop_y + 15}"
#       rx="10" fill="{CYAN}03" stroke="{CYAN}" stroke-width="1.5" stroke-dasharray="6,3"/>
# ''')
    
#     layers.elements.insert(0, f'''
# <rect x="65" y="{inc_loop_y-5}" width="{inc_loop_w+10}" height="{inc_loop_end - inc_loop_y + 15}"
#       rx="12" fill="{BLUE}03" stroke="{BLUE}" stroke-width="1.5" stroke-dasharray="6,3"/>
# ''')
    
#     layers.elements.insert(0, f'''
# <rect x="45" y="{year_loop_y-5}" width="{year_loop_w+10}" height="{year_loop_end - year_loop_y + 15}"
#       rx="14" fill="{PURPLE}03" stroke="{PURPLE}" stroke-width="1.5" stroke-dasharray="6,3"/>
# ''')
    
#     # ===========================================================================
#     # RESULTS
#     # ===========================================================================
#     results_y = y + 20
#     results_w = 180
#     results_h = 55
    
#     kr_str = f'{kr:.3f}' if kr else '-'
#     lr_str = f'{lr:.3f}' if lr else '-'
    
#     layers.add_elem(f'''<g transform="translate({CENTER_X - results_w//2},{results_y})">
# <rect width="{results_w}" height="{results_h}" rx="{results_h//2}" fill="{life_color}12" stroke="{life_color}" stroke-width="2"/>
# <text x="{results_w//2}" y="22" fill="{life_color}" font-size="{D.font_title+1}" text-anchor="middle" font-weight="700">RESULTS</text>
# <text x="{results_w//2}" y="42" fill="#64748b" font-size="{D.font_body}" text-anchor="middle">Kr={kr_str}, Lr={lr_str}</text>
# </g>''')
    
#     # Arrow to results
#     _arrow_down(layers, CENTER_X, year_loop_end, results_y, life_color)
    
#     return header + layers.render()


# # ===============================================================================
# # ENTRY POINT
# # ===============================================================================

# def main_loop_section(data: Dict[str, Any]) -> str:
#     """Generate main loop section with both zoom levels."""
    
#     z0 = _render_flowchart(Z0, data)
#     z1 = _render_flowchart(Z1, data)
    
#     return f'''
# <g class="main-loop-section" transform="translate(30, {SECTION_MAIN_LOOP_Y})">
#     <g class="zoom-1-only">{z0}</g>
#     <g class="zoom-2">{z1}</g>
# </g>
# '''



















# """
# Main Loop Section - Ladder Flowchart Using Library Functions

# Uses input_helpers.py patterns:
# - split_n_to_positions / merge_n_from_positions
# - render_diamond, render_pill, render_box
# - conn_arrow, add_dot
# - corner patterns from flow.py
# """

# from typing import Dict, Any, List, Tuple
# from dataclasses import dataclass
# from .layout import (
#     SECTION_MAIN_LOOP_Y, INPUT_COL_SPACING,
#     GAP, CORNER_R, CONN_R, ARROW_H, PAD,
# )
# from .flow import (
#     BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY, ORANGE, UNSELECTED,
#     Layers, line_v, line_h, arrow_down, arrow_right, arrow_left,
#     corner_dr, corner_dl, corner_rd, corner_ld,
# )
# from .input_helpers import (
#     add_dot, conn_arrow,
#     render_diamond, render_pill, render_pill_sm,
#     split_n_to_positions, merge_n_from_positions,
# )


# # ===============================================================================
# # LAYOUT CONSTANTS
# # ===============================================================================

# TOTAL_WIDTH = 6 * INPUT_COL_SPACING  # Match input columns


# @dataclass
# class LadderDims:
#     """Dimensions for ladder flowchart."""
#     # Process boxes
#     box_w: int
#     box_h: int
    
#     # Pills (branch outcomes)
#     pill_w: int
#     pill_h: int
#     pill_w_sm: int
#     pill_h_sm: int
    
#     # Diamond
#     diamond_r: int
    
#     # Spacing
#     step_offset: int     # Diagonal offset per step
#     v_gap: int           # Vertical gap
#     branch_spread: int   # Distance to branch pills
    
#     # Loop
#     loop_pad: int
#     loop_hdr_h: int
    
#     # Fonts
#     f_title: int
#     f_body: int
#     f_label: int
#     f_small: int


# Z0 = LadderDims(
#     box_w=170, box_h=50,
#     pill_w=80, pill_h=36, pill_w_sm=65, pill_h_sm=26,
#     diamond_r=24,
#     step_offset=70, v_gap=16, branch_spread=100,
#     loop_pad=12, loop_hdr_h=24,
#     f_title=10, f_body=8, f_label=7, f_small=6
# )

# Z1 = LadderDims(
#     box_w=210, box_h=65,
#     pill_w=100, pill_h=45, pill_w_sm=80, pill_h_sm=32,
#     diamond_r=30,
#     step_offset=90, v_gap=22, branch_spread=130,
#     loop_pad=16, loop_hdr_h=30,
#     f_title=11, f_body=9, f_label=8, f_small=7
# )


# # ===============================================================================
# # ELEMENT RENDERERS (using library style)
# # ===============================================================================

# def _step_box(x: int, y: int, w: int, h: int, color: str, num: str,
#               title: str, subtitle: str, D: LadderDims,
#               input_col: str = None, input_name: str = None) -> str:
#     """Process step box with number badge, centered on x."""
#     bx = x - w // 2
#     hdr = 24
    
#     # Input source label
#     input_svg = ''
#     if input_col:
#         input_svg = f'''
# <rect x="{bx - 58}" y="{y + h//2 - 14}" width="50" height="28" rx="4" fill="{color}10" stroke="{color}" stroke-dasharray="3,2"/>
# <text x="{bx - 33}" y="{y + h//2 - 2}" fill="{color}" font-size="{D.f_label}" text-anchor="middle" font-weight="600">Col {input_col}</text>
# <text x="{bx - 33}" y="{y + h//2 + 10}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">{input_name}</text>
# <line x1="{bx - 8}" y1="{y + h//2}" x2="{bx}" y2="{y + h//2}" stroke="{color}" stroke-dasharray="2,2"/>
# '''
    
#     return f'''{input_svg}
# <g transform="translate({bx},{y})">
# <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="{w}" height="{hdr}" rx="8" fill="{color}"/>
# <rect y="{hdr-8}" width="{w}" height="8" fill="{color}"/>
# <circle cx="16" cy="{hdr//2}" r="9" fill="white"/>
# <text x="16" y="{hdr//2+4}" fill="{color}" font-size="{D.f_title}" text-anchor="middle" font-weight="700">{num}</text>
# <text x="{w//2+10}" y="{hdr//2+4}" fill="white" font-size="{D.f_body+1}" text-anchor="middle" font-weight="600">{title}</text>
# <text x="{w//2}" y="{hdr + (h-hdr)//2 + 4}" fill="#475569" font-size="{D.f_body}" text-anchor="middle">{subtitle}</text>
# </g>'''


# def _diamond(cx: int, cy: int, r: int, text: str, D: LadderDims) -> str:
#     """Decision diamond centered at cx, cy."""
#     inner = int(r * 0.71)
#     return f'''<g transform="translate({cx},{cy})">
# <g transform="rotate(45)">
# <rect x="{-inner-3}" y="{-inner-3}" width="{(inner+3)*2}" height="{(inner+3)*2}" rx="4" fill="{AMBER}15"/>
# <rect x="{-inner}" y="{-inner}" width="{inner*2}" height="{inner*2}" rx="4" fill="#fef3c7" stroke="{AMBER}" stroke-width="2"/>
# </g>
# <text y="4" fill="#92400e" font-size="{D.f_body}" text-anchor="middle" font-weight="700">{text}</text>
# </g>'''


# def _outcome_pill(x: int, y: int, w: int, h: int, color: str,
#                   text: str, subtext: str, selected: bool, D: LadderDims) -> str:
#     """Branch outcome pill, centered on x."""
#     bx = x - w // 2
#     fill = f'{color}15' if selected else '#f8fafc'
#     stroke = color if selected else '#e2e8f0'
#     tc = color if selected else '#94a3b8'
#     sw = '2' if selected else '1'
#     opacity = '1' if selected else '0.5'
    
#     check = f'<circle cx="{w-10}" cy="10" r="5" fill="{color}"/><text x="{w-10}" y="13" fill="white" font-size="6" text-anchor="middle">OK</text>' if selected else ''
    
#     sub = f'<text x="{w//2}" y="{h//2+11}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle" opacity="0.8">{subtext}</text>' if subtext else ''
#     ty = h//2 + 4 if not subtext else h//2 - 2
    
#     return f'''<g transform="translate({bx},{y})" opacity="{opacity}">
# <rect width="{w}" height="{h}" rx="{h//2}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
# <text x="{w//2}" y="{ty}" fill="{tc}" font-size="{D.f_label}" text-anchor="middle" font-weight="600">{text}</text>
# {sub}{check}
# </g>'''


# def _exit_pill(x: int, y: int, w: int, h: int, label: str, D: LadderDims) -> str:
#     """Exit/failure pill, centered on x."""
#     bx = x - w // 2
#     return f'''<g transform="translate({bx},{y})" opacity="0.6">
# <rect width="{w}" height="{h}" rx="{h//2}" fill="{RED}15" stroke="{RED}" stroke-width="1.5"/>
# <text x="{w//2}" y="{h//2-3}" fill="{RED}" font-size="{D.f_label}" text-anchor="middle" font-weight="700">EXIT</text>
# <text x="{w//2}" y="{h//2+9}" fill="{RED}" font-size="{D.f_small}" text-anchor="middle">{label}</text>
# </g>'''


# def _loop_header(x: int, y: int, w: int, color: str, title: str, 
#                  condition: str, D: LadderDims) -> str:
#     """Loop header bar."""
#     return f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{D.loop_hdr_h}" rx="5" fill="{color}"/>
# <text x="10" y="{D.loop_hdr_h//2+4}" fill="white" font-size="{D.f_body}" font-weight="700">{title}</text>
# <rect x="{len(title)*7+18}" y="4" width="{len(condition)*5+12}" height="{D.loop_hdr_h-8}" rx="3" fill="white" opacity="0.2"/>
# <text x="{len(title)*7+24}" y="{D.loop_hdr_h//2+3}" fill="white" font-size="{D.f_label}">{condition}</text>
# </g>'''


# def _loop_footer(x: int, y: int, w: int, color: str, text: str, D: LadderDims) -> str:
#     """Loop increment footer."""
#     h = 20
#     return f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="{h//2}" fill="{color}12" stroke="{color}" stroke-dasharray="4,2"/>
# <text x="{w//2}" y="{h//2+4}" fill="{color}" font-size="{D.f_label}" text-anchor="middle">↺ {text}</text>
# </g>'''


# # ===============================================================================
# # ARROW HELPERS (using library patterns)
# # ===============================================================================

# def _arrow_v(layers: Layers, x: int, y1: int, y2: int, color: str, selected: bool = True):
#     """Vertical arrow down with dot at start."""
#     c = color if selected else UNSELECTED
#     add_dot(layers, x, y1, c)
#     layers.add_conn('\n'.join([
#         line_v(x, y1 + CONN_R, y2 - ARROW_H, c),
#         arrow_down(x, y2, c),
#     ]), selected)


# def _arrow_h_right(layers: Layers, x1: int, y: int, x2: int, color: str, selected: bool = True):
#     """Horizontal arrow right with dot at start."""
#     c = color if selected else UNSELECTED
#     add_dot(layers, x1, y, c)
#     layers.add_conn('\n'.join([
#         line_h(x1 + CONN_R, y, x2 - ARROW_H, c),
#         arrow_right(x2, y, c),
#     ]), selected)


# def _split_yes_no(layers: Layers, dia_cx: int, dia_cy: int, dia_r: int,
#                   yes_x: int, yes_y: int, no_x: int, no_y: int,
#                   color: str, yes_sel: bool, D: LadderDims):
#     """
#     Split from diamond to YES (down) and NO (right) branches.
#     Uses library corner functions.
#     """
#     # YES branch - straight down
#     yes_c = GREEN if yes_sel else UNSELECTED
#     add_dot(layers, dia_cx, dia_cy + dia_r, yes_c)
#     layers.add_conn('\n'.join([
#         line_v(dia_cx, dia_cy + dia_r + CONN_R, yes_y - ARROW_H, yes_c),
#         arrow_down(dia_cx, yes_y, yes_c),
#     ]), yes_sel)
    
#     # YES label
#     layers.add_label(f'<text x="{dia_cx + 8}" y="{dia_cy + dia_r + 14}" fill="{GREEN}" font-size="{D.f_label}" font-weight="600">YES</text>')
    
#     # NO branch - right then to exit
#     no_c = RED if not yes_sel else UNSELECTED
#     no_sel = not yes_sel
#     add_dot(layers, dia_cx + dia_r, dia_cy, no_c)
#     layers.add_conn('\n'.join([
#         line_h(dia_cx + dia_r + CONN_R, dia_cy, no_x - ARROW_H, no_c),
#         arrow_right(no_x, dia_cy, no_c),
#     ]), no_sel)
    
#     # NO label
#     layers.add_label(f'<text x="{dia_cx + dia_r + 8}" y="{dia_cy - 6}" fill="{RED}" font-size="{D.f_label}" font-weight="600">NO</text>')


# def _split_three_way(layers: Layers, dia_cx: int, dia_cy: int, dia_r: int,
#                      left_x: int, center_x: int, right_x: int, target_y: int,
#                      color: str, selected_idx: int, D: LadderDims):
#     """
#     Three-way split from diamond using library corner patterns.
#     selected_idx: 0=left, 1=center, 2=right
#     """
#     bar_y = dia_cy + dia_r + (target_y - dia_cy - dia_r) // 3
    
#     add_dot(layers, dia_cx, dia_cy + dia_r, color)
#     layers.add_conn(line_v(dia_cx, dia_cy + dia_r + CONN_R, bar_y, color), True)
    
#     positions = [left_x, center_x, right_x]
    
#     for i, pos in enumerate(positions):
#         sel = (i == selected_idx)
#         c = color if sel else UNSELECTED
        
#         if pos < dia_cx:
#             # Left branch
#             layers.add_conn('\n'.join([
#                 corner_dl(dia_cx, bar_y, CORNER_R, c),
#                 line_h(pos + CORNER_R, bar_y, dia_cx - CORNER_R, c),
#                 corner_ld(pos, bar_y, CORNER_R, c),
#                 line_v(pos, bar_y + CORNER_R, target_y - ARROW_H, c),
#                 arrow_down(pos, target_y, c),
#             ]), sel)
#         elif pos > dia_cx:
#             # Right branch
#             layers.add_conn('\n'.join([
#                 corner_dr(dia_cx, bar_y, CORNER_R, c),
#                 line_h(dia_cx + CORNER_R, bar_y, pos - CORNER_R, c),
#                 corner_rd(pos, bar_y, CORNER_R, c),
#                 line_v(pos, bar_y + CORNER_R, target_y - ARROW_H, c),
#                 arrow_down(pos, target_y, c),
#             ]), sel)
#         else:
#             # Center - straight down
#             layers.add_conn('\n'.join([
#                 line_v(dia_cx, bar_y, target_y - ARROW_H, c),
#                 arrow_down(dia_cx, target_y, c),
#             ]), sel)


# def _merge_three_way(layers: Layers, left_x: int, center_x: int, right_x: int,
#                      y1: int, target_x: int, target_y: int,
#                      color: str, selected_idx: int, D: LadderDims):
#     """
#     Three-way merge using library corner patterns.
#     """
#     bar_y = y1 + (target_y - y1) // 2
    
#     positions = [left_x, center_x, right_x]
    
#     for i, pos in enumerate(positions):
#         sel = (i == selected_idx)
#         c = color if sel else UNSELECTED
        
#         add_dot(layers, pos, y1, c)
        
#         if pos < target_x:
#             layers.add_conn('\n'.join([
#                 line_v(pos, y1 + CONN_R, bar_y - CORNER_R, c),
#                 corner_dr(pos, bar_y, CORNER_R, c),
#                 line_h(pos + CORNER_R, bar_y, target_x - CORNER_R, c),
#                 corner_rd(target_x, bar_y, CORNER_R, c),
#             ]), sel)
#         elif pos > target_x:
#             layers.add_conn('\n'.join([
#                 line_v(pos, y1 + CONN_R, bar_y - CORNER_R, c),
#                 corner_dl(pos, bar_y, CORNER_R, c),
#                 line_h(target_x + CORNER_R, bar_y, pos - CORNER_R, c),
#                 corner_ld(target_x, bar_y, CORNER_R, c),
#             ]), sel)
#         else:
#             layers.add_conn(line_v(pos, y1 + CONN_R, bar_y, c), sel)
    
#     # Final arrow
#     layers.add_conn('\n'.join([
#         line_v(target_x, bar_y + CORNER_R, target_y - ARROW_H, color),
#         arrow_down(target_x, target_y, color),
#     ]), True)


# # ===============================================================================
# # MAIN RENDERER
# # ===============================================================================

# def _render_ladder(D: LadderDims, data: Dict[str, Any]) -> str:
#     """
#     Render ladder flowchart with proper split/merge patterns.
#     """
#     layers = Layers()
    
#     # Extract data
#     init_a = data.get('init_a', data.get('a', 2.0))
#     init_2c = data.get('init_2c', data.get('2c', 15.0))
#     wt = data.get('wt', 31.75)
#     paris = data.get('paris', {'m1': 4.30, 'm2': 3.00, 'dk_th': 57})
#     m1, m2, dk_th = paris.get('m1', 4.30), paris.get('m2', 3.00), paris.get('dk_th', 57)
#     kr = data.get('final_kr', 0.65)
#     lr = data.get('final_lr', 0.72)
#     life_color = data.get('life_color', GREEN)
#     n_bins = data.get('n_bins', 87)
#     crack_loc = data.get('crack_location', 'EXTERNAL')
    
#     # Determine selections
#     is_fad_safe = kr < 0.95 if kr else True
#     is_geom_ok = (init_a / wt) < 1.0 and (init_a / (init_2c/2)) <= 1.0
#     is_embedded = crack_loc == 'EMBEDDED'
#     paris_sel = 1  # 0=threshold, 1=stage1, 2=stage2
#     grow_sel = 0 if is_embedded else 1  # 0=embedded, 1=surface
    
#     # Layout tracking
#     CENTER_X = TOTAL_WIDTH // 2
#     MAIN_X = 160  # Main flow x position
#     EXIT_X = TOTAL_WIDTH - 120  # Exit column
    
#     y = 0
    
#     # ===========================================================================
#     # HEADER
#     # ===========================================================================
#     header = f'''
# <text x="{CENTER_X}" y="22" fill="{PURPLE}" font-size="{D.f_title + 4}" font-weight="700" text-anchor="middle">🔄 MAIN CALCULATION LOOP</text>
# <text x="{CENTER_X}" y="42" fill="#94a3b8" font-size="{D.f_body}" text-anchor="middle">Cycle-by-cycle: Year × Increment × Bin</text>
# '''
#     y = 60
    
#     # ===========================================================================
#     # INITIALIZE
#     # ===========================================================================
#     init_w, init_h = 150, 42
#     init_x = MAIN_X
    
#     layers.add_elem(f'''<g transform="translate({init_x - init_w//2},{y})">
# <rect width="{init_w}" height="{init_h}" rx="{init_h//2}" fill="{GREEN}12" stroke="{GREEN}" stroke-width="2"/>
# <text x="{init_w//2}" y="17" fill="{GREEN}" font-size="{D.f_title}" text-anchor="middle" font-weight="700">INITIALIZE</text>
# <text x="{init_w//2}" y="32" fill="#64748b" font-size="{D.f_body}" text-anchor="middle">a₀={init_a:.2f}, 2c₀={init_2c:.1f}</text>
# </g>''')
    
#     # Input label for Col③
#     layers.add_elem(f'''
# <rect x="{init_x - init_w//2 - 58}" y="{y + 7}" width="50" height="28" rx="4" fill="{GREEN}10" stroke="{GREEN}" stroke-dasharray="3,2"/>
# <text x="{init_x - init_w//2 - 33}" y="{y + 18}" fill="{GREEN}" font-size="{D.f_label}" text-anchor="middle" font-weight="600">Col ③</text>
# <text x="{init_x - init_w//2 - 33}" y="{y + 30}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">Crack</text>
# ''')
    
#     y += init_h + D.v_gap
    
#     # ===========================================================================
#     # LOOP HEADERS
#     # ===========================================================================
#     year_y = y
#     year_w = TOTAL_WIDTH - 80
#     layers.add_elem(_loop_header(40, y, year_w, PURPLE, "YEAR", "< 60", D))
#     _arrow_v(layers, init_x, y - D.v_gap + init_h, y, GREEN)
#     y += D.loop_hdr_h + D.v_gap
    
#     inc_y = y
#     inc_w = year_w - 30
#     layers.add_elem(_loop_header(55, y, inc_w, BLUE, "INCREMENT", "< 100", D))
#     y += D.loop_hdr_h + D.v_gap
    
#     bin_y = y
#     bin_w = inc_w - 30
#     layers.add_elem(_loop_header(70, y, bin_w, CYAN, "BIN", f"< {n_bins}", D))
#     y += D.loop_hdr_h + D.v_gap
    
#     # ===========================================================================
#     # STEP 1: GET HISTOGRAM
#     # ===========================================================================
#     s1_x = MAIN_X
#     s1_y = y
    
#     layers.add_elem(_step_box(s1_x, s1_y, D.box_w, D.box_h, AMBER, "1",
#                               "Get Histogram", "σ, N <- bin[j]", D, "⑥", "Histo"))
    
#     y += D.box_h + D.v_gap
    
#     # ===========================================================================
#     # STEP 2: FAD CHECK (ladder offset)
#     # ===========================================================================
#     s2_x = s1_x + D.step_offset
#     s2_y = y
    
#     layers.add_elem(_step_box(s2_x, s2_y, D.box_w, D.box_h, GREEN, "2",
#                               "FAD Check", "Kr, Lr (Pm₀=444)", D, "①", "Weld"))
    
#     # Arrow from s1 to s2 (diagonal using corner)
#     add_dot(layers, s1_x, s1_y + D.box_h, AMBER)
#     corner_y = s1_y + D.box_h + (s2_y - s1_y - D.box_h) // 2
#     layers.add_conn('\n'.join([
#         line_v(s1_x, s1_y + D.box_h + CONN_R, corner_y - CORNER_R, AMBER),
#         corner_dr(s1_x, corner_y, CORNER_R, AMBER),
#         line_h(s1_x + CORNER_R, corner_y, s2_x - CORNER_R, AMBER),
#         corner_rd(s2_x, corner_y, CORNER_R, AMBER),
#         line_v(s2_x, corner_y + CORNER_R, s2_y - ARROW_H, AMBER),
#         arrow_down(s2_x, s2_y, AMBER),
#     ]), True)
    
#     y += D.box_h + D.v_gap
    
#     # FAD Diamond
#     fad_dia_y = y + D.diamond_r
#     layers.add_elem(_diamond(s2_x, fad_dia_y, D.diamond_r, "Safe?", D))
#     _arrow_v(layers, s2_x, s2_y + D.box_h, fad_dia_y - D.diamond_r, GREEN)
    
#     # YES/NO branches
#     fad_yes_y = fad_dia_y + D.diamond_r + D.v_gap
#     layers.add_elem(_outcome_pill(s2_x, fad_yes_y, D.pill_w, D.pill_h, GREEN,
#                                    "YES", "Continue", is_fad_safe, D))
#     layers.add_elem(_exit_pill(EXIT_X, fad_dia_y - D.pill_h//2, D.pill_w, D.pill_h, "FAD", D))
#     _split_yes_no(layers, s2_x, fad_dia_y, D.diamond_r,
#                   s2_x, fad_yes_y, EXIT_X - D.pill_w//2, fad_dia_y,
#                   GREEN, is_fad_safe, D)
    
#     y = fad_yes_y + D.pill_h + D.v_gap
    
#     # ===========================================================================
#     # STEP 3: GEOMETRY CHECK (ladder offset)
#     # ===========================================================================
#     s3_x = s2_x + D.step_offset
#     s3_y = y
    
#     layers.add_elem(_step_box(s3_x, s3_y, D.box_w, D.box_h, ORANGE, "3",
#                               "Geometry", f"a<B={wt:.0f}, a/c≤1", D, "④", "Geom"))
    
#     # Arrow from FAD YES to s3 (diagonal)
#     add_dot(layers, s2_x, fad_yes_y + D.pill_h, GREEN)
#     corner_y = fad_yes_y + D.pill_h + (s3_y - fad_yes_y - D.pill_h) // 2
#     layers.add_conn('\n'.join([
#         line_v(s2_x, fad_yes_y + D.pill_h + CONN_R, corner_y - CORNER_R, GREEN),
#         corner_dr(s2_x, corner_y, CORNER_R, GREEN),
#         line_h(s2_x + CORNER_R, corner_y, s3_x - CORNER_R, GREEN),
#         corner_rd(s3_x, corner_y, CORNER_R, GREEN),
#         line_v(s3_x, corner_y + CORNER_R, s3_y - ARROW_H, GREEN),
#         arrow_down(s3_x, s3_y, GREEN),
#     ]), is_fad_safe)
    
#     y += D.box_h + D.v_gap
    
#     # Geometry Diamond
#     geom_dia_y = y + D.diamond_r
#     layers.add_elem(_diamond(s3_x, geom_dia_y, D.diamond_r, "OK?", D))
#     _arrow_v(layers, s3_x, s3_y + D.box_h, geom_dia_y - D.diamond_r, ORANGE)
    
#     # YES/NO branches
#     geom_yes_y = geom_dia_y + D.diamond_r + D.v_gap
#     layers.add_elem(_outcome_pill(s3_x, geom_yes_y, D.pill_w, D.pill_h, GREEN,
#                                    "YES", "Continue", is_geom_ok, D))
#     layers.add_elem(_exit_pill(EXIT_X, geom_dia_y - D.pill_h//2, D.pill_w, D.pill_h, "GEOM", D))
#     _split_yes_no(layers, s3_x, geom_dia_y, D.diamond_r,
#                   s3_x, geom_yes_y, EXIT_X - D.pill_w//2, geom_dia_y,
#                   ORANGE, is_geom_ok, D)
    
#     y = geom_yes_y + D.pill_h + D.v_gap
    
#     # ===========================================================================
#     # STEP 4: CALCULATE K (ladder offset)
#     # ===========================================================================
#     s4_x = s3_x + D.step_offset
#     s4_y = y
    
#     layers.add_elem(_step_box(s4_x, s4_y, D.box_w, D.box_h, PURPLE, "4",
#                               "Calculate K", "K₉₀, K₀ = f(σ,a,c)", D, "②", "Loc"))
    
#     # Arrow from Geom YES to s4 (diagonal)
#     add_dot(layers, s3_x, geom_yes_y + D.pill_h, GREEN)
#     corner_y = geom_yes_y + D.pill_h + (s4_y - geom_yes_y - D.pill_h) // 2
#     layers.add_conn('\n'.join([
#         line_v(s3_x, geom_yes_y + D.pill_h + CONN_R, corner_y - CORNER_R, GREEN),
#         corner_dr(s3_x, corner_y, CORNER_R, GREEN),
#         line_h(s3_x + CORNER_R, corner_y, s4_x - CORNER_R, GREEN),
#         corner_rd(s4_x, corner_y, CORNER_R, GREEN),
#         line_v(s4_x, corner_y + CORNER_R, s4_y - ARROW_H, GREEN),
#         arrow_down(s4_x, s4_y, GREEN),
#     ]), is_geom_ok)
    
#     # Output indicators
#     layers.add_elem(f'''
# <rect x="{s4_x + D.box_w//2 + 8}" y="{s4_y + 8}" width="45" height="18" rx="4" fill="{PURPLE}15" stroke="{PURPLE}"/>
# <text x="{s4_x + D.box_w//2 + 30}" y="{s4_y + 20}" fill="{PURPLE}" font-size="{D.f_label}" text-anchor="middle">K₉₀</text>
# <rect x="{s4_x + D.box_w//2 + 8}" y="{s4_y + 28}" width="45" height="18" rx="4" fill="{PURPLE}15" stroke="{PURPLE}"/>
# <text x="{s4_x + D.box_w//2 + 30}" y="{s4_y + 40}" fill="{PURPLE}" font-size="{D.f_label}" text-anchor="middle">K₀</text>
# ''')
    
#     y += D.box_h + D.v_gap
    
#     # ===========================================================================
#     # STEP 5: PARIS LAW (stay at same x, 3-way branch)
#     # ===========================================================================
#     s5_x = s4_x  # Same x as s4
#     s5_y = y
    
#     layers.add_elem(_step_box(s5_x, s5_y, D.box_w, D.box_h, AMBER, "5",
#                               "Paris Law", "da/dN = f(ΔK)", D, "⑤", "Env"))
#     _arrow_v(layers, s5_x, s4_y + D.box_h, s5_y, PURPLE)
    
#     # ΔK label
#     layers.add_elem(f'''
# <rect x="{s5_x + 8}" y="{s4_y + D.box_h + 3}" width="28" height="16" rx="3" fill="{PURPLE}15" stroke="{PURPLE}"/>
# <text x="{s5_x + 22}" y="{s4_y + D.box_h + 14}" fill="{PURPLE}" font-size="{D.f_small}" text-anchor="middle">ΔK</text>
# ''')
    
#     y += D.box_h + D.v_gap
    
#     # Paris Diamond (3-way split)
#     paris_dia_y = y + D.diamond_r
#     layers.add_elem(_diamond(s5_x, paris_dia_y, D.diamond_r, "ΔK?", D))
#     _arrow_v(layers, s5_x, s5_y + D.box_h, paris_dia_y - D.diamond_r, AMBER)
    
#     # Three outcome pills
#     paris_pill_y = paris_dia_y + D.diamond_r + D.v_gap + 10
#     left_x = s5_x - D.branch_spread
#     right_x = s5_x + D.branch_spread
    
#     layers.add_elem(_outcome_pill(left_x, paris_pill_y, D.pill_w, D.pill_h, GRAY,
#                                    "< ΔKth", "da/dN=0", paris_sel == 0, D))
#     layers.add_elem(_outcome_pill(s5_x, paris_pill_y, D.pill_w, D.pill_h, AMBER,
#                                    "Stage 1", f"C₁·ΔK^{m1:.1f}", paris_sel == 1, D))
#     layers.add_elem(_outcome_pill(right_x, paris_pill_y, D.pill_w, D.pill_h, ORANGE,
#                                    "Stage 2", f"C₂·ΔK^{m2:.1f}", paris_sel == 2, D))
    
#     _split_three_way(layers, s5_x, paris_dia_y, D.diamond_r,
#                      left_x, s5_x, right_x, paris_pill_y,
#                      AMBER, paris_sel, D)
    
#     y = paris_pill_y + D.pill_h + D.v_gap
    
#     # ===========================================================================
#     # STEP 6: GROW CRACK (back left, 2-way branch)
#     # ===========================================================================
#     s6_x = s5_x - D.step_offset  # Move back left
#     s6_y = y + 15  # Extra space for merge
    
#     layers.add_elem(_step_box(s6_x, s6_y, D.box_w, D.box_h, CYAN, "6",
#                               "Grow Crack", "a += Δa, c += Δc", D))
    
#     # Merge from Paris branches to s6
#     _merge_three_way(layers, left_x, s5_x, right_x,
#                      paris_pill_y + D.pill_h, s6_x, s6_y,
#                      AMBER, paris_sel, D)
    
#     y = s6_y + D.box_h + D.v_gap
    
#     # Grow Diamond (2-way: EMBEDDED vs SURFACE)
#     grow_dia_y = y + D.diamond_r
#     layers.add_elem(_diamond(s6_x, grow_dia_y, D.diamond_r, "Type?", D))
#     _arrow_v(layers, s6_x, s6_y + D.box_h, grow_dia_y - D.diamond_r, CYAN)
    
#     # Two outcome pills
#     grow_pill_y = grow_dia_y + D.diamond_r + D.v_gap
#     emb_x = s6_x - D.branch_spread // 2
#     surf_x = s6_x + D.branch_spread // 2
    
#     layers.add_elem(_outcome_pill(emb_x, grow_pill_y, D.pill_w, D.pill_h, CYAN,
#                                    "EMBEDDED", "2×, p↓", grow_sel == 0, D))
#     layers.add_elem(_outcome_pill(surf_x, grow_pill_y, D.pill_w, D.pill_h, BLUE,
#                                    "SURFACE", "1×", grow_sel == 1, D))
    
#     # Split using library pattern
#     _split_three_way(layers, s6_x, grow_dia_y, D.diamond_r,
#                      emb_x, s6_x, surf_x, grow_pill_y,
#                      CYAN, grow_sel + 1 if grow_sel == 0 else 2, D)  # Adjust for 2-way
    
#     # Manual 2-way split (cleaner)
#     bar_y = grow_dia_y + D.diamond_r + (grow_pill_y - grow_dia_y - D.diamond_r) // 3
#     add_dot(layers, s6_x, grow_dia_y + D.diamond_r, CYAN)
#     layers.add_conn(line_v(s6_x, grow_dia_y + D.diamond_r + CONN_R, bar_y, CYAN), True)
    
#     # Left (EMBEDDED)
#     lc = CYAN if grow_sel == 0 else UNSELECTED
#     layers.add_conn('\n'.join([
#         corner_dl(s6_x, bar_y, CORNER_R, lc),
#         line_h(emb_x + CORNER_R, bar_y, s6_x - CORNER_R, lc),
#         corner_ld(emb_x, bar_y, CORNER_R, lc),
#         line_v(emb_x, bar_y + CORNER_R, grow_pill_y - ARROW_H, lc),
#         arrow_down(emb_x, grow_pill_y, lc),
#     ]), grow_sel == 0)
    
#     # Right (SURFACE)
#     rc = BLUE if grow_sel == 1 else UNSELECTED
#     layers.add_conn('\n'.join([
#         corner_dr(s6_x, bar_y, CORNER_R, rc),
#         line_h(s6_x + CORNER_R, bar_y, surf_x - CORNER_R, rc),
#         corner_rd(surf_x, bar_y, CORNER_R, rc),
#         line_v(surf_x, bar_y + CORNER_R, grow_pill_y - ARROW_H, rc),
#         arrow_down(surf_x, grow_pill_y, rc),
#     ]), grow_sel == 1)
    
#     y = grow_pill_y + D.pill_h + D.v_gap
#     bin_end_y = y
    
#     # ===========================================================================
#     # LOOP FOOTERS
#     # ===========================================================================
    
#     # Merge grow branches back to center for loop
#     merge_x = (emb_x + surf_x) // 2
#     merge_y = y + 15
    
#     # Bin footer
#     layers.add_elem(_loop_footer(70, merge_y, bin_w, CYAN, "j++ next bin", D))
    
#     # Merge arrows to footer
#     bar_y = y + (merge_y - y) // 2
#     for i, pos in enumerate([emb_x, surf_x]):
#         sel = (i == grow_sel)
#         c = CYAN if sel else UNSELECTED
#         add_dot(layers, pos, y, c)
#         layers.add_conn(line_v(pos, y + CONN_R, merge_y, c), sel)
    
#     y = merge_y + 28
#     inc_end_y = y
    
#     # Increment footer
#     layers.add_elem(_loop_footer(55, y, inc_w, BLUE, "i++ next increment", D))
#     y += 28
    
#     # Safety check
#     layers.add_elem(f'''
# <rect x="40" y="{y}" width="{year_w}" height="24" rx="5" fill="{PURPLE}08" stroke="{PURPLE}" stroke-dasharray="4,2"/>
# <text x="55" y="{y+16}" fill="{PURPLE}" font-size="{D.f_body}">Safety: loops × blocks &lt; 5000</text>
# ''')
#     y += 32
    
#     # Year footer
#     layers.add_elem(_loop_footer(40, y, year_w, PURPLE, "year++ next year", D))
#     y += 28
#     year_end_y = y
    
#     # ===========================================================================
#     # LOOP CONTAINERS (background)
#     # ===========================================================================
    
#     layers.elements.insert(0, f'''
# <rect x="65" y="{bin_y-3}" width="{bin_w+10}" height="{bin_end_y - bin_y + 20}"
#       rx="8" fill="{CYAN}02" stroke="{CYAN}" stroke-width="1.5" stroke-dasharray="6,3"/>
# ''')
    
#     layers.elements.insert(0, f'''
# <rect x="50" y="{inc_y-3}" width="{inc_w+10}" height="{inc_end_y - inc_y + 20}"
#       rx="10" fill="{BLUE}02" stroke="{BLUE}" stroke-width="1.5" stroke-dasharray="6,3"/>
# ''')
    
#     layers.elements.insert(0, f'''
# <rect x="35" y="{year_y-3}" width="{year_w+10}" height="{year_end_y - year_y + 10}"
#       rx="12" fill="{PURPLE}02" stroke="{PURPLE}" stroke-width="1.5" stroke-dasharray="6,3"/>
# ''')
    
#     # ===========================================================================
#     # RESULTS
#     # ===========================================================================
#     results_y = y + 20
#     results_w = 160
#     results_h = 50
    
#     kr_str = f'{kr:.3f}' if kr else '-'
#     lr_str = f'{lr:.3f}' if lr else '-'
    
#     layers.add_elem(f'''<g transform="translate({CENTER_X - results_w//2},{results_y})">
# <rect width="{results_w}" height="{results_h}" rx="{results_h//2}" fill="{life_color}12" stroke="{life_color}" stroke-width="2"/>
# <text x="{results_w//2}" y="20" fill="{life_color}" font-size="{D.f_title}" text-anchor="middle" font-weight="700">RESULTS</text>
# <text x="{results_w//2}" y="38" fill="#64748b" font-size="{D.f_body}" text-anchor="middle">Kr={kr_str}, Lr={lr_str}</text>
# </g>''')
    
#     _arrow_v(layers, CENTER_X, year_end_y, results_y, life_color)
    
#     return header + layers.render()


# # ===============================================================================
# # ENTRY POINT
# # ===============================================================================

# def main_loop_section(data: Dict[str, Any]) -> str:
#     """Generate main loop section with both zoom levels."""
    
#     z0 = _render_ladder(Z0, data)
#     z1 = _render_ladder(Z1, data)
    
#     return f'''
# <g class="main-loop-section" transform="translate(30, {SECTION_MAIN_LOOP_Y})">
#     <g class="zoom-1-only">{z0}</g>
#     <g class="zoom-2">{z1}</g>
# </g>
# '''










# """
# Main Loop Section - Ladder Flowchart with Aligned Blocks

# LAYOUT FIX:
# - Geometry centered under FAD YES pill
# - Calculate K centered under Geometry YES pill
# - EXIT blocks closer to diamonds
# """

# from typing import Dict, Any, List, Tuple
# from dataclasses import dataclass
# from .layout import (
#     SECTION_MAIN_LOOP_Y, INPUT_COL_SPACING,
#     GAP, CORNER_R, CONN_R, ARROW_H, PAD,
# )
# from .flow import (
#     BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY, ORANGE, UNSELECTED,
#     Layers, line_v, line_h, arrow_down, arrow_right, arrow_left,
#     corner_dr, corner_dl, corner_rd, corner_ld,
# )
# from .input_helpers import add_dot


# # ===============================================================================
# # LAYOUT CONSTANTS
# # ===============================================================================

# TOTAL_WIDTH = 6 * INPUT_COL_SPACING


# @dataclass
# class LadderDims:
#     """Dimensions for ladder flowchart."""
#     box_w: int
#     box_h: int
#     pill_w: int
#     pill_h: int
#     pill_w_sm: int
#     pill_h_sm: int
#     diamond_r: int
#     step_offset: int
#     v_gap: int
#     h_gap: int           # Gap between box and diamond
#     exit_gap: int        # Gap between diamond and EXIT (closer now)
#     branch_spread: int
#     loop_pad: int
#     loop_hdr_h: int
#     f_title: int
#     f_body: int
#     f_label: int
#     f_small: int


# Z0 = LadderDims(
#     box_w=170, box_h=50,
#     pill_w=80, pill_h=36, pill_w_sm=65, pill_h_sm=26,
#     diamond_r=24,
#     step_offset=70, 
#     v_gap=22,
#     h_gap=20,
#     exit_gap=60,         # Closer EXIT
#     branch_spread=100,
#     loop_pad=12, loop_hdr_h=24,
#     f_title=10, f_body=8, f_label=7, f_small=6
# )

# Z1 = LadderDims(
#     box_w=210, box_h=65,
#     pill_w=100, pill_h=45, pill_w_sm=80, pill_h_sm=32,
#     diamond_r=30,
#     step_offset=90, 
#     v_gap=28,
#     h_gap=25,
#     exit_gap=75,         # Closer EXIT
#     branch_spread=130,
#     loop_pad=16, loop_hdr_h=30,
#     f_title=11, f_body=9, f_label=8, f_small=7
# )


# # ===============================================================================
# # ELEMENT RENDERERS
# # ===============================================================================

# def _step_box(x: int, y: int, w: int, h: int, color: str, num: str,
#               title: str, subtitle: str, D: LadderDims,
#               input_col: str = None, input_name: str = None) -> str:
#     """Process step box with number badge, centered on x."""
#     bx = x - w // 2
#     hdr = 24
    
#     input_svg = ''
#     if input_col:
#         input_svg = f'''
# <rect x="{bx - 58}" y="{y + h//2 - 14}" width="50" height="28" rx="4" fill="{color}10" stroke="{color}" stroke-dasharray="3,2"/>
# <text x="{bx - 33}" y="{y + h//2 - 2}" fill="{color}" font-size="{D.f_label}" text-anchor="middle" font-weight="600">Col {input_col}</text>
# <text x="{bx - 33}" y="{y + h//2 + 10}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">{input_name}</text>
# <line x1="{bx - 8}" y1="{y + h//2}" x2="{bx}" y2="{y + h//2}" stroke="{color}" stroke-dasharray="2,2"/>
# '''
    
#     return f'''{input_svg}
# <g transform="translate({bx},{y})">
# <rect width="{w}" height="{h}" rx="8" fill="white" stroke="{color}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="{w}" height="{hdr}" rx="8" fill="{color}"/>
# <rect y="{hdr-8}" width="{w}" height="8" fill="{color}"/>
# <circle cx="16" cy="{hdr//2}" r="9" fill="white"/>
# <text x="16" y="{hdr//2+4}" fill="{color}" font-size="{D.f_title}" text-anchor="middle" font-weight="700">{num}</text>
# <text x="{w//2+10}" y="{hdr//2+4}" fill="white" font-size="{D.f_body+1}" text-anchor="middle" font-weight="600">{title}</text>
# <text x="{w//2}" y="{hdr + (h-hdr)//2 + 4}" fill="#475569" font-size="{D.f_body}" text-anchor="middle">{subtitle}</text>
# </g>'''


# def _diamond(cx: int, cy: int, r: int, text: str, D: LadderDims) -> str:
#     """Decision diamond centered at cx, cy."""
#     inner = int(r * 0.71)
#     return f'''<g transform="translate({cx},{cy})">
# <g transform="rotate(45)">
# <rect x="{-inner-3}" y="{-inner-3}" width="{(inner+3)*2}" height="{(inner+3)*2}" rx="4" fill="{AMBER}15"/>
# <rect x="{-inner}" y="{-inner}" width="{inner*2}" height="{inner*2}" rx="4" fill="#fef3c7" stroke="{AMBER}" stroke-width="2"/>
# </g>
# <text y="4" fill="#92400e" font-size="{D.f_body}" text-anchor="middle" font-weight="700">{text}</text>
# </g>'''


# def _outcome_pill(x: int, y: int, w: int, h: int, color: str,
#                   text: str, subtext: str, selected: bool, D: LadderDims) -> str:
#     """Branch outcome pill, centered on x."""
#     bx = x - w // 2
#     fill = f'{color}15' if selected else '#f8fafc'
#     stroke = color if selected else '#e2e8f0'
#     tc = color if selected else '#94a3b8'
#     sw = '2' if selected else '1'
#     opacity = '1' if selected else '0.5'
    
#     check = f'<circle cx="{w-10}" cy="10" r="5" fill="{color}"/><text x="{w-10}" y="13" fill="white" font-size="6" text-anchor="middle">OK</text>' if selected else ''
    
#     sub = f'<text x="{w//2}" y="{h//2+11}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle" opacity="0.8">{subtext}</text>' if subtext else ''
#     ty = h//2 + 4 if not subtext else h//2 - 2
    
#     return f'''<g transform="translate({bx},{y})" opacity="{opacity}">
# <rect width="{w}" height="{h}" rx="{h//2}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
# <text x="{w//2}" y="{ty}" fill="{tc}" font-size="{D.f_label}" text-anchor="middle" font-weight="600">{text}</text>
# {sub}{check}
# </g>'''


# def _exit_pill(x: int, y: int, w: int, h: int, label: str, D: LadderDims) -> str:
#     """Exit/failure pill, centered on x."""
#     bx = x - w // 2
#     return f'''<g transform="translate({bx},{y})" opacity="0.6">
# <rect width="{w}" height="{h}" rx="{h//2}" fill="{RED}15" stroke="{RED}" stroke-width="1.5"/>
# <text x="{w//2}" y="{h//2-3}" fill="{RED}" font-size="{D.f_label}" text-anchor="middle" font-weight="700">EXIT</text>
# <text x="{w//2}" y="{h//2+9}" fill="{RED}" font-size="{D.f_small}" text-anchor="middle">{label}</text>
# </g>'''


# def _loop_header(x: int, y: int, w: int, color: str, title: str, 
#                  condition: str, D: LadderDims) -> str:
#     """Loop header bar."""
#     return f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{D.loop_hdr_h}" rx="5" fill="{color}"/>
# <text x="10" y="{D.loop_hdr_h//2+4}" fill="white" font-size="{D.f_body}" font-weight="700">{title}</text>
# <rect x="{len(title)*7+18}" y="4" width="{len(condition)*5+12}" height="{D.loop_hdr_h-8}" rx="3" fill="white" opacity="0.2"/>
# <text x="{len(title)*7+24}" y="{D.loop_hdr_h//2+3}" fill="white" font-size="{D.f_label}">{condition}</text>
# </g>'''


# def _loop_footer(x: int, y: int, w: int, color: str, text: str, D: LadderDims) -> str:
#     """Loop increment footer."""
#     h = 20
#     return f'''<g transform="translate({x},{y})">
# <rect width="{w}" height="{h}" rx="{h//2}" fill="{color}12" stroke="{color}" stroke-dasharray="4,2"/>
# <text x="{w//2}" y="{h//2+4}" fill="{color}" font-size="{D.f_label}" text-anchor="middle">↺ {text}</text>
# </g>'''


# # ===============================================================================
# # ARROW HELPERS
# # ===============================================================================

# def _arrow_v(layers: Layers, x: int, y1: int, y2: int, color: str, selected: bool = True):
#     """Vertical arrow down with dot at start."""
#     c = color if selected else UNSELECTED
#     add_dot(layers, x, y1, c)
#     layers.add_conn('\n'.join([
#         line_v(x, y1 + CONN_R, y2 - ARROW_H, c),
#         arrow_down(x, y2, c),
#     ]), selected)


# def _side_diamond_split(layers: Layers, box_x: int, box_y: int, box_w: int, box_h: int,
#                         dia_x: int, dia_r: int, yes_y: int, exit_x: int,
#                         color: str, yes_sel: bool, D: LadderDims):
#     """
#     Diamond on RIGHT side of box (same row).
#     - Arrow: box right -> diamond left (horizontal)
#     - YES: diamond bottom -> down
#     - NO: diamond right -> EXIT (closer now)
#     """
#     box_right = box_x + box_w // 2
#     dia_y = box_y + box_h // 2
    
#     # Box -> Diamond (horizontal)
#     add_dot(layers, box_right, dia_y, color)
#     layers.add_conn('\n'.join([
#         line_h(box_right + CONN_R, dia_y, dia_x - dia_r - ARROW_H, color),
#         arrow_right(dia_x - dia_r, dia_y, color),
#     ]), True)
    
#     # YES branch (down)
#     yes_c = GREEN if yes_sel else UNSELECTED
#     add_dot(layers, dia_x, dia_y + dia_r, yes_c)
#     layers.add_conn('\n'.join([
#         line_v(dia_x, dia_y + dia_r + CONN_R, yes_y - ARROW_H, yes_c),
#         arrow_down(dia_x, yes_y, yes_c),
#     ]), yes_sel)
#     layers.add_label(f'<text x="{dia_x + 8}" y="{dia_y + dia_r + 14}" fill="{GREEN}" font-size="{D.f_label}" font-weight="600">YES</text>')
    
#     # NO branch (right to EXIT - closer now)
#     no_c = RED if not yes_sel else UNSELECTED
#     add_dot(layers, dia_x + dia_r, dia_y, no_c)
#     layers.add_conn('\n'.join([
#         line_h(dia_x + dia_r + CONN_R, dia_y, exit_x - D.pill_w//2 - ARROW_H, no_c),
#         arrow_right(exit_x - D.pill_w//2, dia_y, no_c),
#     ]), not yes_sel)
#     layers.add_label(f'<text x="{dia_x + dia_r + 8}" y="{dia_y - 6}" fill="{RED}" font-size="{D.f_label}" font-weight="600">NO</text>')
    
#     return dia_y


# def _split_three_way(layers: Layers, dia_cx: int, dia_cy: int, dia_r: int,
#                      left_x: int, center_x: int, right_x: int, target_y: int,
#                      color: str, selected_idx: int, D: LadderDims):
#     """Three-way split from diamond."""
#     bar_y = dia_cy + dia_r + (target_y - dia_cy - dia_r) // 3
    
#     add_dot(layers, dia_cx, dia_cy + dia_r, color)
#     layers.add_conn(line_v(dia_cx, dia_cy + dia_r + CONN_R, bar_y, color), True)
    
#     positions = [left_x, center_x, right_x]
    
#     for i, pos in enumerate(positions):
#         sel = (i == selected_idx)
#         c = color if sel else UNSELECTED
        
#         if pos < dia_cx:
#             layers.add_conn('\n'.join([
#                 corner_dl(dia_cx, bar_y, CORNER_R, c),
#                 line_h(pos + CORNER_R, bar_y, dia_cx - CORNER_R, c),
#                 corner_ld(pos, bar_y, CORNER_R, c),
#                 line_v(pos, bar_y + CORNER_R, target_y - ARROW_H, c),
#                 arrow_down(pos, target_y, c),
#             ]), sel)
#         elif pos > dia_cx:
#             layers.add_conn('\n'.join([
#                 corner_dr(dia_cx, bar_y, CORNER_R, c),
#                 line_h(dia_cx + CORNER_R, bar_y, pos - CORNER_R, c),
#                 corner_rd(pos, bar_y, CORNER_R, c),
#                 line_v(pos, bar_y + CORNER_R, target_y - ARROW_H, c),
#                 arrow_down(pos, target_y, c),
#             ]), sel)
#         else:
#             layers.add_conn('\n'.join([
#                 line_v(dia_cx, bar_y, target_y - ARROW_H, c),
#                 arrow_down(dia_cx, target_y, c),
#             ]), sel)


# def _merge_three_way(layers: Layers, left_x: int, center_x: int, right_x: int,
#                      y1: int, target_x: int, target_y: int,
#                      color: str, selected_idx: int, D: LadderDims):
#     """Three-way merge to single target."""
#     bar_y = y1 + (target_y - y1) // 2
    
#     positions = [left_x, center_x, right_x]
    
#     for i, pos in enumerate(positions):
#         sel = (i == selected_idx)
#         c = color if sel else UNSELECTED
        
#         add_dot(layers, pos, y1, c)
        
#         if pos < target_x:
#             layers.add_conn('\n'.join([
#                 line_v(pos, y1 + CONN_R, bar_y - CORNER_R, c),
#                 corner_dr(pos, bar_y, CORNER_R, c),
#                 line_h(pos + CORNER_R, bar_y, target_x - CORNER_R, c),
#                 corner_rd(target_x, bar_y, CORNER_R, c),
#             ]), sel)
#         elif pos > target_x:
#             layers.add_conn('\n'.join([
#                 line_v(pos, y1 + CONN_R, bar_y - CORNER_R, c),
#                 corner_dl(pos, bar_y, CORNER_R, c),
#                 line_h(target_x + CORNER_R, bar_y, pos - CORNER_R, c),
#                 corner_ld(target_x, bar_y, CORNER_R, c),
#             ]), sel)
#         else:
#             layers.add_conn(line_v(pos, y1 + CONN_R, bar_y, c), sel)
    
#     layers.add_conn('\n'.join([
#         line_v(target_x, bar_y + CORNER_R, target_y - ARROW_H, color),
#         arrow_down(target_x, target_y, color),
#     ]), True)


# # ===============================================================================
# # MAIN RENDERER
# # ===============================================================================

# def _render_ladder(D: LadderDims, data: Dict[str, Any]) -> str:
#     """Render ladder flowchart with aligned blocks under YES pills."""
#     layers = Layers()
    
#     # Extract data
#     init_a = data.get('init_a', data.get('a', 2.0))
#     init_2c = data.get('init_2c', data.get('2c', 15.0))
#     wt = data.get('wt', 31.75)
#     paris = data.get('paris', {'m1': 4.30, 'm2': 3.00, 'dk_th': 57})
#     m1, m2, dk_th = paris.get('m1', 4.30), paris.get('m2', 3.00), paris.get('dk_th', 57)
#     kr = data.get('final_kr', 0.65)
#     lr = data.get('final_lr', 0.72)
#     life_color = data.get('life_color', GREEN)
#     n_bins = data.get('n_bins', 87)
#     crack_loc = data.get('crack_location', 'EXTERNAL')
    
#     # Determine selections
#     is_fad_safe = kr < 0.95 if kr else True
#     is_geom_ok = (init_a / wt) < 1.0 and (init_a / (init_2c/2)) <= 1.0
#     is_embedded = crack_loc == 'EMBEDDED'
#     paris_sel = 1  # 0=threshold, 1=stage1, 2=stage2
#     grow_sel = 0 if is_embedded else 1
    
#     # Layout
#     CENTER_X = TOTAL_WIDTH // 2
#     MAIN_X = 160
    
#     y = 0
    
#     # ===========================================================================
#     # HEADER
#     # ===========================================================================
#     header = f'''
# <text x="{CENTER_X}" y="22" fill="{PURPLE}" font-size="{D.f_title + 4}" font-weight="700" text-anchor="middle">🔄 MAIN CALCULATION LOOP</text>
# <text x="{CENTER_X}" y="42" fill="#94a3b8" font-size="{D.f_body}" text-anchor="middle">Cycle-by-cycle: Year × Increment × Bin</text>
# '''
#     y = 60
    
#     # ===========================================================================
#     # INITIALIZE
#     # ===========================================================================
#     init_w, init_h = 150, 42
#     init_x = MAIN_X
    
#     layers.add_elem(f'''<g transform="translate({init_x - init_w//2},{y})">
# <rect width="{init_w}" height="{init_h}" rx="{init_h//2}" fill="{GREEN}12" stroke="{GREEN}" stroke-width="2"/>
# <text x="{init_w//2}" y="17" fill="{GREEN}" font-size="{D.f_title}" text-anchor="middle" font-weight="700">INITIALIZE</text>
# <text x="{init_w//2}" y="32" fill="#64748b" font-size="{D.f_body}" text-anchor="middle">a₀={init_a:.2f}, 2c₀={init_2c:.1f}</text>
# </g>''')
    
#     # Input label
#     layers.add_elem(f'''
# <rect x="{init_x - init_w//2 - 58}" y="{y + 7}" width="50" height="28" rx="4" fill="{GREEN}10" stroke="{GREEN}" stroke-dasharray="3,2"/>
# <text x="{init_x - init_w//2 - 33}" y="{y + 18}" fill="{GREEN}" font-size="{D.f_label}" text-anchor="middle" font-weight="600">Col ③</text>
# <text x="{init_x - init_w//2 - 33}" y="{y + 30}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">Crack</text>
# ''')
    
#     y += init_h + D.v_gap
    
#     # ===========================================================================
#     # LOOP HEADERS
#     # ===========================================================================
#     year_y = y
#     year_w = TOTAL_WIDTH - 80
#     layers.add_elem(_loop_header(40, y, year_w, PURPLE, "YEAR", "< 60", D))
#     _arrow_v(layers, init_x, y - D.v_gap + init_h, y, GREEN)
#     y += D.loop_hdr_h + D.v_gap
    
#     inc_y = y
#     inc_w = year_w - 30
#     layers.add_elem(_loop_header(55, y, inc_w, BLUE, "INCREMENT", "< 100", D))
#     y += D.loop_hdr_h + D.v_gap
    
#     bin_y = y
#     bin_w = inc_w - 30
#     layers.add_elem(_loop_header(70, y, bin_w, CYAN, "BIN", f"< {n_bins}", D))
#     y += D.loop_hdr_h + D.v_gap
    
#     # ===========================================================================
#     # STEP 1: GET HISTOGRAM
#     # ===========================================================================
#     s1_x = MAIN_X
#     s1_y = y
    
#     layers.add_elem(_step_box(s1_x, s1_y, D.box_w, D.box_h, AMBER, "1",
#                               "Get Histogram", "σ, N <- bin[j]", D, "⑥", "Histo"))
    
#     y += D.box_h + D.v_gap
    
#     # ===========================================================================
#     # STEP 2: FAD CHECK with SIDE DIAMOND
#     # ===========================================================================
#     s2_x = s1_x + D.step_offset  # Ladder offset
#     s2_y = y
    
#     layers.add_elem(_step_box(s2_x, s2_y, D.box_w, D.box_h, GREEN, "2",
#                               "FAD Check", "Kr, Lr (Pm₀=444)", D, "①", "Weld"))
    
#     # Arrow from s1 to s2 (diagonal)
#     add_dot(layers, s1_x, s1_y + D.box_h, AMBER)
#     corner_y = s1_y + D.box_h + (s2_y - s1_y - D.box_h) // 2
#     layers.add_conn('\n'.join([
#         line_v(s1_x, s1_y + D.box_h + CONN_R, corner_y - CORNER_R, AMBER),
#         corner_dr(s1_x, corner_y, CORNER_R, AMBER),
#         line_h(s1_x + CORNER_R, corner_y, s2_x - CORNER_R, AMBER),
#         corner_rd(s2_x, corner_y, CORNER_R, AMBER),
#         line_v(s2_x, corner_y + CORNER_R, s2_y - ARROW_H, AMBER),
#         arrow_down(s2_x, s2_y, AMBER),
#     ]), True)
    
#     # Diamond on RIGHT side of box
#     fad_dia_x = s2_x + D.box_w//2 + D.h_gap + D.diamond_r + 10
#     fad_dia_y = s2_y + D.box_h // 2
#     layers.add_elem(_diamond(fad_dia_x, fad_dia_y, D.diamond_r, "Safe?", D))
    
#     # EXIT pill - CLOSER to diamond
#     fad_exit_x = fad_dia_x + D.diamond_r + D.exit_gap
#     layers.add_elem(_exit_pill(fad_exit_x, fad_dia_y - D.pill_h//2, D.pill_w, D.pill_h, "FAD", D))
    
#     # YES pill below diamond
#     fad_yes_y = fad_dia_y + D.diamond_r + D.v_gap
#     layers.add_elem(_outcome_pill(fad_dia_x, fad_yes_y, D.pill_w, D.pill_h, GREEN,
#                                    "YES", "Continue", is_fad_safe, D))
    
#     # Connect box -> diamond -> branches
#     _side_diamond_split(layers, s2_x, s2_y, D.box_w, D.box_h,
#                         fad_dia_x, D.diamond_r, fad_yes_y, fad_exit_x,
#                         GREEN, is_fad_safe, D)
    
#     y = fad_yes_y + D.pill_h + D.v_gap
    
#     # ===========================================================================
#     # STEP 3: GEOMETRY CHECK - CENTERED UNDER FAD YES PILL
#     # ===========================================================================
#     s3_x = fad_dia_x  # Centered under the FAD YES pill (which is at fad_dia_x)
#     s3_y = y
    
#     layers.add_elem(_step_box(s3_x, s3_y, D.box_w, D.box_h, ORANGE, "3",
#                               "Geometry", f"a<B={wt:.0f}, a/c≤1", D, "④", "Geom"))
    
#     # Arrow from FAD YES straight down to s3
#     _arrow_v(layers, fad_dia_x, fad_yes_y + D.pill_h, s3_y, GREEN, is_fad_safe)
    
#     # Diamond on RIGHT side of box
#     geom_dia_x = s3_x + D.box_w//2 + D.h_gap + D.diamond_r + 10
#     geom_dia_y = s3_y + D.box_h // 2
#     layers.add_elem(_diamond(geom_dia_x, geom_dia_y, D.diamond_r, "OK?", D))
    
#     # EXIT pill - CLOSER to diamond
#     geom_exit_x = geom_dia_x + D.diamond_r + D.exit_gap
#     layers.add_elem(_exit_pill(geom_exit_x, geom_dia_y - D.pill_h//2, D.pill_w, D.pill_h, "GEOM", D))
    
#     # YES pill below diamond
#     geom_yes_y = geom_dia_y + D.diamond_r + D.v_gap
#     layers.add_elem(_outcome_pill(geom_dia_x, geom_yes_y, D.pill_w, D.pill_h, GREEN,
#                                    "YES", "Continue", is_geom_ok, D))
    
#     # Connect box -> diamond -> branches
#     _side_diamond_split(layers, s3_x, s3_y, D.box_w, D.box_h,
#                         geom_dia_x, D.diamond_r, geom_yes_y, geom_exit_x,
#                         ORANGE, is_geom_ok, D)
    
#     y = geom_yes_y + D.pill_h + D.v_gap
    
#     # ===========================================================================
#     # STEP 4: CALCULATE K - CENTERED UNDER GEOM YES PILL
#     # ===========================================================================
#     s4_x = geom_dia_x  # Centered under the Geom YES pill
#     s4_y = y
    
#     layers.add_elem(_step_box(s4_x, s4_y, D.box_w, D.box_h, PURPLE, "4",
#                               "Calculate K", "K₉₀, K₀ = f(σ,a,c)", D, "②", "Loc"))
    
#     # Arrow from Geom YES straight down to s4
#     _arrow_v(layers, geom_dia_x, geom_yes_y + D.pill_h, s4_y, GREEN, is_geom_ok)
    
#     # Output indicators
#     layers.add_elem(f'''
# <rect x="{s4_x + D.box_w//2 + 8}" y="{s4_y + 8}" width="45" height="18" rx="4" fill="{PURPLE}15" stroke="{PURPLE}"/>
# <text x="{s4_x + D.box_w//2 + 30}" y="{s4_y + 20}" fill="{PURPLE}" font-size="{D.f_label}" text-anchor="middle">K₉₀</text>
# <rect x="{s4_x + D.box_w//2 + 8}" y="{s4_y + 28}" width="45" height="18" rx="4" fill="{PURPLE}15" stroke="{PURPLE}"/>
# <text x="{s4_x + D.box_w//2 + 30}" y="{s4_y + 40}" fill="{PURPLE}" font-size="{D.f_label}" text-anchor="middle">K₀</text>
# ''')
    
#     y += D.box_h + D.v_gap
    
#     # ===========================================================================
#     # STEP 5: PARIS LAW - CENTERED UNDER STEP 4
#     # ===========================================================================
#     s5_x = s4_x  # Same x as s4
#     s5_y = y
    
#     layers.add_elem(_step_box(s5_x, s5_y, D.box_w, D.box_h, AMBER, "5",
#                               "Paris Law", "da/dN = f(ΔK)", D, "⑤", "Env"))
#     _arrow_v(layers, s5_x, s4_y + D.box_h, s5_y, PURPLE)
    
#     # ΔK label
#     layers.add_elem(f'''
# <rect x="{s5_x + 8}" y="{s4_y + D.box_h + 3}" width="28" height="16" rx="3" fill="{PURPLE}15" stroke="{PURPLE}"/>
# <text x="{s5_x + 22}" y="{s4_y + D.box_h + 14}" fill="{PURPLE}" font-size="{D.f_small}" text-anchor="middle">ΔK</text>
# ''')
    
#     y += D.box_h + D.v_gap
    
#     # Paris Diamond (below step 5)
#     paris_dia_y = y + D.diamond_r
#     layers.add_elem(_diamond(s5_x, paris_dia_y, D.diamond_r, "ΔK?", D))
#     _arrow_v(layers, s5_x, s5_y + D.box_h, paris_dia_y - D.diamond_r, AMBER)
    
#     # Three outcome pills
#     paris_pill_y = paris_dia_y + D.diamond_r + D.v_gap + 10
#     left_x = s5_x - D.branch_spread
#     right_x = s5_x + D.branch_spread
    
#     layers.add_elem(_outcome_pill(left_x, paris_pill_y, D.pill_w, D.pill_h, GRAY,
#                                    "< ΔKth", "da/dN=0", paris_sel == 0, D))
#     layers.add_elem(_outcome_pill(s5_x, paris_pill_y, D.pill_w, D.pill_h, AMBER,
#                                    "Stage 1", f"C₁·ΔK^{m1:.1f}", paris_sel == 1, D))
#     layers.add_elem(_outcome_pill(right_x, paris_pill_y, D.pill_w, D.pill_h, ORANGE,
#                                    "Stage 2", f"C₂·ΔK^{m2:.1f}", paris_sel == 2, D))
    
#     _split_three_way(layers, s5_x, paris_dia_y, D.diamond_r,
#                      left_x, s5_x, right_x, paris_pill_y,
#                      AMBER, paris_sel, D)
    
#     y = paris_pill_y + D.pill_h + D.v_gap
    
#     # ===========================================================================
#     # STEP 6: GROW CRACK - CENTERED UNDER PARIS CENTER PILL
#     # ===========================================================================
#     s6_x = s5_x  # Keep centered under Paris
#     s6_y = y + 15
    
#     layers.add_elem(_step_box(s6_x, s6_y, D.box_w, D.box_h, CYAN, "6",
#                               "Grow Crack", "a += Δa, c += Δc", D))
    
#     # Merge from Paris branches
#     _merge_three_way(layers, left_x, s5_x, right_x,
#                      paris_pill_y + D.pill_h, s6_x, s6_y,
#                      AMBER, paris_sel, D)
    
#     y = s6_y + D.box_h + D.v_gap
    
#     # Grow Diamond (below step 6)
#     grow_dia_y = y + D.diamond_r
#     layers.add_elem(_diamond(s6_x, grow_dia_y, D.diamond_r, "Type?", D))
#     _arrow_v(layers, s6_x, s6_y + D.box_h, grow_dia_y - D.diamond_r, CYAN)
    
#     # Two outcome pills
#     grow_pill_y = grow_dia_y + D.diamond_r + D.v_gap
#     emb_x = s6_x - D.branch_spread // 2
#     surf_x = s6_x + D.branch_spread // 2
    
#     layers.add_elem(_outcome_pill(emb_x, grow_pill_y, D.pill_w, D.pill_h, CYAN,
#                                    "EMBEDDED", "2×, p↓", grow_sel == 0, D))
#     layers.add_elem(_outcome_pill(surf_x, grow_pill_y, D.pill_w, D.pill_h, BLUE,
#                                    "SURFACE", "1×", grow_sel == 1, D))
    
#     # 2-way split
#     bar_y = grow_dia_y + D.diamond_r + (grow_pill_y - grow_dia_y - D.diamond_r) // 3
#     add_dot(layers, s6_x, grow_dia_y + D.diamond_r, CYAN)
#     layers.add_conn(line_v(s6_x, grow_dia_y + D.diamond_r + CONN_R, bar_y, CYAN), True)
    
#     lc = CYAN if grow_sel == 0 else UNSELECTED
#     layers.add_conn('\n'.join([
#         corner_dl(s6_x, bar_y, CORNER_R, lc),
#         line_h(emb_x + CORNER_R, bar_y, s6_x - CORNER_R, lc),
#         corner_ld(emb_x, bar_y, CORNER_R, lc),
#         line_v(emb_x, bar_y + CORNER_R, grow_pill_y - ARROW_H, lc),
#         arrow_down(emb_x, grow_pill_y, lc),
#     ]), grow_sel == 0)
    
#     rc = BLUE if grow_sel == 1 else UNSELECTED
#     layers.add_conn('\n'.join([
#         corner_dr(s6_x, bar_y, CORNER_R, rc),
#         line_h(s6_x + CORNER_R, bar_y, surf_x - CORNER_R, rc),
#         corner_rd(surf_x, bar_y, CORNER_R, rc),
#         line_v(surf_x, bar_y + CORNER_R, grow_pill_y - ARROW_H, rc),
#         arrow_down(surf_x, grow_pill_y, rc),
#     ]), grow_sel == 1)
    
#     y = grow_pill_y + D.pill_h + D.v_gap
#     bin_end_y = y
    
#     # ===========================================================================
#     # LOOP FOOTERS
#     # ===========================================================================
#     merge_y = y + 15
    
#     layers.add_elem(_loop_footer(70, merge_y, bin_w, CYAN, "j++ next bin", D))
    
#     for i, pos in enumerate([emb_x, surf_x]):
#         sel = (i == grow_sel)
#         c = CYAN if sel else UNSELECTED
#         add_dot(layers, pos, y, c)
#         layers.add_conn(line_v(pos, y + CONN_R, merge_y, c), sel)
    
#     y = merge_y + 28
#     inc_end_y = y
    
#     layers.add_elem(_loop_footer(55, y, inc_w, BLUE, "i++ next increment", D))
#     y += 28
    
#     layers.add_elem(f'''
# <rect x="40" y="{y}" width="{year_w}" height="24" rx="5" fill="{PURPLE}08" stroke="{PURPLE}" stroke-dasharray="4,2"/>
# <text x="55" y="{y+16}" fill="{PURPLE}" font-size="{D.f_body}">Safety: loops × blocks &lt; 5000</text>
# ''')
#     y += 32
    
#     layers.add_elem(_loop_footer(40, y, year_w, PURPLE, "year++ next year", D))
#     y += 28
#     year_end_y = y
    
#     # ===========================================================================
#     # LOOP CONTAINERS
#     # ===========================================================================
#     layers.elements.insert(0, f'''
# <rect x="65" y="{bin_y-3}" width="{bin_w+10}" height="{bin_end_y - bin_y + 20}"
#       rx="8" fill="{CYAN}02" stroke="{CYAN}" stroke-width="1.5" stroke-dasharray="6,3"/>
# ''')
    
#     layers.elements.insert(0, f'''
# <rect x="50" y="{inc_y-3}" width="{inc_w+10}" height="{inc_end_y - inc_y + 20}"
#       rx="10" fill="{BLUE}02" stroke="{BLUE}" stroke-width="1.5" stroke-dasharray="6,3"/>
# ''')
    
#     layers.elements.insert(0, f'''
# <rect x="35" y="{year_y-3}" width="{year_w+10}" height="{year_end_y - year_y + 10}"
#       rx="12" fill="{PURPLE}02" stroke="{PURPLE}" stroke-width="1.5" stroke-dasharray="6,3"/>
# ''')
    
#     # ===========================================================================
#     # RESULTS
#     # ===========================================================================
#     results_y = y + 20
#     results_w = 160
#     results_h = 50
    
#     kr_str = f'{kr:.3f}' if kr else '-'
#     lr_str = f'{lr:.3f}' if lr else '-'
    
#     layers.add_elem(f'''<g transform="translate({CENTER_X - results_w//2},{results_y})">
# <rect width="{results_w}" height="{results_h}" rx="{results_h//2}" fill="{life_color}12" stroke="{life_color}" stroke-width="2"/>
# <text x="{results_w//2}" y="20" fill="{life_color}" font-size="{D.f_title}" text-anchor="middle" font-weight="700">RESULTS</text>
# <text x="{results_w//2}" y="38" fill="#64748b" font-size="{D.f_body}" text-anchor="middle">Kr={kr_str}, Lr={lr_str}</text>
# </g>''')
    
#     _arrow_v(layers, CENTER_X, year_end_y, results_y, life_color)
    
#     return header + layers.render()


# # ===============================================================================
# # ENTRY POINT
# # ===============================================================================

# def main_loop_section(data: Dict[str, Any]) -> str:
#     """Generate main loop section with both zoom levels."""
    
#     z0 = _render_ladder(Z0, data)
#     z1 = _render_ladder(Z1, data)
    
#     return f'''
# <g class="main-loop-section" transform="translate(30, {SECTION_MAIN_LOOP_Y})">
#     <g class="zoom-1-only">{z0}</g>
#     <g class="zoom-2">{z1}</g>
# </g>
# '''













"""
Main Loop Section - Rich Educational Cards

Each step card includes:
- Z0: Compact but informative (key formula + mini visual)
- Z1: Full educational detail (formula breakdown, variable meanings, visuals)
"""

from typing import Dict, Any, List, Tuple
from dataclasses import dataclass
from .layout import (
    SECTION_MAIN_LOOP_Y, INPUT_COL_SPACING,
    GAP, CORNER_R, CONN_R, ARROW_H, PAD,
)
from .flow import (
    BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY, ORANGE, UNSELECTED, TEAL,
    Layers, line_v, line_h, arrow_down, arrow_right, arrow_left,
    corner_dr, corner_dl, corner_rd, corner_ld,
)
from .input_helpers import add_dot, split_n_to_positions, render_diamond, merge2_to_arrow, split2_sym, merge2_sym, merge_n_from_positions
from .results_section import _results_cards, get_life_color, results_pill
from .common import LadderDims, Z0, Z1
# ===============================================================================
# LAYOUT CONSTANTS
# ===============================================================================

TOTAL_WIDTH = 6 * INPUT_COL_SPACING


# @dataclass
# class LadderDims:
#     """Dimensions for ladder flowchart."""
#     # Card sizes - Z1 much taller for detail
#     box_w: int
#     box_h: int
    
#     pill_w: int
#     pill_h: int
#     diamond_r: int
    
#     step_offset: int
#     v_gap: int
#     h_gap: int
#     exit_gap: int
#     branch_spread: int
    
#     loop_pad: int
#     loop_hdr_h: int
    
#     f_title: int
#     f_body: int
#     f_label: int
#     f_small: int
#     f_tiny: int


# Z0 = LadderDims(
#     box_w=200, box_h=90,      # Taller for more content
#     pill_w=80, pill_h=36,
#     diamond_r=24,
#     step_offset=70, 
#     v_gap=22,
#     h_gap=20,
#     exit_gap=60,
#     branch_spread=100,
#     loop_pad=12, loop_hdr_h=24,
#     f_title=10, f_body=8, f_label=7, f_small=6, f_tiny=5
# )

# Z1 = LadderDims(
#     box_w=280, box_h=160,     # Much taller for full detail
#     pill_w=100, pill_h=45,
#     diamond_r=30,
#     step_offset=90, 
#     v_gap=28,
#     h_gap=25,
#     exit_gap=75,
#     branch_spread=130,
#     loop_pad=16, loop_hdr_h=30,
#     f_title=11, f_body=9, f_label=8, f_small=7, f_tiny=6
# )


# ===============================================================================
# MINI VISUALIZATIONS FOR CARDS
# ===============================================================================

def _mini_histogram_visual(x: int, y: int, w: int, h: int, D: LadderDims) -> str:
    """Mini histogram bars showing stress bins."""
    bar_w = max(3, (w - 10) // 10)
    heights = [0.2, 0.4, 0.7, 1.0, 0.9, 0.6, 0.4, 0.2, 0.1]
    
    bars = ''.join([
        f'<rect x="{x + 5 + i*(bar_w+2)}" y="{y + h - 5 - int((h-10)*ht)}" '
        f'width="{bar_w}" height="{int((h-10)*ht)}" rx="1" fill="{AMBER}80"/>'
        for i, ht in enumerate(heights)
    ])
    
    return f'''<g>
<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{AMBER}08" stroke="{AMBER}40"/>
{bars}
<text x="{x+w//2}" y="{y+h-2}" fill="{AMBER}" font-size="{D.f_tiny}" text-anchor="middle">stress bins</text>
</g>'''


def _mini_fad_visual(x: int, y: int, w: int, h: int, kr: float, lr: float, 
                     safe: bool, D: LadderDims) -> str:
    """Mini FAD curve with point."""
    # Curve points
    pts = []
    for i in range(10):
        lr_pt = i * 0.12
        kr_pt = (1 - 0.14 * lr_pt**2) * (0.3 + 0.7 / (1 + 0.5 * lr_pt**6))
        px = x + 5 + int(lr_pt * (w - 10) / 1.2)
        py = y + h - 8 - int(kr_pt * (h - 15))
        pts.append(f"{px},{py}")
    
    # Point position
    pt_x = x + 5 + int((lr or 0.5) * (w - 10) / 1.2)
    pt_y = y + h - 8 - int((kr or 0.5) * (h - 15))
    pt_c = GREEN if safe else RED
    
    return f'''<g>
<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{GREEN}08" stroke="{GREEN}40"/>
<polyline points="{' '.join(pts)}" fill="none" stroke="{GREEN}" stroke-width="1.5"/>
<circle cx="{pt_x}" cy="{pt_y}" r="4" fill="{pt_c}"/>
<text x="{x+4}" y="{y+10}" fill="#64748b" font-size="{D.f_tiny}">Kr</text>
<text x="{x+w-8}" y="{y+h-2}" fill="#64748b" font-size="{D.f_tiny}">Lr</text>
</g>'''


def _mini_geometry_visual(x: int, y: int, w: int, h: int, a: float, B: float,
                          a_c: float, D: LadderDims) -> str:
    """Mini wall cross-section with crack."""
    wall_w = w - 20
    wall_h = h - 12
    crack_h = min(int(wall_h * a / B), wall_h - 2) if B > 0 else 10
    ratio = a / B if B > 0 else 0
    c = GREEN if ratio < 0.8 else (AMBER if ratio < 1.0 else RED)
    
    return f'''<g>
<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{ORANGE}08" stroke="{ORANGE}40"/>
<rect x="{x+10}" y="{y+6}" width="{wall_w}" height="{wall_h}" rx="2" fill="#e2e8f0" stroke="#94a3b8"/>
<rect x="{x+10}" y="{y+6}" width="{wall_w//4}" height="{crack_h}" fill="{RED}50"/>
<text x="{x+14}" y="{y+6+crack_h//2+3}" fill="{RED}" font-size="{D.f_tiny}" font-weight="600">a</text>
<circle cx="{x+w-12}" cy="{y+12}" r="4" fill="{c}"/>
</g>'''


def _mini_k_factors_visual(x: int, y: int, w: int, h: int, D: LadderDims) -> str:
    """Mini K factor multiplication chain."""
    factors = ["M", "fw", "kt", "Mk", "Mm"]
    fw = (w - 15) // len(factors)
    
    chain = ''.join([
        f'<rect x="{x+5+i*(fw+2)}" y="{y+8}" width="{fw}" height="14" rx="2" fill="{PURPLE}20" stroke="{PURPLE}60"/>'
        f'<text x="{x+5+i*(fw+2)+fw//2}" y="{y+18}" fill="{PURPLE}" font-size="{D.f_tiny}" text-anchor="middle">{f}</text>'
        for i, f in enumerate(factors)
    ])
    
    return f'''<g>
<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{PURPLE}08" stroke="{PURPLE}40"/>
{chain}
<text x="{x+w//2}" y="{y+h-3}" fill="#64748b" font-size="{D.f_tiny}" text-anchor="middle">× σ × √πa</text>
</g>'''


def _mini_paris_curve_visual(x: int, y: int, w: int, h: int, regime: int, D: LadderDims) -> str:
    """Mini Paris law curve showing 3 regimes."""
    # S-curve approximation
    pts = []
    for i in range(15):
        dk = i / 14
        if dk < 0.2:
            dadn = 0.05
        elif dk < 0.6:
            dadn = 0.1 + (dk - 0.2) * 1.5
        else:
            dadn = 0.7 + (dk - 0.6) * 0.5
        px = x + 5 + int(dk * (w - 10))
        py = y + h - 8 - int(dadn * (h - 15))
        pts.append(f"{px},{py}")
    
    # Regime highlight
    r_colors = [GRAY, AMBER, ORANGE]
    r_x = [x + 5, x + 5 + (w-10)//3, x + 5 + 2*(w-10)//3]
    r_w = (w - 10) // 3
    
    highlight = f'<rect x="{r_x[regime]}" y="{y+5}" width="{r_w}" height="{h-10}" rx="2" fill="{r_colors[regime]}20"/>'
    
    return f'''<g>
<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{AMBER}08" stroke="{AMBER}40"/>
{highlight}
<polyline points="{' '.join(pts)}" fill="none" stroke="{AMBER}" stroke-width="1.5"/>
</g>'''


def _mini_crack_growth_visual(x: int, y: int, w: int, h: int, embedded: bool, D: LadderDims) -> str:
    """Mini crack growth direction visualization."""
    mid_x = x + w // 2
    mid_y = y + h // 2
    
    if embedded:
        # Two-way arrows
        arrows = f'''
<path d="M{mid_x-15} {mid_y} L{mid_x-25} {mid_y-5} L{mid_x-25} {mid_y+5} Z" fill="{CYAN}"/>
<path d="M{mid_x+15} {mid_y} L{mid_x+25} {mid_y-5} L{mid_x+25} {mid_y+5} Z" fill="{CYAN}"/>
<ellipse cx="{mid_x}" cy="{mid_y}" rx="12" ry="6" fill="{RED}60"/>
'''
        label = "2× growth"
    else:
        # One-way arrow
        arrows = f'''
<path d="M{mid_x+10} {mid_y} L{mid_x+25} {mid_y-5} L{mid_x+25} {mid_y+5} Z" fill="{CYAN}"/>
<path d="M{mid_x-20} {mid_y-8} L{mid_x} {mid_y} L{mid_x-20} {mid_y+8} Z" fill="{RED}60"/>
'''
        label = "1× growth"
    
    return f'''<g>
<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{CYAN}08" stroke="{CYAN}40"/>
<rect x="{x+8}" y="{y+8}" width="{w-16}" height="{h-20}" rx="2" fill="#e2e8f0"/>
{arrows}
<text x="{x+w//2}" y="{y+h-3}" fill="{CYAN}" font-size="{D.f_tiny}" text-anchor="middle">{label}</text>
</g>'''


# ===============================================================================
# RICH STEP CARDS
# ===============================================================================

def _step1_histogram(x: int, y: int, D: LadderDims, data: Dict[str, Any]) -> Tuple[str, int, Dict]:
    """
    Step 1: Get Histogram
    """
    w = D.box_w
    hdr = 26
    PAD = 12 
    n_bins = data.get('n_bins', 87)
    increments = data.get('increments', 100)
    blocks = data.get('blocks', 1)
    
    if D == Z0:
        # Compact but informative
        h = 140
        
        # Mini histogram visual - aligned with separator line
        hist_w, hist_h = 60, 48
        hist_x = w - hist_w - 12  # Align right edge with line end
        hist_y = hdr + 12
        
        bar_heights = [0.15, 0.3, 0.5, 0.75, 1.0, 0.85, 0.6, 0.35, 0.2]
        bar_w = 5
        gap = 1
        total_bars_w = len(bar_heights) * (bar_w + gap)
        bar_start_x = hist_x + (hist_w - total_bars_w) // 2
        
        bars = ''.join([
            f'<rect x="{bar_start_x + i*(bar_w+gap)}" y="{hist_y + 4 + hist_h - 16 - int((hist_h-20)*ht)}" '
            f'width="{bar_w}" height="{int((hist_h-20)*ht)}" rx="1" fill="{AMBER}90"/>'
            for i, ht in enumerate(bar_heights)
        ])
        
        content = f'''
<!-- Mini histogram visual -->
<rect x="{hist_x}" y="{hist_y}" width="{hist_w}" height="{hist_h}" rx="4" fill="{AMBER}08" stroke="{AMBER}40"/>
{bars}
<text x="{hist_x + hist_w//2}" y="{hist_y + hist_h - 4}" fill="{AMBER}" font-size="{D.f_small}" text-anchor="middle">{n_bins} bins</text>

<!-- Variables list -->
<text x="12" y="{hdr + 16}" fill="#334155" font-size="{D.f_body}" font-weight="600">Read from bin[j]:</text>

<text x="12" y="{hdr + 32}" fill="{AMBER}" font-size="{D.f_body}" font-weight="600">σₘ</text>
<text x="28" y="{hdr + 32}" fill="#64748b" font-size="{D.f_small}">membrane stress (MPa)</text>

<text x="12" y="{hdr + 46}" fill="{AMBER}" font-size="{D.f_body}" font-weight="600">σᵦ</text>
<text x="28" y="{hdr + 46}" fill="#64748b" font-size="{D.f_small}">bending stress (MPa)</text>

<text x="12" y="{hdr + 60}" fill="{AMBER}" font-size="{D.f_body}" font-weight="600">N</text>
<text x="28" y="{hdr + 60}" fill="#64748b" font-size="{D.f_small}">cycles at this level</text>

<line x1="12" y1="{hdr + 72}" x2="{w - 12}" y2="{hdr + 72}" stroke="#e2e8f0"/>

<text x="12" y="{hdr + 88}" fill="{AMBER}" font-size="{D.f_body}" font-weight="600">dN</text>
<text x="32" y="{hdr + 88}" fill="#64748b" font-size="{D.f_small}">= N / (inc × blk)</text>

<text x="12" y="{hdr + 104}" fill="#94a3b8" font-size="{D.f_tiny}">cycles per sub-step</text>
'''
        
    else:
        # Expanded with full explanations
        h = 275
        
        # Gray box dimensions (defined first so histogram can align)
        box_x = 12
        box_y = hdr + 26
        box_w = w - 24
        box_h = 105
        
        # Histogram visual - aligned with gray box left edge
        hist_w, hist_h = 65, 50
        hist_x = box_x + box_w - hist_w - 8  # Inside gray box, right side
        hist_y = box_y + 8
        
        bar_heights = [0.1, 0.2, 0.35, 0.55, 0.8, 1.0, 0.9, 0.7, 0.45, 0.25, 0.12]
        bar_w = 4
        gap = 1
        total_bars_w = len(bar_heights) * (bar_w + gap)
        bar_start_x = hist_x + (hist_w - total_bars_w) // 2
        
        bars = ''.join([
            f'<rect x="{bar_start_x + i*(bar_w+gap)}" y="{hist_y + 4 + hist_h - 22 - int((hist_h-26)*ht)}" '
            f'width="{bar_w}" height="{int((hist_h-26)*ht)}" rx="1" fill="{AMBER}90"/>'
            for i, ht in enumerate(bar_heights)
        ])
        
        content = f'''
<!-- Section: Read from histogram -->
<text x="12" y="{hdr + 18}" fill="#334155" font-size="{D.f_body}" font-weight="600">Read stress spectrum bin[j]:</text>

<!-- Gray box containing variables + histogram -->
<rect x="{box_x}" y="{box_y}" width="{box_w}" height="{box_h}" rx="5" fill="#f8fafc" stroke="#e2e8f0"/>

<!-- Histogram inside gray box -->
<rect x="{hist_x}" y="{hist_y}" width="{hist_w}" height="{hist_h + 22}" rx="4" fill="{AMBER}10" stroke="{AMBER}50"/>
{bars}
<text x="{hist_x + hist_w//2}" y="{hist_y + hist_h + 4}" fill="{AMBER}" font-size="{D.f_small}" text-anchor="middle" font-weight="500">Rainflow</text>
<text x="{hist_x + hist_w//2}" y="{hist_y + hist_h + 16}" fill="#64748b" font-size="{D.f_tiny}" text-anchor="middle">{n_bins} stress bins</text>

<!-- Variables -->
<text x="20" y="{box_y + 18}" fill="{AMBER}" font-size="{D.f_body}" font-weight="700">σₘ</text>
<text x="38" y="{box_y + 18}" fill="#334155" font-size="{D.f_body}">Membrane stress range</text>
<text x="20" y="{box_y + 32}" fill="#94a3b8" font-size="{D.f_tiny}">Axial/hoop stress from pressure (MPa)</text>

<text x="20" y="{box_y + 50}" fill="{AMBER}" font-size="{D.f_body}" font-weight="700">σᵦ</text>
<text x="38" y="{box_y + 50}" fill="#334155" font-size="{D.f_body}">Bending stress range</text>
<text x="20" y="{box_y + 64}" fill="#94a3b8" font-size="{D.f_tiny}">Through-wall gradient from bending (MPa)</text>

<text x="20" y="{box_y + 82}" fill="{AMBER}" font-size="{D.f_body}" font-weight="700">N</text>
<text x="38" y="{box_y + 82}" fill="#334155" font-size="{D.f_body}">Cycle count</text>
<text x="20" y="{box_y + 96}" fill="#94a3b8" font-size="{D.f_tiny}">How many times this stress level occurs</text>

<!-- Section: Incremental cycles -->
<text x="12" y="{hdr + 148}" fill="#334155" font-size="{D.f_body}" font-weight="600">Incremental cycles (dN):</text>

<rect x="12" y="{hdr + 156}" width="{w - 24}" height="48" rx="5" fill="{AMBER}08" stroke="{AMBER}40"/>

<text x="20" y="{hdr + 178}" fill="{AMBER}" font-size="{D.f_body + 2}" font-weight="700">dN = N / (increments × blocks)</text>
<text x="20" y="{hdr + 194}" fill="#64748b" font-size="{D.f_small}">= N / ({increments} × {blocks}) cycles per sub-step</text>

<text x="12" y="{hdr + 222}" fill="#64748b" font-size="{D.f_small}">Breaks large cycle counts into small integration steps</text>
<text x="12" y="{hdr + 238}" fill="#94a3b8" font-size="{D.f_tiny}">Ensures accurate crack growth even for high-cycle bins</text>
'''
    
    # Input source label
    input_svg = f'''
<rect x="{-58}" y="{h//2 - 14}" width="50" height="28" rx="4" fill="{AMBER}10" stroke="{AMBER}" stroke-dasharray="3,2"/>
<text x="{-33}" y="{h//2 - 2}" fill="{AMBER}" font-size="{D.f_label}" text-anchor="middle" font-weight="600">Col ⑥</text>
<text x="{-33}" y="{h//2 + 10}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">Histo</text>
<line x1="-8" y1="{h//2}" x2="0" y2="{h//2}" stroke="{AMBER}" stroke-dasharray="2,2"/>
'''
    
    svg = f'''<g transform="translate({x - w//2},{y})">
{input_svg}
<rect width="{w}" height="{h}" rx="10" fill="white" stroke="{AMBER}" stroke-width="2" filter="url(#shadow)"/>
<rect width="{w}" height="{hdr}" rx="10" fill="{AMBER}"/>
<rect y="{hdr-10}" width="{w}" height="10" fill="{AMBER}"/>
<circle cx="18" cy="{hdr//2}" r="10" fill="white"/>
<text x="18" y="{hdr//2+4}" fill="{AMBER}" font-size="{D.f_title}" text-anchor="middle" font-weight="700">1</text>
<text x="{w//2+10}" y="{hdr//2+4}" fill="white" font-size="{D.f_title}" text-anchor="middle" font-weight="600">Get Histogram</text>
{content}
</g>'''
    

    anchors = {
        'histogram_right': w - PAD,
        'histogram_cy': h // 2,
    }
    
    return svg, h, anchors



# def _step2_fad(x: int, y: int, D: LadderDims, data: Dict[str, Any]) -> Tuple[str, int]:
#     """
#     Step 2: FAD Check
    
#     Code reference:
#         Kr = Ki / self.Kmat_mpa_sqrt_mm
#         Lr = sigma_ref_scf / self.sigma_y
#         is_safe = self.fad_calculator.is_point_safe(Lr_lim, Kr_lim)
        
#     CRITICAL: Uses STATIC Pm₀=444 MPa, NOT histogram stresses!
#     """
#     w = D.box_w
#     hdr = 26
#     kr = data.get('final_kr', 0.65)
#     lr = data.get('final_lr', 0.72)
#     is_safe = kr < 0.95 if kr else True
    
#     if D == Z0:
#         h = 95
#         content = f'''
# <rect x="10" y="{hdr+6}" width="{w-20}" height="18" rx="3" fill="#fef3c7" stroke="#f59e0b"/>
# <text x="{w//2}" y="{hdr+18}" fill="#92400e" font-size="{D.f_small}" text-anchor="middle" font-weight="600">! Uses STATIC Pm₀=444 MPa</text>

# <text x="15" y="{hdr+40}" fill="{GREEN}" font-size="{D.f_body}" font-weight="600">Kr</text>
# <text x="35" y="{hdr+40}" fill="#64748b" font-size="{D.f_small}">= K / Kmat</text>
# <text x="15" y="{hdr+54}" fill="{GREEN}" font-size="{D.f_body}" font-weight="600">Lr</text>
# <text x="35" y="{hdr+54}" fill="#64748b" font-size="{D.f_small}">= σref / σy</text>
# '''
#         visual = _mini_fad_visual(w - 50, hdr + 32, 40, 35, kr, lr, is_safe, D)
        
#     else:
#         h = 175
#         content = f'''
# <rect x="10" y="{hdr+6}" width="{w-20}" height="22" rx="4" fill="#fef3c7" stroke="#f59e0b"/>
# <text x="{w//2}" y="{hdr+20}" fill="#92400e" font-size="{D.f_body}" text-anchor="middle" font-weight="600">! Uses STATIC Pm₀=444 MPa, Pb₀=0</text>

# <text x="12" y="{hdr+45}" fill="#334155" font-size="{D.f_body}" font-weight="600">Failure Assessment Diagram check:</text>

# <rect x="12" y="{hdr+52}" width="{w//2-18}" height="42" rx="4" fill="{GREEN}08" stroke="{GREEN}40"/>
# <text x="20" y="{hdr+68}" fill="{GREEN}" font-size="{D.f_body+1}" font-weight="700">Kr = K / Kmat</text>
# <text x="20" y="{hdr+84}" fill="#64748b" font-size="{D.f_small}">fracture ratio</text>

# <rect x="{w//2+6}" y="{hdr+52}" width="{w//2-18}" height="42" rx="4" fill="{GREEN}08" stroke="{GREEN}40"/>
# <text x="{w//2+14}" y="{hdr+68}" fill="{GREEN}" font-size="{D.f_body+1}" font-weight="700">Lr = σref / σy</text>
# <text x="{w//2+14}" y="{hdr+84}" fill="#64748b" font-size="{D.f_small}">load ratio</text>

# <text x="12" y="{hdr+112}" fill="#64748b" font-size="{D.f_small}">Point must be INSIDE FAD curve</text>
# <text x="12" y="{hdr+128}" fill="#94a3b8" font-size="{D.f_tiny}">σref = reference stress (from P.102/104/106)</text>
# <text x="12" y="{hdr+142}" fill="#94a3b8" font-size="{D.f_tiny}">Kmat = material fracture toughness</text>
# '''
#         visual = _mini_fad_visual(w - 70, hdr + 100, 55, 45, kr, lr, is_safe, D)
    
#     input_svg = f'''
# <rect x="{-58}" y="{h//2-14}" width="50" height="28" rx="4" fill="{GREEN}10" stroke="{GREEN}" stroke-dasharray="3,2"/>
# <text x="{-33}" y="{h//2-2}" fill="{GREEN}" font-size="{D.f_label}" text-anchor="middle" font-weight="600">Col ①</text>
# <text x="{-33}" y="{h//2+10}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">Weld</text>
# <line x1="-8" y1="{h//2}" x2="0" y2="{h//2}" stroke="{GREEN}" stroke-dasharray="2,2"/>
# '''
    
#     svg = f'''<g transform="translate({x - w//2},{y})">
# {input_svg}
# <rect width="{w}" height="{h}" rx="10" fill="white" stroke="{GREEN}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="{w}" height="{hdr}" rx="10" fill="{GREEN}"/>
# <rect y="{hdr-10}" width="{w}" height="10" fill="{GREEN}"/>
# <circle cx="18" cy="{hdr//2}" r="10" fill="white"/>
# <text x="18" y="{hdr//2+4}" fill="{GREEN}" font-size="{D.f_title}" text-anchor="middle" font-weight="700">2</text>
# <text x="{w//2+10}" y="{hdr//2+4}" fill="white" font-size="{D.f_title}" text-anchor="middle" font-weight="600">FAD Check</text>
# {content}
# {visual}
# </g>'''
    
#     return svg, h



# def _step2_fad(x: int, y: int, D: LadderDims, data: Dict[str, Any]) -> Tuple[str, int]:
#     """
#     Step 2: FAD Check - Complete flowchart with 5 location branches
#     """
#     w = D.box_w
#     hdr = 26
    
#     # Extract data
#     kr = data.get('final_kr', 0.65)
#     lr = data.get('final_lr', 0.72)
#     sigma_y = data.get('sigma_y', 448)
#     sigma_u = data.get('sigma_u', 531)
#     kmat = data.get('kmat', 3162)
#     kt = data.get('kt', 1.0)
#     crack_location = data.get('crack_location', 'EXTERNAL')
#     is_safe = kr < 0.95 if kr else True
    
#     # Location index for highlighting (0=EXT, 1=INT, 2=EMB, 3=PLT, 4=EPL)
#     loc_map = {'EXTERNAL': 0, 'INTERNAL': 1, 'EMBEDDED': 2, 'PLATE': 3, 'EDGE_PLATE': 4}
#     loc_idx = loc_map.get(crack_location, 0)
    
#     # Location data
#     locations = [
#         {'id': 'EXT', 'name': 'EXTERNAL', 'sref': 'P.102', 'k': 'M.4.2'},
#         {'id': 'INT', 'name': 'INTERNAL', 'sref': 'P.104', 'k': 'M.4.3'},
#         {'id': 'EMB', 'name': 'EMBEDDED', 'sref': 'P.106', 'k': 'M.5'},
#         {'id': 'PLT', 'name': 'PLATE', 'sref': 'P.9', 'k': 'M.3'},
#         {'id': 'EPL', 'name': 'EDGE_PLATE', 'sref': 'P.9', 'k': 'M.3'},
#     ]
    
#     if D == Z0:
#         # ===================================================================
#         # Z0: COMPACT FLOWCHART (~220px)
#         # ===================================================================
#         h = 220
        
#         # Location pill helper
#         def loc_pill_z0(lx: int, ly: int, loc: dict, selected: bool) -> str:
#             pw, ph = 36, 32
#             fill = f'{GREEN}20' if selected else '#f8fafc'
#             stroke = GREEN if selected else '#e2e8f0'
#             tc = GREEN if selected else '#94a3b8'
#             sw = '1.5' if selected else '1'
#             opacity = '1' if selected else '0.5'
#             check = f'<circle cx="{lx+pw-6}" cy="{ly+6}" r="3" fill="{GREEN}"/>' if selected else ''
#             return f'''<g opacity="{opacity}">
# <rect x="{lx}" y="{ly}" width="{pw}" height="{ph}" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
# <text x="{lx+pw//2}" y="{ly+12}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">{loc['id']}</text>
# <text x="{lx+pw//2}" y="{ly+22}" fill="{tc}90" font-size="5" text-anchor="middle">{loc['sref']}</text>
# <text x="{lx+pw//2}" y="{ly+29}" fill="{tc}90" font-size="5" text-anchor="middle">{loc['k']}</text>
# {check}
# </g>'''
        
#         # Mini FAD curve
#         fad_x, fad_y = w - 62, hdr + 140
#         fad_w, fad_h = 52, 40
        
#         fad_pts = []
#         for i in range(12):
#             lr_pt = i * 0.11
#             kr_pt = (1 - 0.14 * lr_pt**2) * (0.3 + 0.7 / (1 + 0.5 * lr_pt**6))
#             px = fad_x + 5 + int(lr_pt * (fad_w - 10) / 1.2)
#             py = fad_y + fad_h - 6 - int(kr_pt * (fad_h - 12))
#             fad_pts.append(f"{px},{py}")
        
#         pt_x = fad_x + 5 + int((lr or 0.5) * (fad_w - 10) / 1.2)
#         pt_y = fad_y + fad_h - 6 - int((kr or 0.5) * (fad_h - 12))
#         pt_c = GREEN if is_safe else RED
        
#         # Calculate pill positions
#         pill_w = 36
#         pill_gap = 4
#         total_pills_w = 5 * pill_w + 4 * pill_gap
#         pills_start_x = (w - total_pills_w) // 2
        
#         content = f'''
# <!-- Warning banner -->
# <rect x="10" y="{hdr+6}" width="{w-20}" height="18" rx="4" fill="#fef3c7" stroke="#f59e0b"/>
# <text x="{w//2}" y="{hdr+18}" fill="#92400e" font-size="{D.f_small}" text-anchor="middle" font-weight="600">! STATIC: Pm₀=444 MPa, Pb₀=0</text>

# <!-- Static loads box -->
# <rect x="10" y="{hdr+30}" width="{w-20}" height="22" rx="4" fill="#f8fafc" stroke="#e2e8f0"/>
# <text x="{w//2}" y="{hdr+44}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">Pm₀, Pb₀ (static) + a, c (crack) + geometry</text>

# <!-- Arrow down -->
# <line x1="{w//2}" y1="{hdr+52}" x2="{w//2}" y2="{hdr+60}" stroke="#94a3b8" stroke-width="1.5"/>
# <polygon points="{w//2},{hdr+66} {w//2-4},{hdr+60} {w//2+4},{hdr+60}" fill="#94a3b8"/>

# <!-- Location diamond -->
# <g transform="translate({w//2},{hdr+78})">
# <g transform="rotate(45)">
# <rect x="-14" y="-14" width="28" height="28" rx="3" fill="#fef3c7" stroke="{AMBER}" stroke-width="1.5"/>
# </g>
# <text y="4" fill="#92400e" font-size="{D.f_small}" text-anchor="middle" font-weight="600">Loc?</text>
# </g>

# <!-- 5-way split lines -->
# <line x1="{w//2}" y1="{hdr+92}" x2="{w//2}" y2="{hdr+100}" stroke="{AMBER}" stroke-width="1.5"/>
# <line x1="{pills_start_x + pill_w//2}" y1="{hdr+100}" x2="{pills_start_x + 4*(pill_w+pill_gap) + pill_w//2}" y2="{hdr+100}" stroke="{AMBER}" stroke-width="1.5"/>

# <!-- Vertical lines to each pill -->
# <line x1="{pills_start_x + pill_w//2}" y1="{hdr+100}" x2="{pills_start_x + pill_w//2}" y2="{hdr+106}" stroke="{AMBER if loc_idx==0 else UNSELECTED}" stroke-width="1.5"/>
# <line x1="{pills_start_x + pill_w + pill_gap + pill_w//2}" y1="{hdr+100}" x2="{pills_start_x + pill_w + pill_gap + pill_w//2}" y2="{hdr+106}" stroke="{AMBER if loc_idx==1 else UNSELECTED}" stroke-width="1.5"/>
# <line x1="{pills_start_x + 2*(pill_w + pill_gap) + pill_w//2}" y1="{hdr+100}" x2="{pills_start_x + 2*(pill_w + pill_gap) + pill_w//2}" y2="{hdr+106}" stroke="{AMBER if loc_idx==2 else UNSELECTED}" stroke-width="1.5"/>
# <line x1="{pills_start_x + 3*(pill_w + pill_gap) + pill_w//2}" y1="{hdr+100}" x2="{pills_start_x + 3*(pill_w + pill_gap) + pill_w//2}" y2="{hdr+106}" stroke="{AMBER if loc_idx==3 else UNSELECTED}" stroke-width="1.5"/>
# <line x1="{pills_start_x + 4*(pill_w + pill_gap) + pill_w//2}" y1="{hdr+100}" x2="{pills_start_x + 4*(pill_w + pill_gap) + pill_w//2}" y2="{hdr+106}" stroke="{AMBER if loc_idx==4 else UNSELECTED}" stroke-width="1.5"/>

# <!-- Location pills -->
# {loc_pill_z0(pills_start_x, hdr+106, locations[0], loc_idx==0)}
# {loc_pill_z0(pills_start_x + pill_w + pill_gap, hdr+106, locations[1], loc_idx==1)}
# {loc_pill_z0(pills_start_x + 2*(pill_w + pill_gap), hdr+106, locations[2], loc_idx==2)}
# {loc_pill_z0(pills_start_x + 3*(pill_w + pill_gap), hdr+106, locations[3], loc_idx==3)}
# {loc_pill_z0(pills_start_x + 4*(pill_w + pill_gap), hdr+106, locations[4], loc_idx==4)}

# <!-- Merge and results -->
# <text x="12" y="{hdr+152}" fill="#64748b" font-size="{D.f_small}">σref -> ×kt -> Lr = σref·kt/σy</text>
# <text x="12" y="{hdr+166}" fill="#64748b" font-size="{D.f_small}">K ---------> Kr = K/Kmat</text>

# <!-- FAD curve -->
# <rect x="{fad_x}" y="{fad_y}" width="{fad_w}" height="{fad_h}" rx="4" fill="{GREEN}08" stroke="{GREEN}50"/>
# <polyline points="{' '.join(fad_pts)}" fill="none" stroke="{GREEN}" stroke-width="1.5"/>
# <circle cx="{pt_x}" cy="{pt_y}" r="3" fill="{pt_c}"/>
# <text x="{fad_x+fad_w//2}" y="{fad_y+fad_h+10}" fill="#64748b" font-size="{D.f_tiny}" text-anchor="middle">FAD Check</text>

# <!-- Safe indicator -->
# <text x="12" y="{hdr+186}" fill="{'#22c55e' if is_safe else '#ef4444'}" font-size="{D.f_small}" font-weight="600">{'OK Safe: inside curve' if is_safe else 'X Fail: outside curve'}</text>
# '''
        
#     else:
#         # ===================================================================
#         # Z1: FULL DETAILED FLOWCHART (~700px)
#         # ===================================================================
#         h = 750
        
#         # Sub-card helper
#         def sub_card(sx: int, sy: int, sw: int, sh: int, 
#                     color: str, num: str, title: str) -> str:
#             return f'''<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="6" fill="white" stroke="{color}" stroke-width="1.5"/>
# <rect x="{sx}" y="{sy}" width="{sw}" height="22" rx="6" fill="{color}"/>
# <rect x="{sx}" y="{sy+16}" width="{sw}" height="6" fill="{color}"/>
# <text x="{sx+12}" y="{sy+15}" fill="white" font-size="{D.f_body}" font-weight="700">{num}</text>
# <text x="{sx+32}" y="{sy+15}" fill="white" font-size="{D.f_body}" font-weight="500">{title}</text>'''
        
#         # Location detail card helper
#         def loc_detail_card(lx: int, ly: int, lw: int, loc: dict, idx: int, selected: bool) -> str:
#             fill = f'{GREEN}08' if selected else '#fafafa'
#             stroke = GREEN if selected else '#e2e8f0'
#             sw = '2' if selected else '1'
#             opacity = '1' if selected else '0.4'
#             tc = '#334155' if selected else '#94a3b8'
#             hc = GREEN if selected else '#94a3b8'
            
#             # Location-specific details
#             details = {
#                 0: {  # EXTERNAL
#                     'desc': 'Outer surface crack on cylinder OD',
#                     'sref_note': 'Uses outer radius, hoop stress at OD',
#                     'k_note': 'Curved surface, bulging factor M',
#                     'mk': 'Yes (weld)',
#                     'special': 'ri for curvature correction'
#                 },
#                 1: {  # INTERNAL
#                     'desc': 'Inner surface crack on cylinder ID',
#                     'sref_note': 'Uses inner radius, higher stress at ID',
#                     'k_note': 'Different curvature than external',
#                     'mk': 'Yes (weld)',
#                     'special': 'ri for curvature correction'
#                 },
#                 2: {  # EMBEDDED
#                     'desc': 'Buried crack within wall thickness',
#                     'sref_note': 'Uses embedment depth p',
#                     'k_note': 'Elliptical buried crack',
#                     'mk': 'No (Mk=1.0)',
#                     'special': 'p decreases, 2× growth rate'
#                 },
#                 3: {  # PLATE
#                     'desc': 'Surface crack in flat plate',
#                     'sref_note': 'Flat geometry, simpler stress',
#                     'k_note': 'No bulging (M=1.0)',
#                     'mk': 'Yes (weld)',
#                     'special': 'No curvature effects'
#                 },
#                 4: {  # EDGE_PLATE
#                     'desc': 'Edge crack in flat plate',
#                     'sref_note': 'Flat geometry, edge boundary',
#                     'k_note': 'Higher K due to free edge',
#                     'mk': 'Yes (weld)',
#                     'special': 'Free edge stress concentration'
#                 },
#             }
#             d = details[idx]
            
#             check = f'''<circle cx="{lx+lw-12}" cy="{ly+12}" r="6" fill="{GREEN}"/>
# <text x="{lx+lw-12}" y="{ly+15}" fill="white" font-size="8" text-anchor="middle" font-weight="700">OK</text>''' if selected else ''
            
#             return f'''<g opacity="{opacity}">
# <rect x="{lx}" y="{ly}" width="{lw}" height="95" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
# {check}

# <!-- Header -->
# <text x="{lx+8}" y="{ly+14}" fill="{hc}" font-size="{D.f_body}" font-weight="700">{loc['name']}</text>
# <text x="{lx+8}" y="{ly+26}" fill="{tc}" font-size="{D.f_tiny}">{d['desc']}</text>

# <!-- σref info -->
# <text x="{lx+8}" y="{ly+42}" fill="{PURPLE}" font-size="{D.f_small}" font-weight="600">σref: {loc['sref']}</text>
# <text x="{lx+8}" y="{ly+52}" fill="{tc}" font-size="{D.f_tiny}">{d['sref_note']}</text>

# <!-- K info -->
# <text x="{lx+8}" y="{ly+66}" fill="{BLUE}" font-size="{D.f_small}" font-weight="600">K: {loc['k']}</text>
# <text x="{lx+8}" y="{ly+76}" fill="{tc}" font-size="{D.f_tiny}">{d['k_note']}</text>

# <!-- Mk and special -->
# <text x="{lx+8}" y="{ly+90}" fill="{tc}" font-size="{D.f_tiny}">Mk: {d['mk']} | {d['special']}</text>
# </g>'''
        
#         # FAD curve (larger)
#         fad_x, fad_y = w - 100, hdr + 610
#         fad_w, fad_h = 85, 65
        
#         fad_pts = []
#         for i in range(15):
#             lr_pt = i * 0.09
#             kr_pt = (1 - 0.14 * lr_pt**2) * (0.3 + 0.7 / (1 + 0.5 * lr_pt**6))
#             px = fad_x + 8 + int(lr_pt * (fad_w - 16) / 1.2)
#             py = fad_y + fad_h - 10 - int(kr_pt * (fad_h - 20))
#             fad_pts.append(f"{px},{py}")
        
#         pt_x = fad_x + 8 + int((lr or 0.5) * (fad_w - 16) / 1.2)
#         pt_y = fad_y + fad_h - 10 - int((kr or 0.5) * (fad_h - 20))
#         pt_c = GREEN if is_safe else RED
        
#         lr_max = (sigma_y + sigma_u) / (2 * sigma_y) if sigma_y > 0 else 1.0
        
#         # Card widths for location details (2 per row + 1)
#         loc_card_w = (w - 36) // 2
        
#         content = f'''
# <!-- =================================================================== -->
# <!-- WARNING BANNER -->
# <!-- =================================================================== -->
# <rect x="10" y="{hdr+6}" width="{w-20}" height="36" rx="5" fill="#fef3c7" stroke="#f59e0b" stroke-width="1.5"/>
# <text x="{w//2}" y="{hdr+22}" fill="#92400e" font-size="{D.f_body}" text-anchor="middle" font-weight="700">! STATIC LOAD CHECK</text>
# <text x="{w//2}" y="{hdr+36}" fill="#92400e" font-size="{D.f_small}" text-anchor="middle">Pm₀ = 444 MPa, Pb₀ = 0 - NOT histogram stresses!</text>

# <!-- =================================================================== -->
# <!-- 2.1 STATIC INPUTS BOX -->
# <!-- =================================================================== -->
# {sub_card(10, hdr+50, w-20, 55, GRAY, '2.1', 'Static Inputs')}

# <text x="18" y="{hdr+82}" fill="#334155" font-size="{D.f_small}">Pm₀ = 444 MPa (membrane)</text>
# <text x="{w//2+10}" y="{hdr+82}" fill="#334155" font-size="{D.f_small}">Pb₀ = 0 MPa (bending)</text>
# <text x="18" y="{hdr+96}" fill="#64748b" font-size="{D.f_tiny}">+ Current crack: a, c (Col③) | Geometry: B, W, ri (Col④)</text>

# <!-- Arrow down from inputs -->
# <line x1="{w//2}" y1="{hdr+105}" x2="{w//2}" y2="{hdr+115}" stroke="#64748b" stroke-width="2"/>

# <!-- Split to two paths -->
# <line x1="{w//4}" y1="{hdr+115}" x2="{3*w//4}" y2="{hdr+115}" stroke="#64748b" stroke-width="2"/>
# <line x1="{w//4}" y1="{hdr+115}" x2="{w//4}" y2="{hdr+125}" stroke="{PURPLE}" stroke-width="2"/>
# <line x1="{3*w//4}" y1="{hdr+115}" x2="{3*w//4}" y2="{hdr+125}" stroke="{BLUE}" stroke-width="2"/>

# <!-- Arrow heads -->
# <polygon points="{w//4},{hdr+131} {w//4-4},{hdr+125} {w//4+4},{hdr+125}" fill="{PURPLE}"/>
# <polygon points="{3*w//4},{hdr+131} {3*w//4-4},{hdr+125} {3*w//4+4},{hdr+125}" fill="{BLUE}"/>

# <!-- =================================================================== -->
# <!-- 2.2 CALCULATE σref (left branch) -->
# <!-- =================================================================== -->
# {sub_card(10, hdr+132, w//2-15, 60, PURPLE, '2.2', 'Calculate σref')}

# <text x="18" y="{hdr+162}" fill="#334155" font-size="{D.f_small}">Reference stress (BS7910 Annex P)</text>
# <text x="18" y="{hdr+176}" fill="#64748b" font-size="{D.f_tiny}">Formula selected by Location (Col②)</text>
# <text x="18" y="{hdr+188}" fill="#94a3b8" font-size="{D.f_tiny}">Uses: Pm₀, Pb₀, a, c, B, W, ri, p</text>

# <!-- =================================================================== -->
# <!-- 2.4 CALCULATE K (right branch) -->
# <!-- =================================================================== -->
# {sub_card(w//2+5, hdr+132, w//2-15, 60, BLUE, '2.4', 'Calculate K')}

# <text x="{w//2+13}" y="{hdr+162}" fill="#334155" font-size="{D.f_small}">Stress intensity (BS7910 Annex M)</text>
# <text x="{w//2+13}" y="{hdr+176}" fill="#64748b" font-size="{D.f_tiny}">Formula selected by Location (Col②)</text>
# <text x="{w//2+13}" y="{hdr+188}" fill="#94a3b8" font-size="{D.f_tiny}">Y factors: M, fw, Mm, Mb, Mk</text>

# <!-- Arrows down to location diamond -->
# <line x1="{w//4}" y1="{hdr+192}" x2="{w//4}" y2="{hdr+200}" stroke="{PURPLE}" stroke-width="2"/>
# <line x1="{3*w//4}" y1="{hdr+192}" x2="{3*w//4}" y2="{hdr+200}" stroke="{BLUE}" stroke-width="2"/>

# <!-- Merge to center -->
# <line x1="{w//4}" y1="{hdr+200}" x2="{3*w//4}" y2="{hdr+200}" stroke="{AMBER}" stroke-width="2"/>
# <line x1="{w//2}" y1="{hdr+200}" x2="{w//2}" y2="{hdr+210}" stroke="{AMBER}" stroke-width="2"/>
# <polygon points="{w//2},{hdr+216} {w//2-4},{hdr+210} {w//2+4},{hdr+210}" fill="{AMBER}"/>

# <!-- =================================================================== -->
# <!-- LOCATION DIAMOND -->
# <!-- =================================================================== -->
# <g transform="translate({w//2},{hdr+232})">
# <g transform="rotate(45)">
# <rect x="-18" y="-18" width="36" height="36" rx="4" fill="#fef3c7" stroke="{AMBER}" stroke-width="2"/>
# </g>
# <text y="5" fill="#92400e" font-size="{D.f_body}" text-anchor="middle" font-weight="700">Loc?</text>
# </g>

# <!-- 5-way split -->
# <line x1="{w//2}" y1="{hdr+250}" x2="{w//2}" y2="{hdr+262}" stroke="{AMBER}" stroke-width="2"/>
# <text x="{w//2+20}" y="{hdr+258}" fill="#64748b" font-size="{D.f_tiny}">Col②</text>

# <!-- Horizontal bar for 5-way -->
# <line x1="18" y1="{hdr+262}" x2="{w-18}" y2="{hdr+262}" stroke="{AMBER}" stroke-width="2"/>

# <!-- Vertical lines down to location cards (5 positions) -->
# <line x1="{18 + loc_card_w//2}" y1="{hdr+262}" x2="{18 + loc_card_w//2}" y2="{hdr+272}" stroke="{AMBER if loc_idx==0 else UNSELECTED}" stroke-width="2"/>
# <line x1="{18 + loc_card_w + 12 + loc_card_w//2}" y1="{hdr+262}" x2="{18 + loc_card_w + 12 + loc_card_w//2}" y2="{hdr+272}" stroke="{AMBER if loc_idx==1 else UNSELECTED}" stroke-width="2"/>
# <line x1="{18 + loc_card_w//2}" y1="{hdr+375}" x2="{18 + loc_card_w//2}" y2="{hdr+385}" stroke="{AMBER if loc_idx==2 else UNSELECTED}" stroke-width="2"/>
# <line x1="{18 + loc_card_w + 12 + loc_card_w//2}" y1="{hdr+375}" x2="{18 + loc_card_w + 12 + loc_card_w//2}" y2="{hdr+385}" stroke="{AMBER if loc_idx==3 else UNSELECTED}" stroke-width="2"/>
# <line x1="{w//2}" y1="{hdr+488}" x2="{w//2}" y2="{hdr+498}" stroke="{AMBER if loc_idx==4 else UNSELECTED}" stroke-width="2"/>

# <!-- =================================================================== -->
# <!-- LOCATION DETAIL CARDS (Row 1: EXT, INT) -->
# <!-- =================================================================== -->
# {loc_detail_card(12, hdr+272, loc_card_w, locations[0], 0, loc_idx==0)}
# {loc_detail_card(12 + loc_card_w + 12, hdr+272, loc_card_w, locations[1], 1, loc_idx==1)}

# <!-- =================================================================== -->
# <!-- LOCATION DETAIL CARDS (Row 2: EMB, PLT) -->
# <!-- =================================================================== -->
# {loc_detail_card(12, hdr+385, loc_card_w, locations[2], 2, loc_idx==2)}
# {loc_detail_card(12 + loc_card_w + 12, hdr+385, loc_card_w, locations[3], 3, loc_idx==3)}

# <!-- =================================================================== -->
# <!-- LOCATION DETAIL CARD (Row 3: EPL - centered) -->
# <!-- =================================================================== -->
# {loc_detail_card(w//2 - loc_card_w//2, hdr+498, loc_card_w, locations[4], 4, loc_idx==4)}

# <!-- =================================================================== -->
# <!-- MERGE FROM LOCATIONS -->
# <!-- =================================================================== -->
# <line x1="{w//2}" y1="{hdr+593}" x2="{w//2}" y2="{hdr+603}" stroke="{AMBER}" stroke-width="2"/>
# <polygon points="{w//2},{hdr+609} {w//2-4},{hdr+603} {w//2+4},{hdr+603}" fill="{AMBER}"/>

# <!-- Split to Lr and Kr paths -->
# <line x1="{w//4}" y1="{hdr+609}" x2="{3*w//4}" y2="{hdr+609}" stroke="#64748b" stroke-width="2"/>

# <!-- =================================================================== -->
# <!-- 2.3 APPLY SCF (left path) -->
# <!-- =================================================================== -->
# <rect x="12" y="{hdr+612}" width="{w//2-24}" height="32" rx="4" fill="{AMBER}10" stroke="{AMBER}"/>
# <text x="20" y="{hdr+625}" fill="{AMBER}" font-size="{D.f_small}" font-weight="600">2.3</text>
# <text x="38" y="{hdr+625}" fill="#334155" font-size="{D.f_small}">σref_scf = σref × kt</text>
# <text x="20" y="{hdr+638}" fill="#64748b" font-size="{D.f_tiny}">kt = {kt:.2f} <- Col①</text>

# <!-- =================================================================== -->
# <!-- 2.5a Lr CALCULATION -->
# <!-- =================================================================== -->
# <rect x="12" y="{hdr+650}" width="{w//2-24}" height="40" rx="4" fill="{GREEN}10" stroke="{GREEN}"/>
# <text x="20" y="{hdr+666}" fill="{GREEN}" font-size="{D.f_body}" font-weight="700">Lr = σref_scf / σy</text>
# <text x="20" y="{hdr+682}" fill="#64748b" font-size="{D.f_tiny}">σy = {sigma_y:.0f} MPa <- Col① | Load ratio</text>

# <!-- =================================================================== -->
# <!-- 2.5b Kr CALCULATION -->
# <!-- =================================================================== -->
# <rect x="{w//2+12}" y="{hdr+612}" width="{w//2-24}" height="40" rx="4" fill="{CYAN}10" stroke="{CYAN}"/>
# <text x="{w//2+20}" y="{hdr+628}" fill="{CYAN}" font-size="{D.f_body}" font-weight="700">Kr = K / Kmat</text>
# <text x="{w//2+20}" y="{hdr+644}" fill="#64748b" font-size="{D.f_tiny}">Kmat = {kmat:.0f} MPa√mm <- Col⑤ | Fracture ratio</text>

# <!-- Arrows to FAD check -->
# <line x1="{w//4}" y1="{hdr+690}" x2="{w//4}" y2="{hdr+698}" stroke="{GREEN}" stroke-width="2"/>
# <line x1="{3*w//4}" y1="{hdr+652}" x2="{3*w//4}" y2="{hdr+698}" stroke="{CYAN}" stroke-width="2"/>
# <line x1="{w//4}" y1="{hdr+698}" x2="{3*w//4}" y2="{hdr+698}" stroke="#64748b" stroke-width="2"/>
# <line x1="{w//2}" y1="{hdr+698}" x2="{w//2}" y2="{hdr+705}" stroke="#64748b" stroke-width="2"/>
# <polygon points="{w//2},{hdr+711} {w//2-4},{hdr+705} {w//2+4},{hdr+705}" fill="#64748b"/>

# <!-- =================================================================== -->
# <!-- 2.6 FAD CURVE CHECK -->
# <!-- =================================================================== -->
# <rect x="12" y="{hdr+712}" width="{w-110}" height="55" rx="5" fill="{RED}05" stroke="{RED}80"/>
# <text x="20" y="{hdr+728}" fill="{RED}" font-size="{D.f_body}" font-weight="600">2.6 FAD Curve Check</text>
# <text x="20" y="{hdr+742}" fill="#334155" font-size="{D.f_small}">Check 1: Kr ≤ f(Lr)</text>
# <text x="20" y="{hdr+754}" fill="#334155" font-size="{D.f_small}">Check 2: Lr ≤ Lr_max = {lr_max:.3f}</text>
# <text x="20" y="{hdr+766}" fill="#64748b" font-size="{D.f_tiny}">f(Lr) = (1-0.14·Lr²)×(0.3+0.7·e^(-0.65·Lr⁶))</text>

# <!-- FAD curve diagram -->
# <rect x="{fad_x}" y="{fad_y}" width="{fad_w}" height="{fad_h}" rx="5" fill="{GREEN}08" stroke="{GREEN}80"/>
# <polyline points="{' '.join(fad_pts)}" fill="none" stroke="{GREEN}" stroke-width="2"/>
# <circle cx="{pt_x}" cy="{pt_y}" r="5" fill="{pt_c}"/>
# <text x="{fad_x+8}" y="{fad_y+14}" fill="#64748b" font-size="{D.f_small}">Kr</text>
# <text x="{fad_x+fad_w-14}" y="{fad_y+fad_h-6}" fill="#64748b" font-size="{D.f_small}">Lr</text>
# <text x="{fad_x+fad_w//2+5}" y="{fad_y+18}" fill="{RED}90" font-size="{D.f_tiny}">FAIL</text>
# <text x="{fad_x+fad_w//3-5}" y="{fad_y+fad_h-20}" fill="{GREEN}" font-size="{D.f_tiny}">SAFE</text>

# <!-- Current values -->
# <text x="{fad_x}" y="{fad_y+fad_h+12}" fill="#64748b" font-size="{D.f_small}">Kr={kr:.3f}</text>
# <text x="{fad_x}" y="{fad_y+fad_h+24}" fill="#64748b" font-size="{D.f_small}">Lr={lr:.3f}</text>
# '''
    
#     # Input source label
#     input_h = 70 if D == Z1 else 50
#     input_svg = f'''
# <rect x="{-58}" y="{h//2 - input_h//2}" width="50" height="{input_h}" rx="4" fill="{GREEN}10" stroke="{GREEN}" stroke-dasharray="3,2"/>
# <text x="{-33}" y="{h//2 - input_h//2 + 14}" fill="{GREEN}" font-size="{D.f_label}" text-anchor="middle" font-weight="600">Col①②</text>
# <text x="{-33}" y="{h//2 - input_h//2 + 28}" fill="{GREEN}" font-size="{D.f_label}" text-anchor="middle" font-weight="600">③④⑤</text>
# <text x="{-33}" y="{h//2 - input_h//2 + 42}" fill="#64748b" font-size="{D.f_tiny}" text-anchor="middle">Multiple</text>
# <text x="{-33}" y="{h//2 - input_h//2 + 54}" fill="#64748b" font-size="{D.f_tiny}" text-anchor="middle">inputs</text>
# <line x1="-8" y1="{h//2}" x2="0" y2="{h//2}" stroke="{GREEN}" stroke-dasharray="2,2"/>
# '''
    
#     svg = f'''<g transform="translate({x - w//2},{y})">
# {input_svg}
# <rect width="{w}" height="{h}" rx="10" fill="white" stroke="{GREEN}" stroke-width="2" filter="url(#shadow)"/>
# <rect width="{w}" height="{hdr}" rx="10" fill="{GREEN}"/>
# <rect y="{hdr-10}" width="{w}" height="10" fill="{GREEN}"/>
# <circle cx="18" cy="{hdr//2}" r="10" fill="white"/>
# <text x="18" y="{hdr//2+4}" fill="{GREEN}" font-size="{D.f_title}" text-anchor="middle" font-weight="700">2</text>
# <text x="{w//2+10}" y="{hdr//2+4}" fill="white" font-size="{D.f_title}" text-anchor="middle" font-weight="600">FAD Check</text>
# {content}
# </g>'''
    
#     return svg, h






def _step2_fad(x: int, y: int, D: LadderDims, data: Dict[str, Any]) -> Tuple[str, int]:
    """
    Step 2: FAD Check - Dashed region with full flowchart
    """
    # ===========================================================================
    # SPACING CONTROL PANEL - ADJUST THESE VALUES TO TWEAK LAYOUT
    # ===========================================================================
    
    if D == Z0:
        # --- Z0 DIMENSIONS ---
        WIDTH_EXTRA = 100                    # Added to base width
        PAD = 16                             # Padding from edges
        
        # --- Z0 SPACING (gaps between elements) ---
        TITLE_TO_STATIC = 18                 # Title -> Static loads box
        STATIC_TO_SREF = 50                  # Static loads -> σref/K cards
        SREF_TO_DIAMOND = 70                 # σref/K cards -> Location diamond
        DIAMOND_TO_PILLS = 40                # Diamond -> Location pills
        PILLS_TO_LR_KR = 100                  # Location pills -> Lr/Kr cards
        LR_KR_TO_FAD = 45                    # Lr/Kr cards -> FAD check
        FAD_TO_BOTTOM = 20                   # FAD check -> bottom edge
        
        # --- Z0 ELEMENT HEIGHTS ---
        STATIC_H = 52                        # Static loads box height
        SREF_H = 62                          # σref/K card height
        DIAMOND_R = 22                       # Diamond radius
        PILL_H = 58                          # Location pill height
        PILL_GAP = 10                        # Gap between pills
        SCF_H = 68                           # Lr/Kr card height
        FAD_H = 70                           # FAD check height
        
    else:
        # --- Z1 DIMENSIONS ---
        WIDTH_EXTRA = 295                    # Added to base width
        PAD = 18                             # Padding from edges
        
        # --- Z1 SPACING (gaps between elements) ---
        TITLE_TO_STATIC = 22                 # Title -> Static loads box
        STATIC_TO_SREF = 60                  # Static loads -> σref/K cards
        SREF_TO_DIAMOND = 80                 # σref/K cards -> Location diamond
        DIAMOND_TO_PILLS = 45                # Diamond -> Location pills
        PILLS_TO_LR_KR = 100                  # Location pills -> Lr/Kr cards
        LR_KR_TO_FAD = 55                    # Lr/Kr cards -> FAD check
        FAD_TO_BOTTOM = 24                   # FAD check -> bottom edge
        
        # --- Z1 ELEMENT HEIGHTS ---
        STATIC_H = 75                        # Static loads box height
        SREF_H = 95                          # σref/K card height
        DIAMOND_R = 30                       # Diamond radius
        PILL_H = 120                         # Location pill height
        PILL_GAP = 12                        # Gap between pills
        SCF_H = 77                           # SCF card height
        LR_H = 77                            # Lr card height
        KR_H = SCF_H + 20 + LR_H             # Kr card height (spans both)
        FAD_H = 130                          # FAD check height
    
    # ===========================================================================
    # END CONTROL PANEL
    # ===========================================================================
    
    w = D.box_w + WIDTH_EXTRA
    
    # Extract data
    kr = data.get('final_kr', 0.65)
    lr = data.get('final_lr', 0.72)
    sigma_y = data.get('sigma_y', 448)
    sigma_u = data.get('sigma_u', 531)
    kmat = data.get('kmat', 3162)
    kt = data.get('kt', 1.0)
    
    crack_location = (
        data.get('crack_location') or 
        data.get('location') or 
        data.get('crack_loc') or
        'EXTERNAL'
    )
    if hasattr(crack_location, 'value'):
        crack_location = crack_location.value
    if isinstance(crack_location, str):
        crack_location = crack_location.upper().strip()
    
    is_safe = kr < 0.95 if kr else True
    
    loc_map = {
        'EXTERNAL': 0, 'EXT': 0,
        'INTERNAL': 1, 'INT': 1,
        'EMBEDDED': 2, 'EMB': 2,
        'PLATE': 3, 'PLT': 3,
        'EDGE_PLATE': 4, 'EDGE': 4, 'EPL': 4
    }
    loc_idx = loc_map.get(crack_location, 0)
    
    locations = [
        {'id': 'EXT', 'name': 'EXTERNAL', 'sref': 'P.102', 'k': 'M.4.2'},
        {'id': 'INT', 'name': 'INTERNAL', 'sref': 'P.104', 'k': 'M.4.3'},
        {'id': 'EMB', 'name': 'EMBEDDED', 'sref': 'P.106', 'k': 'M.5'},
        {'id': 'PLT', 'name': 'PLATE', 'sref': 'P.9', 'k': 'M.3'},
        {'id': 'EPL', 'name': 'EDGE_PLATE', 'sref': 'P.9', 'k': 'M.3'},
    ]
    
    lr_max = (sigma_y + sigma_u) / (2 * sigma_y) if sigma_y > 0 else 1.0
    
    layers = Layers()
    
    # Common positions
    cx = w // 2
    left_x = w // 4 + 15
    right_x = 3 * w // 4 - 15
    box_half_w = w // 2 - PAD - 12
    
    if D == Z0:
        # ===================================================================
        # Z0: COMPACT FLOWCHART
        # ===================================================================
        
        # --- Region Title ---
        title_y = 28
        layers.add_elem(f'''
<text x="{PAD}" y="{title_y}" fill="{GREEN}" font-size="{D.f_title + 4}" font-weight="700">② FAD CHECK REGION</text>
<text x="{w - PAD}" y="{title_y}" fill="#64748b" font-size="{D.f_body}" text-anchor="end">Failure Assessment Diagram</text>
''')
        
        # --- 2.1 Static Loads Warning ---
        box1_y = title_y + TITLE_TO_STATIC
        layers.add_elem(f'''
<rect x="{PAD}" y="{box1_y}" width="{w-2*PAD}" height="{STATIC_H}" rx="8" fill="#fef3c7" stroke="#f59e0b" stroke-width="2"/>
<text x="{cx}" y="{box1_y + 22}" fill="#92400e" font-size="{D.f_body + 2}" text-anchor="middle" font-weight="700">! 2.1 STATIC LOADS</text>
<text x="{cx}" y="{box1_y + 42}" fill="#92400e" font-size="{D.f_body}" text-anchor="middle">Pm₀ = 444 MPa, Pb₀ = 0 (NOT histogram stresses!)</text>
''')
        
        # --- 2.2 σref and 2.4 K Cards ---
        y_after_static = box1_y + STATIC_H
        sref_y = y_after_static + STATIC_TO_SREF
        
        # Curved split from static to σref/K
        split2_sym(layers, cx, y_after_static, (right_x - left_x) // 2, sref_y, 
                   AMBER, True, True)
        
        layers.add_elem(f'''
<rect x="{PAD}" y="{sref_y}" width="{box_half_w}" height="{SREF_H}" rx="6" fill="white" stroke="{PURPLE}" stroke-width="2"/>
<rect x="{PAD}" y="{sref_y}" width="{box_half_w}" height="22" rx="6" fill="{PURPLE}"/>
<rect x="{PAD}" y="{sref_y + 16}" width="{box_half_w}" height="6" fill="{PURPLE}"/>
<text x="{left_x}" y="{sref_y + 16}" fill="white" font-size="{D.f_body}" text-anchor="middle" font-weight="600">2.2 Calc σref</text>
<text x="{PAD + 10}" y="{sref_y + 38}" fill="#334155" font-size="{D.f_body}">Reference Stress</text>
<text x="{PAD + 10}" y="{sref_y + 54}" fill="#64748b" font-size="{D.f_small}">BS7910 Annex P (by location)</text>
''')
        
        layers.add_elem(f'''
<rect x="{w//2 + 6}" y="{sref_y}" width="{box_half_w}" height="{SREF_H}" rx="6" fill="white" stroke="{BLUE}" stroke-width="2"/>
<rect x="{w//2 + 6}" y="{sref_y}" width="{box_half_w}" height="22" rx="6" fill="{BLUE}"/>
<rect x="{w//2 + 6}" y="{sref_y + 16}" width="{box_half_w}" height="6" fill="{BLUE}"/>
<text x="{right_x}" y="{sref_y + 16}" fill="white" font-size="{D.f_body}" text-anchor="middle" font-weight="600">2.4 Calc K</text>
<text x="{w//2 + 14}" y="{sref_y + 38}" fill="#334155" font-size="{D.f_body}">Stress Intensity</text>
<text x="{w//2 + 14}" y="{sref_y + 54}" fill="#64748b" font-size="{D.f_small}">BS7910 Annex M (by location)</text>
''')
        
        # --- Location Diamond ---
        merge1_y = sref_y + SREF_H
        dia_y = merge1_y + SREF_TO_DIAMOND
        
        merge2_sym(layers, cx, merge1_y, (right_x - left_x) // 2, dia_y - DIAMOND_R,
                   AMBER, True, True)
        
        dia_svg, _ = render_diamond(cx, dia_y, DIAMOND_R, AMBER, "Location?")
        layers.add_elem(dia_svg)
        layers.add_elem(f'<text x="{cx + DIAMOND_R + 10}" y="{dia_y + 5}" fill="#64748b" font-size="{D.f_body}">Col②</text>')
        
        # --- 5 Location Pills ---
        pill_y = dia_y + DIAMOND_R + DIAMOND_TO_PILLS
        pill_w = (w - 2*PAD - 4*PILL_GAP) // 5
        
        # positions = [PAD + i * (pill_w + PILL_GAP) + pill_w // 2 for i in range(5)]
        total_pills_w = 5 * pill_w + 4 * PILL_GAP
        start_x = (w - total_pills_w) // 2
        positions = [start_x + i * (pill_w + PILL_GAP) + pill_w // 2 for i in range(5)]
        positions[2] = cx

        split_n_to_positions(layers, cx, dia_y + DIAMOND_R, pill_y, AMBER, positions, loc_idx)
        
        for i, loc in enumerate(locations):
            sel = (i == loc_idx)
            px = positions[i] - pill_w // 2
            fill = f'{GREEN}20' if sel else '#f8fafc'
            stroke = GREEN if sel else '#e2e8f0'
            tc = GREEN if sel else '#94a3b8'
            sw = '2' if sel else '1'
            opacity = '1' if sel else '0.4'
            check = f'<circle cx="{px+pill_w-9}" cy="{pill_y+9}" r="5" fill="{GREEN}"/><text x="{px+pill_w-9}" y="{pill_y+12}" fill="white" font-size="6" text-anchor="middle">OK</text>' if sel else ''
            
            layers.add_elem(f'''<g opacity="{opacity}">
<rect x="{px}" y="{pill_y}" width="{pill_w}" height="{PILL_H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
<text x="{positions[i]}" y="{pill_y + 16}" fill="{tc}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">{loc['id']}</text>
<text x="{positions[i]}" y="{pill_y + 32}" fill="{tc}90" font-size="{D.f_small}" text-anchor="middle">{loc['sref']}</text>
<text x="{positions[i]}" y="{pill_y + 46}" fill="{tc}90" font-size="{D.f_small}" text-anchor="middle">{loc['k']}</text>
{check}
</g>''')
        
        # --- Merge from pills ---
        merge2_y = pill_y + PILL_H
        scf_y = merge2_y + PILLS_TO_LR_KR
        
        # merge_n_from_positions(layers, cx, merge2_y, scf_y - 15, AMBER, positions, loc_idx)
        
        # bar_split_y = scf_y - 15
        # layers.add_conn(line_h(left_x, bar_split_y, right_x, AMBER), True)
        
        # layers.add_conn('\n'.join([
        #     corner_ld(left_x, bar_split_y, CORNER_R, GREEN),
        #     line_v(left_x, bar_split_y + CORNER_R, scf_y - ARROW_H, GREEN),
        #     arrow_down(left_x, scf_y, GREEN),
        # ]), True)
        # layers.add_conn('\n'.join([
        #     corner_rd(right_x, bar_split_y, CORNER_R, CYAN),
        #     line_v(right_x, bar_split_y + CORNER_R, scf_y - ARROW_H, CYAN),
        #     arrow_down(right_x, scf_y, CYAN),
        # ]), True)

        merge_point_y = merge2_y + (PILLS_TO_LR_KR // 3)+25
        merge_n_from_positions(layers, cx, merge2_y, merge_point_y, AMBER, positions, loc_idx)

        # Split to left (2.3) and right (2.5b) - both paths active
        split2_sym(layers, cx, merge_point_y, (right_x - left_x) // 2, scf_y, AMBER, True, True)
        
        # --- 2.3 SCF + 2.5a Lr ---
        layers.add_elem(f'''
<rect x="{PAD}" y="{scf_y}" width="{box_half_w}" height="{SCF_H}" rx="6" fill="{GREEN}08" stroke="{GREEN}" stroke-width="2"/>
<text x="{PAD + 10}" y="{scf_y + 18}" fill="{GREEN}" font-size="{D.f_body}" font-weight="600">2.3 + 2.5a</text>
<text x="{PAD + 10}" y="{scf_y + 42}" fill="{GREEN}" font-size="{D.f_body + 2}" font-weight="700">Lr = σref·kt / σy</text>
<text x="{PAD + 10}" y="{scf_y + 60}" fill="#64748b" font-size="{D.f_small}">kt={kt:.2f}, σy={sigma_y:.0f} <- Col①</text>
''')
        
        # --- 2.5b Kr ---
        layers.add_elem(f'''
<rect x="{w//2 + 6}" y="{scf_y}" width="{box_half_w}" height="{SCF_H}" rx="6" fill="{CYAN}08" stroke="{CYAN}" stroke-width="2"/>
<text x="{w//2 + 14}" y="{scf_y + 18}" fill="{CYAN}" font-size="{D.f_body}" font-weight="600">2.5b</text>
<text x="{w//2 + 14}" y="{scf_y + 42}" fill="{CYAN}" font-size="{D.f_body + 2}" font-weight="700">Kr = K / Kmat</text>
<text x="{w//2 + 14}" y="{scf_y + 60}" fill="#64748b" font-size="{D.f_small}">Kmat={kmat:.0f} <- Col⑤</text>
''')
        
        # --- 2.6 FAD Check ---
        fad_y = scf_y + SCF_H + LR_KR_TO_FAD
        fad_color = GREEN if is_safe else RED
        
        merge2_to_arrow(layers, cx, scf_y + SCF_H, (right_x - left_x) // 2, fad_y,
                        AMBER, True, True)
        
        layers.add_elem(f'''
<rect x="{PAD}" y="{fad_y}" width="{w-2*PAD}" height="{FAD_H}" rx="8" fill="{fad_color}08" stroke="{fad_color}" stroke-width="2"/>
<text x="{PAD + 12}" y="{fad_y + 22}" fill="{fad_color}" font-size="{D.f_body + 2}" font-weight="700">2.6 FAD Curve Check</text>
<text x="{PAD + 12}" y="{fad_y + 44}" fill="#334155" font-size="{D.f_body}">Kr ≤ f(Lr) AND Lr ≤ Lr_max ({lr_max:.3f})</text>
<text x="{PAD + 12}" y="{fad_y + 62}" fill="#64748b" font-size="{D.f_small}">Kr={kr or 0:.3f}, Lr={lr or 0:.3f} -> {'OK SAFE (inside curve)' if is_safe else 'X FAIL (outside curve)'}</text>
''')
        
        h = fad_y + FAD_H + FAD_TO_BOTTOM
        
    else:
        # ===================================================================
        # Z1: FULL DETAILED FLOWCHART
        # ===================================================================
        
        # Location details (ORIGINAL CONTENT)
        loc_details = [
            {  # EXTERNAL
                'desc': 'Outer surface crack on cylinder OD',
                'sref_note': 'Uses outer radius, hoop stress at OD',
                'k_note': 'Curved surface, bulging factor M',
                'mk': 'Yes (weld)',
                'special': 'ri for curvature correction'
            },
            {  # INTERNAL
                'desc': 'Inner surface crack on cylinder ID',
                'sref_note': 'Uses inner radius, higher stress at ID',
                'k_note': 'Different curvature than external',
                'mk': 'Yes (weld)',
                'special': 'ri for curvature correction'
            },
            {  # EMBEDDED
                'desc': 'Buried crack within wall thickness',
                'sref_note': 'Uses embedment depth p',
                'k_note': 'Elliptical buried crack',
                'mk': 'No (Mk=1.0)',
                'special': 'p decreases, 2× growth rate'
            },
            {  # PLATE
                'desc': 'Surface crack in flat plate',
                'sref_note': 'Flat geometry, simpler stress',
                'k_note': 'No bulging (M=1.0)',
                'mk': 'Yes (weld)',
                'special': 'No curvature effects'
            },
            {  # EDGE_PLATE
                'desc': 'Edge crack in flat plate',
                'sref_note': 'Flat geometry, edge boundary',
                'k_note': 'Higher K due to free edge',
                'mk': 'Yes (weld)',
                'special': 'Free edge stress concentration'
            },
        ]
        
        # --- Region Title ---
        title_y = 32
        layers.add_elem(f'''
<text x="{PAD}" y="{title_y}" fill="{GREEN}" font-size="{D.f_title + 6}" font-weight="700">② FAD CHECK REGION</text>
<text x="{w - PAD}" y="{title_y}" fill="#64748b" font-size="{D.f_body + 1}" text-anchor="end">Failure Assessment Diagram</text>
''')
        
        # --- 2.1 Static Loads Warning ---
        box1_y = title_y + TITLE_TO_STATIC
        layers.add_elem(f'''
<rect x="{PAD}" y="{box1_y}" width="{w-2*PAD}" height="{STATIC_H}" rx="8" fill="#fef3c7" stroke="#f59e0b" stroke-width="2"/>
<text x="{cx}" y="{box1_y + 26}" fill="#92400e" font-size="{D.f_body + 4}" text-anchor="middle" font-weight="700">! STATIC LOAD CHECK</text>
<text x="{cx}" y="{box1_y + 48}" fill="#92400e" font-size="{D.f_body + 1}" text-anchor="middle">Pm₀ = 444 MPa, Pb₀ = 0 - NOT histogram stresses!</text>
<text x="{cx}" y="{box1_y + 66}" fill="#64748b" font-size="{D.f_body}" text-anchor="middle">+ Current crack: a, c (Col③) | Geometry: B, W, ri (Col④)</text>
''')
        
        # --- 2.2 σref and 2.4 K Cards ---
        y_after_static = box1_y + STATIC_H
        sref_y = y_after_static + STATIC_TO_SREF
        
        split2_sym(layers, cx, y_after_static, (right_x - left_x) // 2, sref_y,
                   AMBER, True, True)
        
        layers.add_elem(f'''
<rect x="{PAD}" y="{sref_y}" width="{box_half_w}" height="{SREF_H}" rx="8" fill="white" stroke="{PURPLE}" stroke-width="2"/>
<rect x="{PAD}" y="{sref_y}" width="{box_half_w}" height="28" rx="8" fill="{PURPLE}"/>
<rect x="{PAD}" y="{sref_y + 22}" width="{box_half_w}" height="6" fill="{PURPLE}"/>
<text x="{left_x}" y="{sref_y + 20}" fill="white" font-size="{D.f_body + 2}" text-anchor="middle" font-weight="600">2.2 Calculate σref</text>
<text x="{PAD + 12}" y="{sref_y + 48}" fill="#334155" font-size="{D.f_body + 1}" font-weight="500">Reference stress (BS7910 Annex P)</text>
<text x="{PAD + 12}" y="{sref_y + 66}" fill="#64748b" font-size="{D.f_body}">Formula selected by Location (Col②)</text>
<text x="{PAD + 12}" y="{sref_y + 82}" fill="#94a3b8" font-size="{D.f_small}">Uses: Pm₀, Pb₀, a, c, B, W, ri, p</text>
''')
        
        layers.add_elem(f'''
<rect x="{w//2 + 8}" y="{sref_y}" width="{box_half_w}" height="{SREF_H}" rx="8" fill="white" stroke="{BLUE}" stroke-width="2"/>
<rect x="{w//2 + 8}" y="{sref_y}" width="{box_half_w}" height="28" rx="8" fill="{BLUE}"/>
<rect x="{w//2 + 8}" y="{sref_y + 22}" width="{box_half_w}" height="6" fill="{BLUE}"/>
<text x="{right_x}" y="{sref_y + 20}" fill="white" font-size="{D.f_body + 2}" text-anchor="middle" font-weight="600">2.4 Calculate K</text>
<text x="{w//2 + 18}" y="{sref_y + 48}" fill="#334155" font-size="{D.f_body + 1}" font-weight="500">Stress intensity (BS7910 Annex M)</text>
<text x="{w//2 + 18}" y="{sref_y + 66}" fill="#64748b" font-size="{D.f_body}">Formula selected by Location (Col②)</text>
<text x="{w//2 + 18}" y="{sref_y + 82}" fill="#94a3b8" font-size="{D.f_small}">Y factors: M, fw, Mm, Mb, Mk</text>
''')
        
        # --- Location Diamond ---
        merge1_y = sref_y + SREF_H
        dia_y = merge1_y + SREF_TO_DIAMOND
        
        merge2_sym(layers, cx, merge1_y, (right_x - left_x) // 2, dia_y - DIAMOND_R,
                   AMBER, True, True)
        
        dia_svg, _ = render_diamond(cx, dia_y, DIAMOND_R, AMBER, "Location?")
        layers.add_elem(dia_svg)
        layers.add_elem(f'<text x="{cx + DIAMOND_R + 12}" y="{dia_y + 6}" fill="#64748b" font-size="{D.f_body + 1}">Col②</text>')
        
        # --- 5 Location Pills (Single Row with Full Details) ---
        pill_y = dia_y + DIAMOND_R + DIAMOND_TO_PILLS
        pill_w = (w - 2*PAD - 4*PILL_GAP) // 5
        
        # positions = [PAD + i * (pill_w + PILL_GAP) + pill_w // 2 for i in range(5)]
        total_pills_w = 5 * pill_w + 4 * PILL_GAP
        start_x = (w - total_pills_w) // 2
        positions = [start_x + i * (pill_w + PILL_GAP) + pill_w // 2 for i in range(5)]
        positions[2] = cx
        split_n_to_positions(layers, cx, dia_y + DIAMOND_R, pill_y, AMBER, positions, loc_idx)
        
        for i, loc in enumerate(locations):
            sel = (i == loc_idx)
            d = loc_details[i]
            px = positions[i] - pill_w // 2
            fill = f'{GREEN}12' if sel else '#fafafa'
            stroke = GREEN if sel else '#e2e8f0'
            sw = '2.5' if sel else '1'
            opacity = '1' if sel else '0.35'
            tc = '#334155' if sel else '#94a3b8'
            hc = GREEN if sel else '#94a3b8'
            
            check = f'''<circle cx="{px+pill_w-14}" cy="{pill_y+14}" r="8" fill="{GREEN}"/>
<text x="{px+pill_w-14}" y="{pill_y+18}" fill="white" font-size="10" text-anchor="middle" font-weight="700">OK</text>''' if sel else ''
            
            layers.add_elem(f'''<g opacity="{opacity}">
<rect x="{px}" y="{pill_y}" width="{pill_w}" height="{PILL_H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
{check}
<text x="{positions[i]}" y="{pill_y + 18}" fill="{hc}" font-size="{D.f_body + 1}" text-anchor="middle" font-weight="700">{loc['name']}</text>
<text x="{positions[i]}" y="{pill_y + 32}" fill="{tc}" font-size="{D.f_tiny}" text-anchor="middle">{d['desc']}</text>

<text x="{positions[i]}" y="{pill_y + 50}" fill="{PURPLE}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">σref: {loc['sref']}</text>
<text x="{positions[i]}" y="{pill_y + 64}" fill="{tc}" font-size="{D.f_tiny}" text-anchor="middle">{d['sref_note']}</text>

<text x="{positions[i]}" y="{pill_y + 82}" fill="{BLUE}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">K: {loc['k']}</text>
<text x="{positions[i]}" y="{pill_y + 96}" fill="{tc}" font-size="{D.f_tiny}" text-anchor="middle">{d['k_note']}</text>

<text x="{positions[i]}" y="{pill_y + 108}" fill="{tc}" font-size="{D.f_tiny}" text-anchor="middle">Mk: {d['mk']}</text>
</g>''')
        
        # --- Merge from pills ---
        merge2_y = pill_y + PILL_H
        scf_y = merge2_y + PILLS_TO_LR_KR
        
        # merge_n_from_positions(layers, cx, merge2_y, scf_y - 20, AMBER, positions, loc_idx)
        
        # bar_split_y = scf_y - 20
        # layers.add_conn(line_h(left_x, bar_split_y, right_x, AMBER), True)
        
        # layers.add_conn('\n'.join([
        #     corner_ld(left_x, bar_split_y, CORNER_R, AMBER),
        #     line_v(left_x, bar_split_y + CORNER_R, scf_y - ARROW_H, AMBER),
        #     arrow_down(left_x, scf_y, AMBER),
        # ]), True)
        # layers.add_conn('\n'.join([
        #     corner_rd(right_x, bar_split_y, CORNER_R, CYAN),
        #     line_v(right_x, bar_split_y + CORNER_R, scf_y - ARROW_H, CYAN),
        #     arrow_down(right_x, scf_y, CYAN),
        # ]), True)

        merge_point_y = merge2_y + (PILLS_TO_LR_KR // 3) +25
        merge_n_from_positions(layers, cx, merge2_y, merge_point_y, AMBER, positions, loc_idx)

        # Split to left (2.3) and right (2.5b) - both paths active
        split2_sym(layers, cx, merge_point_y, (right_x - left_x) // 2, scf_y, AMBER, True, True)
        
        # --- 2.3 Apply SCF ---
        layers.add_elem(f'''
<rect x="{PAD}" y="{scf_y}" width="{box_half_w}" height="{SCF_H}" rx="6" fill="{AMBER}08" stroke="{AMBER}" stroke-width="2"/>
<text x="{PAD + 12}" y="{scf_y + 22}" fill="{AMBER}" font-size="{D.f_body + 1}" font-weight="600">2.3 Apply SCF</text>
<text x="{PAD + 12}" y="{scf_y + 48}" fill="{AMBER}" font-size="{D.f_body + 4}" font-weight="700">σref_scf = σref × kt</text>
<text x="{PAD + 12}" y="{scf_y + 68}" fill="#64748b" font-size="{D.f_body}">kt = {kt:.2f} <- Col① (weld SCF)</text>
''')
        
        # --- 2.5a Lr ---
        lr_y = scf_y + SCF_H + 20
        
        layers.add_elem(f'''
<rect x="{PAD}" y="{lr_y}" width="{box_half_w}" height="{LR_H}" rx="6" fill="{GREEN}10" stroke="{GREEN}" stroke-width="2"/>
<text x="{PAD + 12}" y="{lr_y + 22}" fill="{GREEN}" font-size="{D.f_body + 1}" font-weight="600">2.5a Load Ratio</text>
<text x="{PAD + 12}" y="{lr_y + 50}" fill="{GREEN}" font-size="{D.f_body + 5}" font-weight="700">Lr = σref_scf / σy</text>
<text x="{PAD + 12}" y="{lr_y + 70}" fill="#64748b" font-size="{D.f_body}">σy = {sigma_y:.0f} MPa <- Col① | Load ratio</text>
''')
        
        add_dot(layers, left_x, scf_y + SCF_H, AMBER)
        layers.add_conn('\n'.join([
            line_v(left_x, scf_y + SCF_H + CONN_R, lr_y - ARROW_H, GREEN),
            arrow_down(left_x, lr_y, GREEN),
        ]), True)
        
        # --- 2.5b Kr ---
        layers.add_elem(f'''
<rect x="{w//2 + 8}" y="{scf_y}" width="{box_half_w}" height="{KR_H}" rx="6" fill="{CYAN}08" stroke="{CYAN}" stroke-width="2"/>
<text x="{w//2 + 18}" y="{scf_y + 22}" fill="{CYAN}" font-size="{D.f_body + 1}" font-weight="600">2.5b Fracture Ratio</text>
<text x="{w//2 + 18}" y="{scf_y + 54}" fill="{CYAN}" font-size="{D.f_body + 6}" font-weight="700">Kr = K / Kmat</text>
<text x="{w//2 + 18}" y="{scf_y + 78}" fill="#64748b" font-size="{D.f_body}">Kmat = {kmat:.0f} MPa√mm <- Col⑤</text>
<line x1="{w//2 + 18}" y1="{scf_y + 94}" x2="{w - PAD - 12}" y2="{scf_y + 94}" stroke="{CYAN}40"/>
<text x="{w//2 + 18}" y="{scf_y + 116}" fill="#64748b" font-size="{D.f_body}">Fracture ratio measures how</text>
<text x="{w//2 + 18}" y="{scf_y + 136}" fill="#64748b" font-size="{D.f_body}">close to brittle fracture</text>
<text x="{w//2 + 18}" y="{scf_y + 156}" fill="#94a3b8" font-size="{D.f_small}">Kr = 1.0 means at fracture point</text>
''')
        
        # --- 2.6 FAD Curve Check ---
        fad_y = lr_y + LR_H + LR_KR_TO_FAD
        fad_color = GREEN if is_safe else RED
        
        merge2_to_arrow(layers, cx, lr_y + LR_H, (right_x - left_x) // 2, fad_y,
                        AMBER, True, True)
        
        # FAD curve visualization
        fad_curve_x = w - PAD - 125
        fad_curve_y = fad_y + 22
        fad_curve_w = 115
        fad_curve_h = 88
        
        fad_pts = []
        for i in range(15):
            lr_pt = i * 0.09
            kr_pt = (1 - 0.14 * lr_pt**2) * (0.3 + 0.7 / (1 + 0.5 * lr_pt**6))
            px = fad_curve_x + 14 + int(lr_pt * (fad_curve_w - 28) / 1.2)
            py = fad_curve_y + fad_curve_h - 16 - int(kr_pt * (fad_curve_h - 32))
            fad_pts.append(f"{px},{py}")
        
        pt_x = fad_curve_x + 14 + int(min((lr or 0.5), 1.2) * (fad_curve_w - 28) / 1.2)
        pt_y = fad_curve_y + fad_curve_h - 16 - int(min((kr or 0.5), 1.0) * (fad_curve_h - 32))
        
        layers.add_elem(f'''
<rect x="{PAD}" y="{fad_y}" width="{w-2*PAD}" height="{FAD_H}" rx="8" fill="{fad_color}05" stroke="{fad_color}" stroke-width="2"/>
<text x="{PAD + 14}" y="{fad_y + 26}" fill="{fad_color}" font-size="{D.f_body + 4}" font-weight="700">2.6 FAD Curve Check</text>

<text x="{PAD + 14}" y="{fad_y + 52}" fill="#334155" font-size="{D.f_body + 1}" font-weight="500">Check 1: Kr ≤ f(Lr)</text>
<text x="{PAD + 14}" y="{fad_y + 72}" fill="#64748b" font-size="{D.f_body}">f(Lr) = (1 - 0.14·Lr²) × (0.3 + 0.7·e^(-0.65·Lr⁶))</text>

<text x="{PAD + 14}" y="{fad_y + 98}" fill="#334155" font-size="{D.f_body + 1}" font-weight="500">Check 2: Lr ≤ Lr_max = {lr_max:.3f}</text>
<text x="{PAD + 14}" y="{fad_y + 118}" fill="#64748b" font-size="{D.f_body}">Lr_max = (σy + σu) / (2·σy) <- Col①</text>

<!-- FAD Curve -->
<rect x="{fad_curve_x}" y="{fad_curve_y}" width="{fad_curve_w}" height="{fad_curve_h}" rx="6" fill="{GREEN}08" stroke="{GREEN}80"/>
<polyline points="{' '.join(fad_pts)}" fill="none" stroke="{GREEN}" stroke-width="2.5"/>
<circle cx="{pt_x}" cy="{pt_y}" r="8" fill="{fad_color}"/>
<text x="{fad_curve_x + 14}" y="{fad_curve_y + 20}" fill="#64748b" font-size="{D.f_body + 1}">Kr</text>
<text x="{fad_curve_x + fad_curve_w - 20}" y="{fad_curve_y + fad_curve_h - 8}" fill="#64748b" font-size="{D.f_body + 1}">Lr</text>
<text x="{fad_curve_x + fad_curve_w//2 + 14}" y="{fad_curve_y + 24}" fill="{RED}90" font-size="{D.f_body}">FAIL</text>
<text x="{fad_curve_x + fad_curve_w//3 - 5}" y="{fad_curve_y + fad_curve_h - 28}" fill="{GREEN}" font-size="{D.f_body}">SAFE</text>
''')
        
        h = fad_y + FAD_H + FAD_TO_BOTTOM
    
    # Input source label
    input_h = 110 if D == Z1 else 85
    input_svg = f'''
<rect x="{-78}" y="{h//2 - input_h//2}" width="68" height="{input_h}" rx="8" fill="{GREEN}10" stroke="{GREEN}" stroke-dasharray="5,3"/>
<text x="{-44}" y="{h//2 - input_h//2 + 24}" fill="{GREEN}" font-size="{D.f_label + 2}" text-anchor="middle" font-weight="600">Col①②</text>
<text x="{-44}" y="{h//2 - input_h//2 + 46}" fill="{GREEN}" font-size="{D.f_label + 2}" text-anchor="middle" font-weight="600">③④⑤</text>
<text x="{-44}" y="{h//2 - input_h//2 + 68}" fill="#64748b" font-size="{D.f_body}" text-anchor="middle">Multiple</text>
<text x="{-44}" y="{h//2 - input_h//2 + 86}" fill="#64748b" font-size="{D.f_body}" text-anchor="middle">inputs</text>
<line x1="-10" y1="{h//2}" x2="0" y2="{h//2}" stroke="{GREEN}" stroke-dasharray="4,2"/>
'''
    
    svg = f'''<g transform="translate({x - w//2},{y})">
{input_svg}
<rect width="{w}" height="{h}" rx="16" fill="none" stroke="{GREEN}" stroke-width="3" stroke-dasharray="12,6"/>
{layers.render()}
</g>'''
    

    # anchors = {
    #     'static_load_left': PAD,           # Left edge relative to FAD region
    #     'static_load_cy': box1_y + STATIC_H // 2,  # Center Y of static load box
    #     'location_diamond_cx': cx,          # Center X of location diamond
    #     'location_diamond_cy': dia_y,       # Center Y of location diamond
    #     'apply_scf_left': PAD,  # 2.3 Apply SCF left edge
    #     'apply_scf_cy': scf_y + SCF_H // 2,  # Adjust variable names to match your code
    #     'load_ratio_left': PAD,  # 2.5 Load Ratio left edge
    #     'load_ratio_cy': ratio_y + RATIO_H // 2,  # Adjust variable names to match your code
    # }

    # Anchors - different for Z0 (combined) vs Z1 (separate)
    if D == Z0:
        # Z0: 2.3 + 2.5a is ONE combined block
        anchors = {
            'location_diamond_cx': cx,
            'location_diamond_cy': dia_y,
            'apply_scf_left': PAD,
            'apply_scf_cy': scf_y + SCF_H // 2,
            'load_ratio_left': PAD,
            'load_ratio_cy': scf_y + SCF_H // 2,  # Same as apply_scf in Z0
            'static_load_right': w - PAD,  # RIGHT side, not left
            'static_load_cy': box1_y + STATIC_H // 2,
        }
    else:
        # Z1: 2.3 and 2.5a are SEPARATE blocks
        anchors = {
            'location_diamond_cx': cx,
            'location_diamond_cy': dia_y,
            'apply_scf_left': PAD,
            'apply_scf_cy': scf_y + SCF_H // 2,
            'load_ratio_left': PAD,
            'load_ratio_cy': lr_y + LR_H // 2,
            'static_load_right': w - PAD,  # RIGHT side, not left
            'static_load_cy': box1_y + STATIC_H // 2,
        }
    
    
    return svg, h, anchors



def _step3_geometry(x: int, y: int, D: LadderDims, data: Dict[str, Any]) -> Tuple[str, int]:
    """
    Step 3: Geometry Check - Location-dependent BS7910 limits
    
    Code reference:
        geom_ok, geom_msg = check_geometry_limits(
            self.crack_location, a, c, self.B, self.W, self.ri, p
        )
    
    Different checks per location:
    - EXTERNAL: a/B, 2c/W, a/2c limits (M.4.2)
    - INTERNAL: a/B, a/c, B/ri limits (M.4.3)
    - EMBEDDED: a/2c, 2c/W, a+2p limits (M.5)
    - PLATE: 2c/W, a/2c, a/B limits (M.3)
    - EDGE_PLATE: Same as EMBEDDED
    """
    # ===========================================================================
    # SPACING CONTROL PANEL
    # ===========================================================================
    
    if D == Z0:
        WIDTH_EXTRA = 30
        PAD = 14
        
        TITLE_TO_DIAMOND = 34
        DIAMOND_TO_PILLS = 35
        PILLS_TO_CHECK = 60
        CHECK_TO_BOTTOM = 16
        
        DIAMOND_R = 27
        PILL_H = 52
        PILL_GAP = 8
        CHECK_H = 50
        
    else:
        WIDTH_EXTRA = 70
        PAD = 16
        
        TITLE_TO_DIAMOND = 38
        DIAMOND_TO_PILLS = 42
        PILLS_TO_CHECK = 70
        CHECK_TO_BOTTOM = 20
        
        DIAMOND_R = 24
        PILL_H = 95
        PILL_GAP = 10
        CHECK_H = 70
    
    # ===========================================================================
    # END CONTROL PANEL
    # ===========================================================================
    
    w = D.box_w + WIDTH_EXTRA
    hdr = 28
    
    # Extract data
    wt = data.get('wt', 31.75)
    init_a = data.get('init_a', 2.0)
    init_2c = data.get('init_2c', 15.0)
    W_dim = data.get('W', 500.0)
    ri = data.get('ri', 150.0)
    p = data.get('p', 0.0)
    
    a_B = init_a / wt if wt > 0 else 0
    a_c = init_a / (init_2c / 2) if init_2c > 0 else 0
    
    crack_location = (
        data.get('crack_loc') or  
        'EXTERNAL'
    )
    if hasattr(crack_location, 'value'):
        crack_location = crack_location.value
    if isinstance(crack_location, str):
        crack_location = crack_location.upper().strip()
    
    loc_map = {
        'EXTERNAL': 0, 'EXT': 0,
        'INTERNAL': 1, 'INT': 1,
        'EMBEDDED': 2, 'EMB': 2,
        'PLATE': 3, 'PLT': 3,
        'EDGE_PLATE': 4, 'EDGE': 4, 'EPL': 4
    }
    loc_idx = loc_map.get(crack_location, 0)
    
    # Location-specific limit details
    loc_limits = [
        {  # EXTERNAL
            'id': 'EXT', 'name': 'EXTERNAL', 'ref': 'M.4.2',
            'checks': ['a/B ≤ 0.8', '2c ≤ 0.8W', 'a/2c ∈ (0,1]', 'a/B < f(a/c)'],
            'detail': 'Surface crack on OD',
        },
        {  # INTERNAL
            'id': 'INT', 'name': 'INTERNAL', 'ref': 'M.4.3',
            'checks': ['a/B ≤ 0.8', '0.1 ≤ a/c ≤ 1', 'B/ri ∈ [0.1,0.2]'],
            'detail': 'Surface crack on ID',
        },
        {  # EMBEDDED
            'id': 'EMB', 'name': 'EMBEDDED', 'ref': 'M.5',
            'checks': ['(a/2)/2c ≤ 1', '2c/W ≤ 0.5', 'a+2p < B'],
            'detail': 'Buried crack in wall',
        },
        {  # PLATE
            'id': 'PLT', 'name': 'PLATE', 'ref': 'M.3',
            'checks': ['2c ≤ 0.8W', 'a/2c ∈ (0,1]', 'a/B < f(a/c)'],
            'detail': 'Surface crack flat plate',
        },
        {  # EDGE_PLATE
            'id': 'EPL', 'name': 'EDGE_PLT', 'ref': 'M.3',
            'checks': ['(a/2)/2c ≤ 1', '2c/W ≤ 0.5', 'a+2p < B'],
            'detail': 'Embedded in flat plate',
        },
    ]
    
    layers = Layers()
    
    cx = w // 2
    
    if D == Z0:
        # ===================================================================
        # Z0: COMPACT FLOWCHART
        # ===================================================================
        
        # Title
        title_y = hdr + 18
        layers.add_elem(f'''
<text x="{PAD}" y="{title_y}" fill="{ORANGE}" font-size="{D.f_body + 1}" font-weight="600">BS7910 Dimension Limits</text>
<text x="{w - PAD}" y="{title_y}" fill="#64748b" font-size="{D.f_small}" text-anchor="end">by Location</text>
''')
        
        # Location Diamond
        dia_y = title_y + TITLE_TO_DIAMOND
        dia_svg, _ = render_diamond(cx, dia_y, DIAMOND_R, ORANGE, "Location?")
        layers.add_elem(dia_svg)
        layers.add_elem(f'<text x="{cx + DIAMOND_R + 8}" y="{dia_y + 4}" fill="#64748b" font-size="{D.f_small}">Col②</text>')
        
        # 5 Location Pills
        pill_y = dia_y + DIAMOND_R + DIAMOND_TO_PILLS
        pill_w = (w - 2*PAD - 4*PILL_GAP) // 5
        
        total_pills_w = 5 * pill_w + 4 * PILL_GAP
        start_x = (w - total_pills_w) // 2
        positions = [start_x + i * (pill_w + PILL_GAP) + pill_w // 2 for i in range(5)]
        positions[2] = cx
        
        split_n_to_positions(layers, cx, dia_y + DIAMOND_R, pill_y, ORANGE, positions, loc_idx)
        
        for i, loc in enumerate(loc_limits):
            sel = (i == loc_idx)
            px = positions[i] - pill_w // 2
            fill = f'{GREEN}20' if sel else '#f8fafc'
            stroke = GREEN if sel else '#e2e8f0'
            tc = GREEN if sel else '#94a3b8'
            sw = '2' if sel else '1'
            opacity = '1' if sel else '0.4'
            check = f'<circle cx="{px+pill_w-8}" cy="{pill_y+8}" r="4" fill="{GREEN}"/><text x="{px+pill_w-8}" y="{pill_y+11}" fill="white" font-size="5" text-anchor="middle">OK</text>' if sel else ''
            
            # Show first 2 checks only in Z0
            checks_text = ''.join([
                f'<text x="{positions[i]}" y="{pill_y + 28 + j*11}" fill="{tc}90" font-size="{D.f_tiny}" text-anchor="middle">{chk}</text>'
                for j, chk in enumerate(loc['checks'][:2])
            ])
            
            layers.add_elem(f'''<g opacity="{opacity}">
<rect x="{px}" y="{pill_y}" width="{pill_w}" height="{PILL_H}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
<text x="{positions[i]}" y="{pill_y + 14}" fill="{tc}" font-size="{D.f_label}" text-anchor="middle" font-weight="700">{loc['id']}</text>
{checks_text}
{check}
</g>''')
        
        # # Merge from pills to check box
        # merge_y = pill_y + PILL_H
        # check_y = merge_y + PILLS_TO_CHECK
        
        # merge_point_y = merge_y + (PILLS_TO_CHECK // 2)
        # merge_n_from_positions(layers, cx, merge_y, merge_point_y, ORANGE, positions, loc_idx)
        
        # add_dot(layers, cx, merge_point_y, ORANGE)
        # layers.add_conn('\n'.join([
        #     line_v(cx, merge_point_y + CONN_R, check_y - ARROW_H, ORANGE),
        #     arrow_down(cx, check_y, ORANGE),
        # ]), True)

        # Merge from pills directly to check box
        merge_y = pill_y + PILL_H
        check_y = merge_y + PILLS_TO_CHECK

        # Merge directly to check box (no intermediate point)
        merge_n_from_positions(layers, cx, merge_y, check_y, ORANGE, positions, loc_idx)
        
        # Check Result Box
        is_ok = a_B < 0.8 and a_c <= 1.0
        check_color = GREEN if is_ok else RED
        
        layers.add_elem(f'''
<rect x="{PAD}" y="{check_y}" width="{w-2*PAD}" height="{CHECK_H}" rx="6" fill="{check_color}08" stroke="{check_color}" stroke-width="2"/>
<text x="{cx}" y="{check_y + 20}" fill="{check_color}" font-size="{D.f_body}" text-anchor="middle" font-weight="600">All limits satisfied?</text>
<text x="{cx}" y="{check_y + 38}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">a/B={a_B:.3f}, a/c={a_c:.2f} -> {'OK OK' if is_ok else 'X FAIL'}</text>
''')
        
        h = check_y + CHECK_H + CHECK_TO_BOTTOM
        
    else:
        # ===================================================================
        # Z1: FULL DETAILED FLOWCHART
        # ===================================================================
        
        # Title
        title_y = hdr + 22
        layers.add_elem(f'''
<text x="{PAD}" y="{title_y}" fill="{ORANGE}" font-size="{D.f_body + 2}" font-weight="700">BS7910 Geometry Limits</text>
<text x="{w - PAD}" y="{title_y}" fill="#64748b" font-size="{D.f_body}" text-anchor="end">checkCrackDimLimits.m</text>
''')
        
        # Location Diamond
        dia_y = title_y + TITLE_TO_DIAMOND
        dia_svg, _ = render_diamond(cx, dia_y, DIAMOND_R, ORANGE, "Location?")
        layers.add_elem(dia_svg)
        layers.add_elem(f'<text x="{cx + DIAMOND_R + 10}" y="{dia_y + 5}" fill="#64748b" font-size="{D.f_body}">Col②</text>')
        
        # 5 Location Pills with full details
        pill_y = dia_y + DIAMOND_R + DIAMOND_TO_PILLS
        pill_w = (w - 2*PAD - 4*PILL_GAP) // 5
        
        total_pills_w = 5 * pill_w + 4 * PILL_GAP
        start_x = (w - total_pills_w) // 2
        positions = [start_x + i * (pill_w + PILL_GAP) + pill_w // 2 for i in range(5)]
        positions[2] = cx
        
        split_n_to_positions(layers, cx, dia_y + DIAMOND_R, pill_y, ORANGE, positions, loc_idx)
        
        for i, loc in enumerate(loc_limits):
            sel = (i == loc_idx)
            px = positions[i] - pill_w // 2
            fill = f'{GREEN}12' if sel else '#fafafa'
            stroke = GREEN if sel else '#e2e8f0'
            sw = '2.5' if sel else '1'
            opacity = '1' if sel else '0.35'
            tc = '#334155' if sel else '#94a3b8'
            hc = GREEN if sel else '#94a3b8'
            
            check = f'''<circle cx="{px+pill_w-12}" cy="{pill_y+12}" r="7" fill="{GREEN}"/>
<text x="{px+pill_w-12}" y="{pill_y+16}" fill="white" font-size="9" text-anchor="middle" font-weight="700">OK</text>''' if sel else ''
            
            # All checks for Z1
            checks_text = ''.join([
                f'<text x="{positions[i]}" y="{pill_y + 44 + j*14}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle">{chk}</text>'
                for j, chk in enumerate(loc['checks'])
            ])
            
            layers.add_elem(f'''<g opacity="{opacity}">
<rect x="{px}" y="{pill_y}" width="{pill_w}" height="{PILL_H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
{check}
<text x="{positions[i]}" y="{pill_y + 18}" fill="{hc}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">{loc['name']}</text>
<text x="{positions[i]}" y="{pill_y + 32}" fill="{ORANGE}" font-size="{D.f_small}" text-anchor="middle">{loc['ref']}</text>
{checks_text}
</g>''')
        
        # # Merge from pills to check box
        # merge_y = pill_y + PILL_H
        # check_y = merge_y + PILLS_TO_CHECK
        
        # merge_point_y = merge_y + (PILLS_TO_CHECK // 2)
        # merge_n_from_positions(layers, cx, merge_y, merge_point_y, ORANGE, positions, loc_idx)
        
        # add_dot(layers, cx, merge_point_y, ORANGE)
        # layers.add_conn('\n'.join([
        #     line_v(cx, merge_point_y + CONN_R, check_y - ARROW_H, ORANGE),
        #     arrow_down(cx, check_y, ORANGE),
        # ]), True)

        # Merge from pills directly to check box
        merge_y = pill_y + PILL_H
        check_y = merge_y + PILLS_TO_CHECK

        # Merge directly to check box (no intermediate point)
        merge_n_from_positions(layers, cx, merge_y, check_y, ORANGE, positions, loc_idx)
        
        # Check Result Box with details
        is_ok = a_B < 0.8 and a_c <= 1.0
        check_color = GREEN if is_ok else RED
        
        layers.add_elem(f'''
<rect x="{PAD}" y="{check_y}" width="{w-2*PAD}" height="{CHECK_H}" rx="8" fill="{check_color}05" stroke="{check_color}" stroke-width="2"/>
<text x="{PAD + 12}" y="{check_y + 22}" fill="{check_color}" font-size="{D.f_body + 1}" font-weight="700">Geometry Limits Check</text>
<text x="{PAD + 12}" y="{check_y + 42}" fill="#334155" font-size="{D.f_body}">Current: a={init_a:.2f}mm, 2c={init_2c:.1f}mm, B={wt:.1f}mm</text>
<text x="{PAD + 12}" y="{check_y + 60}" fill="#64748b" font-size="{D.f_small}">a/B = {a_B:.4f}, a/c = {a_c:.3f} -> {'OK Within limits' if is_ok else 'X Limit exceeded'}</text>
''')
        
        h = check_y + CHECK_H + CHECK_TO_BOTTOM
    
    # Input source label
    input_h = 55 if D == Z1 else 42
    input_svg = f'''
<rect x="{-62}" y="{h//2 - input_h//2}" width="52" height="{input_h}" rx="6" fill="{ORANGE}10" stroke="{ORANGE}" stroke-dasharray="4,2"/>
<text x="{-36}" y="{h//2 - input_h//2 + 18}" fill="{ORANGE}" font-size="{D.f_label + 1}" text-anchor="middle" font-weight="600">Col②④</text>
<text x="{-36}" y="{h//2 - input_h//2 + 34}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">Loc+</text>
<text x="{-36}" y="{h//2 - input_h//2 + 46}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">Geom</text>
<line x1="-10" y1="{h//2}" x2="0" y2="{h//2}" stroke="{ORANGE}" stroke-dasharray="3,2"/>
'''
    
    svg = f'''<g transform="translate({x - w//2},{y})">
{input_svg}
<rect width="{w}" height="{h}" rx="12" fill="white" stroke="{ORANGE}" stroke-width="2" filter="url(#shadow)"/>
<rect width="{w}" height="{hdr}" rx="12" fill="{ORANGE}"/>
<rect y="{hdr-10}" width="{w}" height="10" fill="{ORANGE}"/>
<circle cx="20" cy="{hdr//2}" r="11" fill="white"/>
<text x="20" y="{hdr//2+4}" fill="{ORANGE}" font-size="{D.f_title}" text-anchor="middle" font-weight="700">3</text>
<text x="{w//2 + 12}" y="{hdr//2+4}" fill="white" font-size="{D.f_title}" text-anchor="middle" font-weight="600">Geometry Check</text>
{layers.render()}
</g>'''
    
    anchors = {
        'location_diamond_cx': cx,
        'location_diamond_cy': dia_y,
        'location_diamond_right': cx + DIAMOND_R,  # Right edge of diamond
        'geom_check_right': w - PAD,
        'geom_check_top': hdr,  # Top of content area (below header)
        'all_limits_right': w - PAD,
        'all_limits_cy': check_y + CHECK_H // 2,  # Center of check result box
    }

    return svg, h, anchors




def _step4_calculate_k(x: int, y: int, D: LadderDims, data: Dict[str, Any]) -> Tuple[str, int]:
    """
    Step 4: Calculate ΔK (DYNAMIC - per histogram bin)
    
    Unlike Step 2 (static safety check with Pm0=444, Pb0=0),
    this step uses ACTUAL histogram bin stresses to calculate:
    - ΔK90 -> feeds da/dN in Paris law
    - ΔK0  -> feeds dc/dN in Paris law
    
    Code reference:
        K90, K0 = self._calculate_K(a, c, p, Pm, Pb)  # Pm,Pb from histogram
    """
    # ===========================================================================
    # SPACING CONTROL PANEL
    # ===========================================================================
    
    if D == Z0:
        WIDTH_EXTRA = 70
        PAD = 14
        
        TITLE_TO_CONTEXT = 15
        CONTEXT_TO_DIAMOND = 35
        DIAMOND_TO_PILLS = 26
        PILLS_TO_Y = 38
        Y_TO_K = 50
        K_TO_OUTPUT = 40
        OUTPUT_TO_BOTTOM = 14
        
        DIAMOND_R = 30
        CONTEXT_H = 48
        PILL_H = 60
        PILL_GAP = 8
        Y_BOX_H = 58
        K_BOX_H = 52
        OUTPUT_H = 62
        
    else:
        WIDTH_EXTRA = 140
        PAD = 16
        
        TITLE_TO_CONTEXT = 20
        CONTEXT_TO_DIAMOND = 45
        DIAMOND_TO_PILLS = 35
        PILLS_TO_Y = 48
        Y_TO_K = 60
        K_TO_OUTPUT = 45
        OUTPUT_TO_BOTTOM = 18
        
        DIAMOND_R = 30
        CONTEXT_H = 105
        PILL_H = 115
        PILL_GAP = 10
        Y_BOX_H = 125
        K_BOX_H = 105
        OUTPUT_H = 125
    
    w = D.box_w + WIDTH_EXTRA
    hdr = 28
    
    # Extract data
    crack_location = (
        data.get('crack_location') or 
        data.get('location') or 
        data.get('crack_loc') or
        'EXTERNAL'
    )
    if hasattr(crack_location, 'value'):
        crack_location = crack_location.value
    if isinstance(crack_location, str):
        crack_location = crack_location.upper().strip()
    
    loc_map = {
        'EXTERNAL': 0, 'EXT': 0,
        'INTERNAL': 1, 'INT': 1,
        'EMBEDDED': 2, 'EMB': 2,
        'PLATE': 3, 'PLT': 3,
        'EDGE_PLATE': 4, 'EDGE': 4, 'EPL': 4
    }
    loc_idx = loc_map.get(crack_location, 0)
    
    # Location-specific details
    loc_k_details = [
        {'id': 'EXT', 'name': 'EXTERNAL', 'where': 'Pipe OD', 'sif': 'm734', 'mk': 'Calc', 'a_k': 'a'},
        {'id': 'INT', 'name': 'INTERNAL', 'where': 'Pipe ID', 'sif': 'm732', 'mk': 'Calc', 'a_k': 'a'},
        {'id': 'EMB', 'name': 'EMBEDDED', 'where': 'Buried', 'sif': 'm736', 'mk': '=1', 'a_k': 'a/2'},
        {'id': 'PLT', 'name': 'PLATE', 'where': 'Flat srf', 'sif': 'm734', 'mk': '=1', 'a_k': 'a'},
        {'id': 'EPL', 'name': 'EDGE_PLT', 'where': 'Flat emb', 'sif': 'm43', 'mk': '=1', 'a_k': 'a'},
    ]
    
    layers = Layers()
    
    cx = w // 2
    left_x = w // 4 + 15
    right_x = 3 * w // 4 - 15
    
    if D == Z0:
        # ===================================================================
        # Z0: COMPACT LAYOUT
        # ===================================================================
        
        # Title
        title_y = hdr + 16
        layers.add_elem(f'''
<text x="{PAD}" y="{title_y}" fill="{PURPLE}" font-size="{D.f_body + 1}" font-weight="600">Calculate ΔK</text>
<text x="{w - PAD}" y="{title_y}" fill="{AMBER}" font-size="{D.f_small}" text-anchor="end" font-weight="600">DYNAMIC</text>
''')
        
        # Context box - DYNAMIC vs STATIC
        ctx_y = title_y + TITLE_TO_CONTEXT
        layers.add_elem(f'''
<rect x="{PAD}" y="{ctx_y}" width="{w-2*PAD}" height="{CONTEXT_H}" rx="5" fill="{AMBER}10" stroke="{AMBER}"/>
<text x="{PAD + 10}" y="{ctx_y + 14}" fill="{AMBER}" font-size="{D.f_body}" font-weight="600">⚡ Uses histogram bin stress (Pm, Pb)</text>
<text x="{PAD + 10}" y="{ctx_y + 28}" fill="#64748b" font-size="{D.f_small}">Unlike Step 2 (static Pm0=444, Pb0=0)</text>
<text x="{PAD + 10}" y="{ctx_y + 42}" fill="#64748b" font-size="{D.f_small}">Output: ΔK for Paris law growth rates</text>
''')
        
        # Location Diamond
        dia_y = ctx_y + CONTEXT_H + CONTEXT_TO_DIAMOND
        dia_svg, _ = render_diamond(cx, dia_y, DIAMOND_R, PURPLE, "Location?")
        layers.add_elem(dia_svg)
        
        # 5 Location Pills
        pill_y = dia_y + DIAMOND_R + DIAMOND_TO_PILLS
        pill_w = (w - 2*PAD - 4*PILL_GAP) // 5
        
        total_pills_w = 5 * pill_w + 4 * PILL_GAP
        start_x = (w - total_pills_w) // 2
        positions = [start_x + i * (pill_w + PILL_GAP) + pill_w // 2 for i in range(5)]
        positions[2] = cx
        
        split_n_to_positions(layers, cx, dia_y + DIAMOND_R, pill_y, PURPLE, positions, loc_idx)
        
        for i, loc in enumerate(loc_k_details):
            sel = (i == loc_idx)
            px = positions[i] - pill_w // 2
            fill = f'{GREEN}20' if sel else '#f8fafc'
            stroke = GREEN if sel else '#e2e8f0'
            tc = GREEN if sel else '#94a3b8'
            sw = '2' if sel else '1'
            opacity = '1' if sel else '0.4'
            check = f'<circle cx="{px+pill_w-7}" cy="{pill_y+7}" r="4" fill="{GREEN}"/><text x="{px+pill_w-7}" y="{pill_y+10}" fill="white" font-size="5" text-anchor="middle">OK</text>' if sel else ''
            
            a_color = RED if loc['a_k'] == 'a/2' else tc
            
            layers.add_elem(f'''<g opacity="{opacity}">
<rect x="{px}" y="{pill_y}" width="{pill_w}" height="{PILL_H}" rx="5" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
<text x="{positions[i]}" y="{pill_y + 12}" fill="{tc}" font-size="{D.f_label}" text-anchor="middle" font-weight="700">{loc['id']}</text>
<text x="{positions[i]}" y="{pill_y + 25}" fill="{tc}90" font-size="{D.f_tiny}" text-anchor="middle">{loc['sif']}</text>
<text x="{positions[i]}" y="{pill_y + 37}" fill="{tc}90" font-size="{D.f_tiny}" text-anchor="middle">Mk:{loc['mk']}</text>
<text x="{positions[i]}" y="{pill_y + 48}" fill="{a_color}" font-size="{D.f_tiny}" text-anchor="middle">√π·{loc['a_k']}</text>
{check}
</g>''')
        
        # Merge from pills
        # merge_y = pill_y + PILL_H
        # y_box_y = merge_y + PILLS_TO_Y
        
        # merge_point_y = merge_y + (PILLS_TO_Y // 2)
        # merge_n_from_positions(layers, cx, merge_y, merge_point_y, PURPLE, positions, loc_idx)
        
        # add_dot(layers, cx, merge_point_y, PURPLE)
        # layers.add_conn('\n'.join([
        #     line_v(cx, merge_point_y + CONN_R, y_box_y - ARROW_H, PURPLE),
        #     arrow_down(cx, y_box_y, PURPLE),
        # ]), True)
        merge_y = pill_y + PILL_H
        y_box_y = merge_y + PILLS_TO_Y

        # Merge directly to Y box (no intermediate point)
        merge_n_from_positions(layers, cx, merge_y, y_box_y, PURPLE, positions, loc_idx)
        
        # Y Factor Box
        layers.add_elem(f'''
<rect x="{PAD}" y="{y_box_y}" width="{w-2*PAD}" height="{Y_BOX_H}" rx="6" fill="{PURPLE}08" stroke="{PURPLE}" stroke-width="1.5"/>
<text x="{PAD + 10}" y="{y_box_y + 16}" fill="{PURPLE}" font-size="{D.f_body}" font-weight="600">Y Factor Assembly</text>
<text x="{PAD + 10}" y="{y_box_y + 30}" fill="#64748b" font-size="{D.f_small}">Y = M · fw · kt · Mk · Mm</text>
<text x="{PAD + 10}" y="{y_box_y + 44}" fill="{PURPLE}" font-size="{D.f_body}" font-weight="600">ΔK = Y × Δσ × √(πa)</text>
<text x="{w - PAD - 10}" y="{y_box_y + 44}" fill="#94a3b8" font-size="{D.f_tiny}" text-anchor="end">Δσ from histogram</text>
''')
        
        # Split to ΔK90 and ΔK0
        k_y = y_box_y + Y_BOX_H + Y_TO_K
        k_box_w = (w - 2*PAD - 20) // 2
        
        split2_sym(layers, cx, y_box_y + Y_BOX_H, (right_x - left_x) // 2, k_y, PURPLE, True, True)
        
        # ΔK90 box
        layers.add_elem(f'''
<rect x="{PAD}" y="{k_y}" width="{k_box_w}" height="{K_BOX_H}" rx="5" fill="{CYAN}15" stroke="{CYAN}" stroke-width="1.5"/>
<text x="{PAD + k_box_w//2}" y="{k_y + 14}" fill="{CYAN}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">ΔK₉₀</text>
<text x="{PAD + k_box_w//2}" y="{k_y + 28}" fill="#64748b" font-size="{D.f_tiny}" text-anchor="middle">Deepest point (θ=90°)</text>
<text x="{PAD + k_box_w//2}" y="{k_y + 44}" fill="{CYAN}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">-> da/dN</text>
''')
        
        # ΔK0 box
        layers.add_elem(f'''
<rect x="{w - PAD - k_box_w}" y="{k_y}" width="{k_box_w}" height="{K_BOX_H}" rx="5" fill="{BLUE}15" stroke="{BLUE}" stroke-width="1.5"/>
<text x="{w - PAD - k_box_w//2}" y="{k_y + 14}" fill="{BLUE}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">ΔK₀</text>
<text x="{w - PAD - k_box_w//2}" y="{k_y + 28}" fill="#64748b" font-size="{D.f_tiny}" text-anchor="middle">Surface point (θ=0°)</text>
<text x="{w - PAD - k_box_w//2}" y="{k_y + 44}" fill="{BLUE}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">-> dc/dN</text>
''')
        
        # Output
        out_y = k_y + K_BOX_H + K_TO_OUTPUT
        
        merge2_to_arrow(layers, cx, k_y + K_BOX_H, (right_x - left_x) // 2, out_y, PURPLE, True, True)
        
        layers.add_elem(f'''
<rect x="{PAD}" y="{out_y}" width="{w-2*PAD}" height="{OUTPUT_H}" rx="5" fill="{GREEN}08" stroke="{GREEN}" stroke-width="1.5"/>
<text x="{PAD + 10}" y="{out_y + 14}" fill="{GREEN}" font-size="{D.f_body}" font-weight="600">📤 Output to Step 5</text>
<text x="{PAD + 10}" y="{out_y + 30}" fill="#334155" font-size="{D.f_small}">ΔK₉₀ -> Paris law -> da/dN (depth)</text>
<text x="{PAD + 10}" y="{out_y + 44}" fill="#334155" font-size="{D.f_small}">ΔK₀ -> Paris law -> dc/dN (length)</text>
<text x="{PAD + 10}" y="{out_y + 58}" fill="#94a3b8" font-size="{D.f_tiny}">Also: Kr_dyn, Lr_dyn stored for plotting</text>
''')
        
        h = out_y + OUTPUT_H + OUTPUT_TO_BOTTOM
        
    else:
        # ===================================================================
        # Z1: FULL EDUCATIONAL DETAIL
        # ===================================================================
        
        # Title with DYNAMIC badge
        title_y = hdr + 20
        layers.add_elem(f'''
<text x="{PAD}" y="{title_y}" fill="{PURPLE}" font-size="{D.f_body + 2}" font-weight="700">Calculate ΔK - Stress Intensity Range</text>
<rect x="{w - PAD - 75}" y="{title_y - 14}" width="70" height="20" rx="4" fill="{AMBER}" />
<text x="{w - PAD - 40}" y="{title_y}" fill="white" font-size="{D.f_small}" text-anchor="middle" font-weight="700">DYNAMIC</text>
''')
        
        # Context box - KEY DIFFERENCE from Step 2
        ctx_y = title_y + TITLE_TO_CONTEXT
        layers.add_elem(f'''
<rect x="{PAD}" y="{ctx_y}" width="{w-2*PAD}" height="{CONTEXT_H}" rx="6" fill="{AMBER}08" stroke="{AMBER}" stroke-width="2"/>
<text x="{PAD + 12}" y="{ctx_y + 20}" fill="{AMBER}" font-size="{D.f_body + 1}" font-weight="700">⚡ DYNAMIC Calculation (differs from Step 2!)</text>

<rect x="{PAD + 12}" y="{ctx_y + 30}" width="{(w-2*PAD-36)//2}" height="55" rx="4" fill="#fee2e2" stroke="{RED}40"/>
<text x="{PAD + 20}" y="{ctx_y + 46}" fill="{RED}" font-size="{D.f_body}" font-weight="600">Step 2 (Static)</text>
<text x="{PAD + 20}" y="{ctx_y + 62}" fill="#64748b" font-size="{D.f_small}">Pm0 = 444 MPa (fixed)</text>
<text x="{PAD + 20}" y="{ctx_y + 78}" fill="#64748b" font-size="{D.f_small}">Pb0 = 0 MPa (fixed)</text>

<rect x="{cx + 6}" y="{ctx_y + 30}" width="{(w-2*PAD-36)//2}" height="55" rx="4" fill="{GREEN}15" stroke="{GREEN}"/>
<text x="{cx + 14}" y="{ctx_y + 46}" fill="{GREEN}" font-size="{D.f_body}" font-weight="600">Step 4 (Dynamic) <- HERE</text>
<text x="{cx + 14}" y="{ctx_y + 62}" fill="#334155" font-size="{D.f_small}">Pm = histogram bin stress</text>
<text x="{cx + 14}" y="{ctx_y + 78}" fill="#334155" font-size="{D.f_small}">Pb = histogram bin stress</text>

<text x="{PAD + 12}" y="{ctx_y + 95}" fill="#64748b" font-size="{D.f_small}">Step 2 asks: "Is crack safe under worst-case load?" | Step 4 asks: "How fast does crack grow under THIS load?"</text>
''')
        
        # Location Diamond
        dia_y = ctx_y + CONTEXT_H + CONTEXT_TO_DIAMOND
        dia_svg, _ = render_diamond(cx, dia_y, DIAMOND_R, PURPLE, "Location?")
        layers.add_elem(dia_svg)
        layers.add_elem(f'<text x="{cx + DIAMOND_R + 10}" y="{dia_y + 5}" fill="#64748b" font-size="{D.f_body}">Col②</text>')
        
        layers.add_elem(f'''
<text x="{PAD}" y="{dia_y - 8}" fill="#64748b" font-size="{D.f_small}">Location determines SIF function and Mk factors (same logic as Step 2, different stress input)</text>
''')
        
        # 5 Location Pills
        pill_y = dia_y + DIAMOND_R + DIAMOND_TO_PILLS
        pill_w = (w - 2*PAD - 4*PILL_GAP) // 5
        
        total_pills_w = 5 * pill_w + 4 * PILL_GAP
        start_x = (w - total_pills_w) // 2
        positions = [start_x + i * (pill_w + PILL_GAP) + pill_w // 2 for i in range(5)]
        positions[2] = cx
        
        split_n_to_positions(layers, cx, dia_y + DIAMOND_R, pill_y, PURPLE, positions, loc_idx)
        
        for i, loc in enumerate(loc_k_details):
            sel = (i == loc_idx)
            px = positions[i] - pill_w // 2
            fill = f'{GREEN}12' if sel else '#fafafa'
            stroke = GREEN if sel else '#e2e8f0'
            sw = '2.5' if sel else '1'
            opacity = '1' if sel else '0.35'
            tc = '#334155' if sel else '#94a3b8'
            hc = GREEN if sel else '#94a3b8'
            
            check = f'''<circle cx="{px+pill_w-12}" cy="{pill_y+12}" r="7" fill="{GREEN}"/>
<text x="{px+pill_w-12}" y="{pill_y+16}" fill="white" font-size="9" text-anchor="middle" font-weight="700">OK</text>''' if sel else ''
            
            a_color = RED if loc['a_k'] == 'a/2' else tc
            a_weight = '700' if loc['a_k'] == 'a/2' else '400'
            
            special = ''
            if loc['a_k'] == 'a/2' and sel:
                special = f'''<rect x="{px + 4}" y="{pill_y + 95}" width="{pill_w - 8}" height="16" rx="3" fill="{RED}20"/>
<text x="{positions[i]}" y="{pill_y + 106}" fill="{RED}" font-size="{D.f_tiny}" text-anchor="middle">! Uses a/2!</text>'''
            
            layers.add_elem(f'''<g opacity="{opacity}">
<rect x="{px}" y="{pill_y}" width="{pill_w}" height="{PILL_H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
{check}
<text x="{positions[i]}" y="{pill_y + 18}" fill="{hc}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">{loc['name']}</text>
<text x="{positions[i]}" y="{pill_y + 34}" fill="{tc}" font-size="{D.f_tiny}" text-anchor="middle">{loc['where']}</text>

<line x1="{px + 8}" y1="{pill_y + 42}" x2="{px + pill_w - 8}" y2="{pill_y + 42}" stroke="{stroke}"/>

<text x="{positions[i]}" y="{pill_y + 58}" fill="{BLUE}" font-size="{D.f_small}" text-anchor="middle" font-weight="500">SIF: {loc['sif']}</text>
<text x="{positions[i]}" y="{pill_y + 74}" fill="{CYAN}" font-size="{D.f_small}" text-anchor="middle">Mk: {loc['mk']}</text>
<text x="{positions[i]}" y="{pill_y + 90}" fill="{a_color}" font-size="{D.f_small}" text-anchor="middle" font-weight="{a_weight}">√(π·{loc['a_k']})</text>
{special}
</g>''')
        
        # Merge from pills
        # merge_y = pill_y + PILL_H
        # y_box_y = merge_y + PILLS_TO_Y
        
        # merge_point_y = merge_y + (PILLS_TO_Y // 2)
        # merge_n_from_positions(layers, cx, merge_y, merge_point_y, PURPLE, positions, loc_idx)
        
        # add_dot(layers, cx, merge_point_y, PURPLE)
        # layers.add_conn('\n'.join([
        #     line_v(cx, merge_point_y + CONN_R, y_box_y - ARROW_H, PURPLE),
        #     arrow_down(cx, y_box_y, PURPLE),
        # ]), True)

        # Merge from pills directly to Y box
        merge_y = pill_y + PILL_H
        y_box_y = merge_y + PILLS_TO_Y

        # Merge directly to Y box (no intermediate point)
        merge_n_from_positions(layers, cx, merge_y, y_box_y, PURPLE, positions, loc_idx)
        
        # Y Factor Box - DETAILED
        layers.add_elem(f'''
<rect x="{PAD}" y="{y_box_y}" width="{w-2*PAD}" height="{Y_BOX_H}" rx="8" fill="{PURPLE}08" stroke="{PURPLE}" stroke-width="2"/>
<text x="{PAD + 12}" y="{y_box_y + 20}" fill="{PURPLE}" font-size="{D.f_body + 1}" font-weight="700">Geometry Correction Factors (Y)</text>

<text x="{PAD + 12}" y="{y_box_y + 40}" fill="#334155" font-size="{D.f_body}">Basic: K = σ√(πa) - but real cracks need geometry corrections</text>

<rect x="{PAD + 12}" y="{y_box_y + 48}" width="{w - 2*PAD - 24}" height="44" rx="4" fill="#f8fafc" stroke="#e2e8f0"/>
<text x="{PAD + 20}" y="{y_box_y + 64}" fill="#64748b" font-size="{D.f_small}">M = bulging · fw = finite width · kt = weld SCF (Col①)</text>
<text x="{PAD + 20}" y="{y_box_y + 80}" fill="#64748b" font-size="{D.f_small}">Mk = weld toe magnification · Mm,Mb = geometry factors from SIF function</text>

<line x1="{PAD + 12}" y1="{y_box_y + 96}" x2="{w - PAD - 12}" y2="{y_box_y + 96}" stroke="{PURPLE}40"/>

<text x="{PAD + 12}" y="{y_box_y + 114}" fill="{PURPLE}" font-size="{D.f_body + 1}" font-weight="700">ΔK = Y × Δσ × √(πa)</text>
<text x="{w - PAD - 12}" y="{y_box_y + 114}" fill="{AMBER}" font-size="{D.f_body}" text-anchor="end" font-weight="600">Δσ from histogram bin ⚡</text>
''')
        
        # Split explanation + boxes
        k_y = y_box_y + Y_BOX_H + Y_TO_K
        k_box_w = (w - 2*PAD - 30) // 2
        
        layers.add_elem(f'''
<text x="{cx}" y="{y_box_y + Y_BOX_H + 14}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">Crack grows in TWO directions -> need ΔK for each point:</text>
''')
        
        split2_sym(layers, cx, y_box_y + Y_BOX_H + 20, (right_x - left_x) // 2, k_y, PURPLE, True, True)
        
        # ΔK90 box with diagram
        layers.add_elem(f'''
<rect x="{PAD}" y="{k_y}" width="{k_box_w}" height="{K_BOX_H}" rx="6" fill="{CYAN}10" stroke="{CYAN}" stroke-width="2"/>
<text x="{PAD + k_box_w//2}" y="{k_y + 18}" fill="{CYAN}" font-size="{D.f_body + 1}" text-anchor="middle" font-weight="700">ΔK₉₀ - Deepest Point</text>

<text x="{PAD + 12}" y="{k_y + 40}" fill="#334155" font-size="{D.f_body}">At θ=90° (bottom of crack)</text>
<text x="{PAD + 12}" y="{k_y + 58}" fill="#64748b" font-size="{D.f_small}">Higher ΔK₉₀ -> faster depth growth</text>

<text x="{PAD + 12}" y="{k_y + 80}" fill="{CYAN}" font-size="{D.f_body}" font-weight="700">Feeds: da/dN = C × ΔK₉₀^m</text>
<text x="{PAD + 12}" y="{k_y + 96}" fill="#64748b" font-size="{D.f_small}">How fast 'a' increases per cycle</text>

<rect x="{PAD + k_box_w - 45}" y="{k_y + 40}" width="35" height="45" rx="3" fill="{CYAN}20" stroke="{CYAN}"/>
<text x="{PAD + k_box_w - 27}" y="{k_y + 65}" fill="{CYAN}" font-size="20" text-anchor="middle">↓</text>
<text x="{PAD + k_box_w - 27}" y="{k_y + 80}" fill="{CYAN}" font-size="{D.f_tiny}" text-anchor="middle">depth</text>
''')
        
        # ΔK0 box with diagram
        layers.add_elem(f'''
<rect x="{w - PAD - k_box_w}" y="{k_y}" width="{k_box_w}" height="{K_BOX_H}" rx="6" fill="{BLUE}10" stroke="{BLUE}" stroke-width="2"/>
<text x="{w - PAD - k_box_w//2}" y="{k_y + 18}" fill="{BLUE}" font-size="{D.f_body + 1}" text-anchor="middle" font-weight="700">ΔK₀ - Surface Point</text>

<text x="{w - PAD - k_box_w + 12}" y="{k_y + 40}" fill="#334155" font-size="{D.f_body}">At θ=0° (ends of crack)</text>
<text x="{w - PAD - k_box_w + 12}" y="{k_y + 58}" fill="#64748b" font-size="{D.f_small}">Higher ΔK₀ -> faster length growth</text>

<text x="{w - PAD - k_box_w + 12}" y="{k_y + 80}" fill="{BLUE}" font-size="{D.f_body}" font-weight="700">Feeds: dc/dN = C × ΔK₀^m</text>
<text x="{w - PAD - k_box_w + 12}" y="{k_y + 96}" fill="#64748b" font-size="{D.f_small}">How fast 'c' increases per cycle</text>

<rect x="{w - PAD - 45}" y="{k_y + 40}" width="35" height="45" rx="3" fill="{BLUE}20" stroke="{BLUE}"/>
<text x="{w - PAD - 27}" y="{k_y + 65}" fill="{BLUE}" font-size="20" text-anchor="middle">↔</text>
<text x="{w - PAD - 27}" y="{k_y + 80}" fill="{BLUE}" font-size="{D.f_tiny}" text-anchor="middle">length</text>
''')
        
        # Output section
        out_y = k_y + K_BOX_H + K_TO_OUTPUT
        
        merge2_to_arrow(layers, cx, k_y + K_BOX_H, (right_x - left_x) // 2, out_y, PURPLE, True, True)
        
        layers.add_elem(f'''
<rect x="{PAD}" y="{out_y}" width="{w-2*PAD}" height="{OUTPUT_H}" rx="6" fill="{GREEN}08" stroke="{GREEN}" stroke-width="2"/>
<text x="{PAD + 12}" y="{out_y + 20}" fill="{GREEN}" font-size="{D.f_body + 1}" font-weight="700">📤 Output -> Step 5 (Paris Law)</text>

<rect x="{PAD + 12}" y="{out_y + 30}" width="{w - 2*PAD - 24}" height="50" rx="4" fill="white" stroke="{GREEN}40"/>
<text x="{PAD + 24}" y="{out_y + 48}" fill="{CYAN}" font-size="{D.f_body}" font-weight="600">ΔK₉₀</text>
<text x="{PAD + 80}" y="{out_y + 48}" fill="#334155" font-size="{D.f_body}">-> da/dN (depth growth rate)</text>
<text x="{PAD + 24}" y="{out_y + 68}" fill="{BLUE}" font-size="{D.f_body}" font-weight="600">ΔK₀</text>
<text x="{PAD + 80}" y="{out_y + 68}" fill="#334155" font-size="{D.f_body}">-> dc/dN (length growth rate)</text>

<text x="{w - PAD - 12}" y="{out_y + 58}" fill="#64748b" font-size="{D.f_small}" text-anchor="end">Main outputs!</text>

<line x1="{PAD + 12}" y1="{out_y + 88}" x2="{w - PAD - 12}" y2="{out_y + 88}" stroke="{GREEN}30"/>

<text x="{PAD + 12}" y="{out_y + 104}" fill="#94a3b8" font-size="{D.f_small}">Also calculated: Kr_dyn = K/Kmat, Lr_dyn = σref/σy (stored for FAD trajectory plotting only)</text>
<text x="{PAD + 12}" y="{out_y + 118}" fill="#94a3b8" font-size="{D.f_small}">These are NOT used for decisions - Step 2's static Kr,Lr handle the safety check</text>
''')
        
        h = out_y + OUTPUT_H + OUTPUT_TO_BOTTOM
    
    # Input source label
    input_h = 95 if D == Z1 else 70
    input_svg = f'''
<rect x="{-78}" y="{h//2 - input_h//2}" width="68" height="{input_h}" rx="6" fill="{PURPLE}10" stroke="{PURPLE}" stroke-dasharray="4,2"/>
<text x="{-44}" y="{h//2 - input_h//2 + 14}" fill="{PURPLE}" font-size="{D.f_label + 1}" text-anchor="middle" font-weight="600">INPUTS</text>
<text x="{-44}" y="{h//2 - input_h//2 + 28}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">① kt (SCF)</text>
<text x="{-44}" y="{h//2 - input_h//2 + 42}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">② Location</text>
<text x="{-44}" y="{h//2 - input_h//2 + 56}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">③④ a,c,B</text>
<text x="{-44}" y="{h//2 - input_h//2 + 70}" fill="{AMBER}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">⑥ Pm,Pb</text>
<text x="{-44}" y="{h//2 - input_h//2 + 84}" fill="#94a3b8" font-size="{D.f_tiny}" text-anchor="middle">(histogram)</text>
<line x1="-10" y1="{h//2}" x2="0" y2="{h//2}" stroke="{PURPLE}" stroke-dasharray="3,2"/>
'''
    
    svg = f'''<g transform="translate({x - w//2},{y})">
{input_svg}
<rect width="{w}" height="{h}" rx="12" fill="white" stroke="{PURPLE}" stroke-width="2" filter="url(#shadow)"/>
<rect width="{w}" height="{hdr}" rx="12" fill="{PURPLE}"/>
<rect y="{hdr-10}" width="{w}" height="10" fill="{PURPLE}"/>
<circle cx="20" cy="{hdr//2}" r="11" fill="white"/>
<text x="20" y="{hdr//2+4}" fill="{PURPLE}" font-size="{D.f_title}" text-anchor="middle" font-weight="700">4</text>
<text x="{w//2 + 12}" y="{hdr//2+4}" fill="white" font-size="{D.f_title}" text-anchor="middle" font-weight="600">Calculate ΔK</text>
{layers.render()}
</g>'''
    
    anchors = {
        'location_diamond_cx': cx,
        'location_diamond_cy': dia_y,
        'location_diamond_left': cx - DIAMOND_R,  # Left edge of diamond
        'y_factor_left': PAD,  # Right edge of Y Factor box
        'y_factor_cy': y_box_y + Y_BOX_H // 2,
        'calc_left': PAD,  # Left edge for lane calculation
        'y_factor_right': w - PAD,
        'context_right': w - PAD,
        'context_cy': ctx_y + CONTEXT_H // 2,
    }

    return svg, h, anchors


def _delta_k_diamond(x: int, y: int, D: LadderDims, data: Dict[str, Any]) -> Tuple[str, int]:
    """
    ΔK Decision Diamond - Determines Paris Law regime
    
    All three regimes shown as active (checked during every cycle).
    """
    if D == Z0:
        DIAMOND_R = 22
        PILL_W = 95
        PILL_H = 58
        PILL_GAP = 8
        V_GAP_DIA_TO_PILLS = 35
        V_GAP_PILLS_TO_NOTE = 35
        NOTE_H = 32
        NOTE_W = 150
    else:
        DIAMOND_R = 28
        PILL_W = 150
        PILL_H = 135
        PILL_GAP = 12
        V_GAP_DIA_TO_PILLS = 45
        V_GAP_PILLS_TO_NOTE = 45
        NOTE_H = 75
        NOTE_W = 290
    
    # Extract Paris law parameters
    paris = data.get('paris_law', {})
    C1 = paris.get('C1', 1.29e-12)
    m1 = paris.get('m1', 2.88)
    C2 = paris.get('C2', 1.29e-12)
    m2 = paris.get('m2', 2.88)
    dK_th = paris.get('delta_K_th', 63)
    dK_trans = paris.get('delta_K_transition', 196)
    
    layers = Layers()
    
    # Calculate positions
    total_w = 3 * PILL_W + 2 * PILL_GAP
    left_cx = x - PILL_W - PILL_GAP
    center_cx = x
    right_cx = x + PILL_W + PILL_GAP
    positions = [left_cx, center_cx, right_cx]
    
    curr_y = y
    
    # ===========================================================================
    # DIAMOND
    # ===========================================================================
    
    dia_y = curr_y + DIAMOND_R
    dia_svg, _ = render_diamond(x, dia_y, DIAMOND_R, ORANGE, "ΔK?")
    layers.add_elem(dia_svg)
    
    if D == Z1:
        layers.add_elem(f'''
<text x="{x + DIAMOND_R + 12}" y="{dia_y + 5}" fill="#64748b" font-size="{D.f_small}">from Step 4</text>
''')
    
    # ===========================================================================
    # SPLIT - Using library function, all active (call 3 times)
    # ===========================================================================
    
    pill_y = dia_y + DIAMOND_R + V_GAP_DIA_TO_PILLS
    
    # Draw all three branches as active
    split_n_to_positions(layers, x, dia_y + DIAMOND_R, pill_y, GRAY, positions, 0)
    split_n_to_positions(layers, x, dia_y + DIAMOND_R, pill_y, CYAN, positions, 1)
    split_n_to_positions(layers, x, dia_y + DIAMOND_R, pill_y, BLUE, positions, 2)
    
    # ===========================================================================
    # THREE PILLS - All active
    # ===========================================================================
    
    if D == Z0:
        # --- Z0: COMPACT ---
        
        # Left: Below threshold
        layers.add_elem(f'''
<rect x="{left_cx - PILL_W//2}" y="{pill_y}" width="{PILL_W}" height="{PILL_H}" rx="6" fill="{GRAY}15" stroke="{GRAY}" stroke-width="2"/>
<text x="{left_cx}" y="{pill_y + 14}" fill="{GRAY}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">BELOW</text>
<text x="{left_cx}" y="{pill_y + 28}" fill="{RED}" font-size="{D.f_small}" text-anchor="middle">ΔK &lt; ΔK_th={dK_th:.0f}</text>
<line x1="{left_cx - PILL_W//2 + 6}" y1="{pill_y + 34}" x2="{left_cx + PILL_W//2 - 6}" y2="{pill_y + 34}" stroke="{GRAY}40"/>
<text x="{left_cx}" y="{pill_y + 48}" fill="{GRAY}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">da/dN = 0</text>
''')
        
        # Center: Stage 1
        layers.add_elem(f'''
<rect x="{center_cx - PILL_W//2}" y="{pill_y}" width="{PILL_W}" height="{PILL_H}" rx="6" fill="{CYAN}15" stroke="{CYAN}" stroke-width="2"/>
<text x="{center_cx}" y="{pill_y + 14}" fill="{CYAN}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">STAGE 1</text>
<text x="{center_cx}" y="{pill_y + 28}" fill="{CYAN}" font-size="{D.f_small}" text-anchor="middle">ΔK ≤ ΔK_tr={dK_trans:.0f}</text>
<line x1="{center_cx - PILL_W//2 + 6}" y1="{pill_y + 34}" x2="{center_cx + PILL_W//2 - 6}" y2="{pill_y + 34}" stroke="{CYAN}40"/>
<text x="{center_cx}" y="{pill_y + 48}" fill="{CYAN}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">C₁×ΔK^m₁</text>
''')
        
        # Right: Stage 2
        layers.add_elem(f'''
<rect x="{right_cx - PILL_W//2}" y="{pill_y}" width="{PILL_W}" height="{PILL_H}" rx="6" fill="{BLUE}15" stroke="{BLUE}" stroke-width="2"/>
<text x="{right_cx}" y="{pill_y + 14}" fill="{BLUE}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">STAGE 2</text>
<text x="{right_cx}" y="{pill_y + 28}" fill="{BLUE}" font-size="{D.f_small}" text-anchor="middle">ΔK &gt; ΔK_tr={dK_trans:.0f}</text>
<line x1="{right_cx - PILL_W//2 + 6}" y1="{pill_y + 34}" x2="{right_cx + PILL_W//2 - 6}" y2="{pill_y + 34}" stroke="{BLUE}40"/>
<text x="{right_cx}" y="{pill_y + 48}" fill="{BLUE}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">C₂×ΔK^m₂</text>
''')
        
    else:
        # --- Z1: FULLY DETAILED ---
        
        # Left: Below threshold
        layers.add_elem(f'''
<rect x="{left_cx - PILL_W//2}" y="{pill_y}" width="{PILL_W}" height="{PILL_H}" rx="8" fill="{GRAY}12" stroke="{GRAY}" stroke-width="2.5"/>
<text x="{left_cx}" y="{pill_y + 20}" fill="{GRAY}" font-size="{D.f_body + 1}" text-anchor="middle" font-weight="700">BELOW THRESHOLD</text>

<rect x="{left_cx - PILL_W//2 + 10}" y="{pill_y + 28}" width="{PILL_W - 20}" height="28" rx="4" fill="{RED}12" stroke="{RED}40"/>
<text x="{left_cx}" y="{pill_y + 47}" fill="{RED}" font-size="{D.f_body}" text-anchor="middle" font-weight="600">ΔK &lt; ΔK_th = {dK_th:.0f} MPa√mm</text>

<line x1="{left_cx - PILL_W//2 + 10}" y1="{pill_y + 62}" x2="{left_cx + PILL_W//2 - 10}" y2="{pill_y + 62}" stroke="{GRAY}40"/>

<text x="{left_cx}" y="{pill_y + 80}" fill="{GRAY}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">da/dN = 0</text>
<text x="{left_cx}" y="{pill_y + 96}" fill="#334155" font-size="{D.f_small}" text-anchor="middle">No fatigue crack growth</text>
<text x="{left_cx}" y="{pill_y + 112}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">Stress too low to propagate</text>
<text x="{left_cx}" y="{pill_y + 128}" fill="#94a3b8" font-size="{D.f_tiny}" text-anchor="middle">(ΔK_th from Col⑤ material)</text>
''')
        
        # Center: Stage 1
        layers.add_elem(f'''
<rect x="{center_cx - PILL_W//2}" y="{pill_y}" width="{PILL_W}" height="{PILL_H}" rx="8" fill="{CYAN}12" stroke="{CYAN}" stroke-width="2.5"/>
<text x="{center_cx}" y="{pill_y + 20}" fill="{CYAN}" font-size="{D.f_body + 1}" text-anchor="middle" font-weight="700">STAGE 1 - Linear Region</text>

<rect x="{center_cx - PILL_W//2 + 10}" y="{pill_y + 28}" width="{PILL_W - 20}" height="28" rx="4" fill="{CYAN}12" stroke="{CYAN}40"/>
<text x="{center_cx}" y="{pill_y + 47}" fill="{CYAN}" font-size="{D.f_body}" text-anchor="middle" font-weight="600">ΔK_th ≤ ΔK ≤ ΔK_tr = {dK_trans:.0f}</text>

<line x1="{center_cx - PILL_W//2 + 10}" y1="{pill_y + 62}" x2="{center_cx + PILL_W//2 - 10}" y2="{pill_y + 62}" stroke="{CYAN}40"/>

<text x="{center_cx}" y="{pill_y + 80}" fill="{CYAN}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">da/dN = C₁ × ΔK^m₁</text>
<text x="{center_cx}" y="{pill_y + 96}" fill="#334155" font-size="{D.f_small}" text-anchor="middle">Stable, predictable growth</text>
<text x="{center_cx}" y="{pill_y + 112}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">C₁ = {C1:.2e}, m₁ = {m1:.2f}</text>
<text x="{center_cx}" y="{pill_y + 128}" fill="#94a3b8" font-size="{D.f_tiny}" text-anchor="middle">(Paris constants from Col⑤)</text>
''')
        
        # Right: Stage 2
        layers.add_elem(f'''
<rect x="{right_cx - PILL_W//2}" y="{pill_y}" width="{PILL_W}" height="{PILL_H}" rx="8" fill="{BLUE}12" stroke="{BLUE}" stroke-width="2.5"/>
<text x="{right_cx}" y="{pill_y + 20}" fill="{BLUE}" font-size="{D.f_body + 1}" text-anchor="middle" font-weight="700">STAGE 2 - Accelerated</text>

<rect x="{right_cx - PILL_W//2 + 10}" y="{pill_y + 28}" width="{PILL_W - 20}" height="28" rx="4" fill="{BLUE}12" stroke="{BLUE}40"/>
<text x="{right_cx}" y="{pill_y + 47}" fill="{BLUE}" font-size="{D.f_body}" text-anchor="middle" font-weight="600">ΔK &gt; ΔK_tr = {dK_trans:.0f} MPa√mm</text>

<line x1="{right_cx - PILL_W//2 + 10}" y1="{pill_y + 62}" x2="{right_cx + PILL_W//2 - 10}" y2="{pill_y + 62}" stroke="{BLUE}40"/>

<text x="{right_cx}" y="{pill_y + 80}" fill="{BLUE}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">da/dN = C₂ × ΔK^m₂</text>
<text x="{right_cx}" y="{pill_y + 96}" fill="#334155" font-size="{D.f_small}" text-anchor="middle">Faster, unstable growth</text>
<text x="{right_cx}" y="{pill_y + 112}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">C₂ = {C2:.2e}, m₂ = {m2:.2f}</text>
<text x="{right_cx}" y="{pill_y + 128}" fill="#94a3b8" font-size="{D.f_tiny}" text-anchor="middle">(Approaching fracture)</text>
''')
    
    # ===========================================================================
    # MERGE - Using library function, all active
    # ===========================================================================
    
    merge_y = pill_y + PILL_H
    note_y = merge_y + V_GAP_PILLS_TO_NOTE
    
    # Draw all three branches as active
    merge_n_from_positions(layers, x, merge_y, note_y, GRAY, positions, 0)
    merge_n_from_positions(layers, x, merge_y, note_y, CYAN, positions, 1)
    merge_n_from_positions(layers, x, merge_y, note_y, BLUE, positions, 2)
    
    # ===========================================================================
    # NOTE - Explanation of independent evaluation
    # ===========================================================================
    
    note_w = NOTE_W
    
    
    if D == Z1:
        layers.add_elem(f'''
<rect x="{x - note_w//2}" y="{note_y}" width="{note_w}" height="{NOTE_H}" rx="6" fill="#fef3c7" stroke="{AMBER}"/>
<text x="{x}" y="{note_y + 18}" fill="{AMBER}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">! Independent Evaluation for Depth vs Length</text>
<text x="{x - note_w//2 + 15}" y="{note_y + 36}" fill="#334155" font-size="{D.f_small}">• ΔK₉₀ (deepest point, θ=90°) -> determines da/dN (depth growth rate)</text>
<text x="{x - note_w//2 + 15}" y="{note_y + 50}" fill="#334155" font-size="{D.f_small}">• ΔK₀ (surface tips, θ=0°) -> determines dc/dN (length growth rate)</text>
<text x="{x}" y="{note_y + 64}" fill="#64748b" font-size="{D.f_tiny}" text-anchor="middle">Each evaluated against thresholds separately - depth may be Stage 1 while length is below threshold!</text>
''')
    else:
        layers.add_elem(f'''
<rect x="{x - note_w//2}" y="{note_y}" width="{note_w}" height="{NOTE_H}" rx="5" fill="#fef3c7" stroke="{AMBER}"/>
<text x="{x}" y="{note_y + 12}" fill="{AMBER}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">! Depth and Length Evaluated Independently</text>
<text x="{x}" y="{note_y + 26}" fill="#334155" font-size="{D.f_tiny}" text-anchor="middle">ΔK₉₀ -> da/dN (depth growth) | ΔK₀ -> dc/dN (length growth)</text>
''')
    
    h = note_y + NOTE_H - y
    
    svg = f'''<g transform="translate(0,0)">
{layers.render()}
</g>'''
    
    return svg, h

def _step5_paris(x: int, y: int, D: LadderDims, data: Dict[str, Any]) -> Tuple[str, int, Dict]:
    """
    Step 5: Paris Law - Calculate crack growth rates
    
    Includes log-log visualization of the Paris curve with 3 regimes.
    Engineering-focused content for professional users.
    """
    if D == Z0:
        WIDTH_EXTRA = 80
        PAD = 14
        INTRO_H = 38
        GRAPH_H = 95
        OUTPUT_H = 48
        GAP = 10
    else:
        WIDTH_EXTRA = 140
        PAD = 16
        INTRO_H = 55
        GRAPH_H = 160
        FORMULA_H = 95
        OUTPUT_H = 75
        GAP = 14
    
    w = D.box_w + WIDTH_EXTRA
    hdr = 28
    
    # Extract Paris law parameters
    paris = data.get('paris_law', {})
    C1 = paris.get('C1', 1.29e-12)
    m1 = paris.get('m1', 2.88)
    C2 = paris.get('C2', 1.29e-12)
    m2 = paris.get('m2', 2.88)
    dK_th = paris.get('delta_K_th', 63)
    dK_trans = paris.get('delta_K_transition', 196)
    
    layers = Layers()
    cx = w // 2
    
    if D == Z0:
        # ===================================================================
        # Z0: COMPACT WITH MINI GRAPH
        # ===================================================================
        
        curr_y = hdr + 10
        
        # Intro
        layers.add_elem(f'''
<text x="{PAD}" y="{curr_y + 12}" fill="{ORANGE}" font-size="{D.f_body}" font-weight="600">Fatigue Crack Growth Rate (BS7910 §8)</text>
<text x="{PAD}" y="{curr_y + 26}" fill="#64748b" font-size="{D.f_small}">da/dN = C × ΔK^m - log-linear in Paris regime</text>
<text x="{PAD}" y="{curr_y + 38}" fill="#94a3b8" font-size="{D.f_tiny}">Two-stage model: different C, m for each regime</text>
''')
        
        curr_y += INTRO_H + GAP
        
        # Mini graph + formula side by side
        graph_w = (w - 2*PAD - 10) * 3 // 5
        formula_w = w - 2*PAD - graph_w - 10
        
        # Graph box
        gx = PAD
        gy = curr_y
        gh = GRAPH_H
        
        layers.add_elem(f'''
<rect x="{gx}" y="{gy}" width="{graph_w}" height="{gh}" rx="5" fill="#fafafa" stroke="#e2e8f0"/>
''')
        
        # Axes
        ax_left = gx + 32
        ax_right = gx + graph_w - 8
        ax_top = gy + 12
        ax_bottom = gy + gh - 18
        
        layers.add_elem(f'''
<line x1="{ax_left}" y1="{ax_top}" x2="{ax_left}" y2="{ax_bottom}" stroke="#64748b" stroke-width="1"/>
<line x1="{ax_left}" y1="{ax_bottom}" x2="{ax_right}" y2="{ax_bottom}" stroke="#64748b" stroke-width="1"/>
<text x="{ax_left - 4}" y="{(ax_top + ax_bottom)//2}" fill="#64748b" font-size="6" text-anchor="middle" transform="rotate(-90,{ax_left - 4},{(ax_top + ax_bottom)//2})">da/dN</text>
<text x="{(ax_left + ax_right)//2}" y="{ax_bottom + 12}" fill="#64748b" font-size="6" text-anchor="middle">ΔK (MPa√mm)</text>
''')
        
        # Sigmoidal curve approximation
        curve_pts = []
        for i in range(20):
            t = i / 19
            # Sigmoidal shape
            if t < 0.2:
                y_val = 0.92 - t * 0.15
            elif t < 0.6:
                y_val = 0.89 - (t - 0.2) * 1.2
            else:
                y_val = 0.41 - (t - 0.6) * 0.85
            
            px = ax_left + 8 + t * (ax_right - ax_left - 16)
            py = ax_top + y_val * (ax_bottom - ax_top - 10)
            curve_pts.append(f"{px:.0f},{py:.0f}")
        
        # Draw curve segments with colors
        layers.add_elem(f'''
<polyline points="{' '.join(curve_pts[:5])}" fill="none" stroke="{GRAY}" stroke-width="2.5"/>
<polyline points="{' '.join(curve_pts[4:13])}" fill="none" stroke="{CYAN}" stroke-width="2.5"/>
<polyline points="{' '.join(curve_pts[12:])}" fill="none" stroke="{BLUE}" stroke-width="2.5"/>
''')
        
        # Threshold markers
        th_x = ax_left + 8 + 0.2 * (ax_right - ax_left - 16)
        tr_x = ax_left + 8 + 0.6 * (ax_right - ax_left - 16)
        
        layers.add_elem(f'''
<line x1="{th_x}" y1="{ax_top + 5}" x2="{th_x}" y2="{ax_bottom - 3}" stroke="{RED}" stroke-width="1" stroke-dasharray="2,2"/>
<text x="{th_x}" y="{ax_top + 4}" fill="{RED}" font-size="5" text-anchor="middle">ΔK_th</text>

<line x1="{tr_x}" y1="{ax_top + 5}" x2="{tr_x}" y2="{ax_bottom - 3}" stroke="{PURPLE}" stroke-width="1" stroke-dasharray="2,2"/>
<text x="{tr_x}" y="{ax_top + 4}" fill="{PURPLE}" font-size="5" text-anchor="middle">ΔK_tr</text>

<!-- Kc marker at end -->
<text x="{ax_right - 8}" y="{ax_top + 4}" fill="{RED}" font-size="5" text-anchor="middle">Kc</text>
''')
        
        # Formula box
        fx = gx + graph_w + 10
        fy = curr_y
        fh = GRAPH_H
        
        layers.add_elem(f'''
<rect x="{fx}" y="{fy}" width="{formula_w}" height="{fh}" rx="5" fill="#fff7ed" stroke="{ORANGE}40"/>

<rect x="{fx + 4}" y="{fy + 6}" width="{formula_w - 8}" height="20" rx="3" fill="{ORANGE}15"/>
<text x="{fx + formula_w//2}" y="{fy + 20}" fill="{ORANGE}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">da/dN = C×ΔK^m</text>

<text x="{fx + 6}" y="{fy + 38}" fill="{CYAN}" font-size="{D.f_tiny}" font-weight="600">Stage 1 (ΔK_th to ΔK_tr):</text>
<text x="{fx + 6}" y="{fy + 50}" fill="#64748b" font-size="{D.f_tiny}">C₁={C1:.2e}, m₁={m1:.2f}</text>

<text x="{fx + 6}" y="{fy + 64}" fill="{BLUE}" font-size="{D.f_tiny}" font-weight="600">Stage 2 (ΔK &gt; ΔK_tr):</text>
<text x="{fx + 6}" y="{fy + 76}" fill="#64748b" font-size="{D.f_tiny}">C₂={C2:.2e}, m₂={m2:.2f}</text>

<line x1="{fx + 6}" y1="{fy + 82}" x2="{fx + formula_w - 6}" y2="{fy + 82}" stroke="{ORANGE}30"/>
<text x="{fx + 6}" y="{fy + 93}" fill="#94a3b8" font-size="{D.f_tiny}">R-ratio dependent</text>
''')
        
        curr_y += GRAPH_H + GAP
        
        # Output boxes
        out_w = (w - 2*PAD - 10) // 2
        
        layers.add_elem(f'''
<rect x="{PAD}" y="{curr_y}" width="{out_w}" height="{OUTPUT_H}" rx="5" fill="{CYAN}15" stroke="{CYAN}" stroke-width="1.5"/>
<text x="{PAD + out_w//2}" y="{curr_y + 14}" fill="{CYAN}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">da/dN</text>
<text x="{PAD + out_w//2}" y="{curr_y + 28}" fill="#64748b" font-size="{D.f_tiny}" text-anchor="middle">from ΔK₉₀ (θ=90°, deepest)</text>
<text x="{PAD + out_w//2}" y="{curr_y + 42}" fill="#94a3b8" font-size="{D.f_tiny}" text-anchor="middle">-> depth increment</text>

<rect x="{w - PAD - out_w}" y="{curr_y}" width="{out_w}" height="{OUTPUT_H}" rx="5" fill="{BLUE}15" stroke="{BLUE}" stroke-width="1.5"/>
<text x="{w - PAD - out_w//2}" y="{curr_y + 14}" fill="{BLUE}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">dc/dN</text>
<text x="{w - PAD - out_w//2}" y="{curr_y + 28}" fill="#64748b" font-size="{D.f_tiny}" text-anchor="middle">from ΔK₀ (θ=0°, surface)</text>
<text x="{w - PAD - out_w//2}" y="{curr_y + 42}" fill="#94a3b8" font-size="{D.f_tiny}" text-anchor="middle">-> half-length increment</text>
''')
        
        h = curr_y + OUTPUT_H + 12
        
    else:
        # ===================================================================
        # Z1: FULL ENGINEERING DETAIL
        # ===================================================================
        
        curr_y = hdr + 12
        
        # Intro section
        layers.add_elem(f'''
<text x="{PAD}" y="{curr_y + 16}" fill="{ORANGE}" font-size="{D.f_body + 1}" font-weight="700">Fatigue Crack Growth Rate - BS7910 Clause 8</text>
<text x="{PAD}" y="{curr_y + 34}" fill="#334155" font-size="{D.f_body}">Two-stage Paris-Erdogan model with threshold and transition behavior</text>
<text x="{PAD}" y="{curr_y + 50}" fill="#64748b" font-size="{D.f_small}">Log-linear relationship in stable growth regime; sigmoidal overall (threshold -> Paris -> fast fracture)</text>
''')
        
        curr_y += INTRO_H + GAP
        
        # Graph + Formula side by side
        graph_w = (w - 2*PAD - GAP) * 3 // 5
        formula_w = w - 2*PAD - graph_w - GAP
        
        # --- GRAPH ---
        gx = PAD
        gy = curr_y
        gh = GRAPH_H
        
        layers.add_elem(f'''
<rect x="{gx}" y="{gy}" width="{graph_w}" height="{gh}" rx="6" fill="#fafafa" stroke="#cbd5e1" stroke-width="1.5"/>
<text x="{gx + graph_w//2}" y="{gy + 14}" fill="#475569" font-size="{D.f_small}" text-anchor="middle" font-weight="600">Fatigue Crack Growth Rate Curve</text>
''')
        
        # Axes with proper engineering labels
        ax_left = gx + 55
        ax_right = gx + graph_w - 12
        ax_top = gy + 26
        ax_bottom = gy + gh - 28
        
        layers.add_elem(f'''
<!-- Y axis -->
<line x1="{ax_left}" y1="{ax_top}" x2="{ax_left}" y2="{ax_bottom}" stroke="#64748b" stroke-width="1.5"/>
<polygon points="{ax_left},{ax_top} {ax_left-4},{ax_top+8} {ax_left+4},{ax_top+8}" fill="#64748b"/>
<text x="{ax_left - 12}" y="{(ax_top + ax_bottom)//2}" fill="#475569" font-size="{D.f_small}" text-anchor="middle" transform="rotate(-90,{ax_left - 12},{(ax_top + ax_bottom)//2})">log(da/dN) [mm/cycle]</text>

<!-- X axis -->
<line x1="{ax_left}" y1="{ax_bottom}" x2="{ax_right}" y2="{ax_bottom}" stroke="#64748b" stroke-width="1.5"/>
<polygon points="{ax_right},{ax_bottom} {ax_right-8},{ax_bottom-4} {ax_right-8},{ax_bottom+4}" fill="#64748b"/>
<text x="{(ax_left + ax_right)//2}" y="{ax_bottom + 18}" fill="#475569" font-size="{D.f_small}" text-anchor="middle">log(ΔK) [MPa√mm]</text>

<!-- Y axis scale indicators -->
<text x="{ax_left - 6}" y="{ax_top + 15}" fill="#94a3b8" font-size="6" text-anchor="end">10⁻²</text>
<text x="{ax_left - 6}" y="{ax_bottom - 5}" fill="#94a3b8" font-size="6" text-anchor="end">10⁻⁸</text>
''')
        
        # Sigmoidal curve with proper shape
        curve_w = ax_right - ax_left - 20
        curve_h = ax_bottom - ax_top - 15
        
        # Generate sigmoidal curve points
        curve_pts = []
        for i in range(25):
            t = i / 24
            # More realistic sigmoidal shape
            if t < 0.18:
                # Near-threshold (flat, then rising)
                y_val = 0.88 - t * 0.3
            elif t < 0.55:
                # Stage 1 Paris regime (linear in log-log)
                y_val = 0.83 - (t - 0.18) * 1.1
            else:
                # Stage 2 / approaching Kc (steeper)
                y_val = 0.42 - (t - 0.55) * 0.85
            
            px = ax_left + 10 + t * curve_w
            py = ax_top + 8 + y_val * curve_h
            curve_pts.append(f"{px:.0f},{py:.0f}")
        
        # Draw curve in three colored segments
        layers.add_elem(f'''
<!-- Region I: Near-threshold -->
<polyline points="{' '.join(curve_pts[:6])}" fill="none" stroke="{GRAY}" stroke-width="3"/>
<!-- Region II: Paris regime (Stage 1) -->
<polyline points="{' '.join(curve_pts[5:15])}" fill="none" stroke="{CYAN}" stroke-width="3"/>
<!-- Region III: High ΔK (Stage 2) -->
<polyline points="{' '.join(curve_pts[14:])}" fill="none" stroke="{BLUE}" stroke-width="3"/>
''')
        
        # Threshold markers with values
        th_x = ax_left + 10 + 0.18 * curve_w
        tr_x = ax_left + 10 + 0.55 * curve_w
        kc_x = ax_right - 15
        
        layers.add_elem(f'''
<!-- ΔK_th marker -->
<line x1="{th_x}" y1="{ax_top + 8}" x2="{th_x}" y2="{ax_bottom - 3}" stroke="{RED}" stroke-width="1.5" stroke-dasharray="4,3"/>
<rect x="{th_x - 28}" y="{ax_bottom - 26}" width="56" height="14" rx="2" fill="white" stroke="{RED}60"/>
<text x="{th_x}" y="{ax_bottom - 16}" fill="{RED}" font-size="{D.f_tiny}" text-anchor="middle" font-weight="600">ΔK_th={dK_th:.0f}</text>

<!-- ΔK_trans marker -->
<line x1="{tr_x}" y1="{ax_top + 8}" x2="{tr_x}" y2="{ax_bottom - 3}" stroke="{PURPLE}" stroke-width="1.5" stroke-dasharray="4,3"/>
<rect x="{tr_x - 28}" y="{ax_bottom - 26}" width="56" height="14" rx="2" fill="white" stroke="{PURPLE}60"/>
<text x="{tr_x}" y="{ax_bottom - 16}" fill="{PURPLE}" font-size="{D.f_tiny}" text-anchor="middle" font-weight="600">ΔK_tr={dK_trans:.0f}</text>

<!-- Kc marker -->
<line x1="{kc_x}" y1="{ax_top + 8}" x2="{kc_x}" y2="{ax_bottom - 3}" stroke="{RED}" stroke-width="1.5" stroke-dasharray="4,3"/>
<text x="{kc_x}" y="{ax_bottom - 16}" fill="{RED}" font-size="{D.f_tiny}" text-anchor="middle" font-weight="600">Kc</text>
''')
        
        # Region labels with engineering descriptions
        reg1_x = (ax_left + 10 + th_x) // 2
        reg2_x = (th_x + tr_x) // 2
        reg3_x = (tr_x + kc_x) // 2
        
        layers.add_elem(f'''
<!-- Region I label -->
<rect x="{reg1_x - 30}" y="{ax_top + 20}" width="60" height="26" rx="3" fill="{GRAY}15" stroke="{GRAY}"/>
<text x="{reg1_x}" y="{ax_top + 32}" fill="{GRAY}" font-size="{D.f_tiny}" text-anchor="middle" font-weight="600">Region I</text>
<text x="{reg1_x}" y="{ax_top + 43}" fill="#64748b" font-size="6" text-anchor="middle">Near-threshold</text>

<!-- Region II label -->
<rect x="{reg2_x - 32}" y="{ax_top + 50}" width="64" height="26" rx="3" fill="{CYAN}15" stroke="{CYAN}"/>
<text x="{reg2_x}" y="{ax_top + 62}" fill="{CYAN}" font-size="{D.f_tiny}" text-anchor="middle" font-weight="600">Region II</text>
<text x="{reg2_x}" y="{ax_top + 73}" fill="#64748b" font-size="6" text-anchor="middle">Paris regime</text>

<!-- Region III label -->
<rect x="{reg3_x - 30}" y="{ax_top + 20}" width="60" height="26" rx="3" fill="{BLUE}15" stroke="{BLUE}"/>
<text x="{reg3_x}" y="{ax_top + 32}" fill="{BLUE}" font-size="{D.f_tiny}" text-anchor="middle" font-weight="600">Region III</text>
<text x="{reg3_x}" y="{ax_top + 43}" fill="#64748b" font-size="6" text-anchor="middle">Fast fracture</text>

<!-- Slope annotations -->
<text x="{reg2_x + 35}" y="{ax_top + 85}" fill="{CYAN}" font-size="{D.f_tiny}">slope = m₁</text>
<text x="{reg3_x + 20}" y="{ax_top + 55}" fill="{BLUE}" font-size="{D.f_tiny}">slope = m₂</text>
''')
        
        # --- FORMULA BOX ---
        fx = gx + graph_w + GAP
        fy = curr_y
        fh = GRAPH_H
        
        layers.add_elem(f'''
<rect x="{fx}" y="{fy}" width="{formula_w}" height="{fh}" rx="6" fill="#fff7ed" stroke="{ORANGE}" stroke-width="1.5"/>
<text x="{fx + formula_w//2}" y="{fy + 16}" fill="{ORANGE}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">Paris-Erdogan Law</text>

<rect x="{fx + 8}" y="{fy + 24}" width="{formula_w - 16}" height="28" rx="4" fill="{ORANGE}20" stroke="{ORANGE}"/>
<text x="{fx + formula_w//2}" y="{fy + 44}" fill="{ORANGE}" font-size="{D.f_body + 2}" text-anchor="middle" font-weight="700">da/dN = C × ΔK^m</text>

<line x1="{fx + 8}" y1="{fy + 58}" x2="{fx + formula_w - 8}" y2="{fy + 58}" stroke="{ORANGE}40"/>

<text x="{fx + 10}" y="{fy + 74}" fill="{CYAN}" font-size="{D.f_small}" font-weight="600">Stage 1 (Region II):</text>
<text x="{fx + 12}" y="{fy + 88}" fill="#475569" font-size="{D.f_small}">C₁ = {C1:.2e}</text>
<text x="{fx + 12}" y="{fy + 102}" fill="#475569" font-size="{D.f_small}">m₁ = {m1:.2f}</text>

<text x="{fx + 10}" y="{fy + 120}" fill="{BLUE}" font-size="{D.f_small}" font-weight="600">Stage 2 (Region III):</text>
<text x="{fx + 12}" y="{fy + 134}" fill="#475569" font-size="{D.f_small}">C₂ = {C2:.2e}</text>
<text x="{fx + 12}" y="{fy + 148}" fill="#475569" font-size="{D.f_small}">m₂ = {m2:.2f}</text>

<text x="{fx + 10}" y="{fy + 162}" fill="#94a3b8" font-size="{D.f_tiny}">(from Col⑤ material data)</text>
''')
        
        curr_y += GRAPH_H + GAP
        
        # Engineering notes section
        layers.add_elem(f'''
<rect x="{PAD}" y="{curr_y}" width="{w - 2*PAD}" height="{FORMULA_H}" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>
<text x="{PAD + 12}" y="{curr_y + 16}" fill="#475569" font-size="{D.f_body}" font-weight="700">Physical Interpretation</text>

<text x="{PAD + 12}" y="{curr_y + 34}" fill="{GRAY}" font-size="{D.f_small}" font-weight="600">Region I (ΔK &lt; ΔK_th):</text>
<text x="{PAD + 130}" y="{curr_y + 34}" fill="#64748b" font-size="{D.f_small}">Microstructure-sensitive, crack closure effects dominate, R-ratio dependent</text>

<text x="{PAD + 12}" y="{curr_y + 50}" fill="{CYAN}" font-size="{D.f_small}" font-weight="600">Region II (Paris):</text>
<text x="{PAD + 130}" y="{curr_y + 50}" fill="#64748b" font-size="{D.f_small}">Continuum mechanics regime, stable growth, microstructure-independent</text>

<text x="{PAD + 12}" y="{curr_y + 66}" fill="{BLUE}" font-size="{D.f_small}" font-weight="600">Region III (ΔK -> Kc):</text>
<text x="{PAD + 130}" y="{curr_y + 66}" fill="#64748b" font-size="{D.f_small}">Static fracture modes active, rapid unstable growth, approaching Kmat</text>

<line x1="{PAD + 12}" y1="{curr_y + 76}" x2="{w - PAD - 12}" y2="{curr_y + 76}" stroke="#e2e8f0"/>
<text x="{PAD + 12}" y="{curr_y + 90}" fill="#94a3b8" font-size="{D.f_tiny}">Note: Threshold and exponents are environment-dependent (air vs seawater), R-ratio sensitive. Two-stage model per BS7910 Annex K.</text>
''')
        
        curr_y += FORMULA_H + GAP
        
        # Output boxes
        out_w = (w - 2*PAD - GAP) // 2
        
        layers.add_elem(f'''
<rect x="{PAD}" y="{curr_y}" width="{out_w}" height="{OUTPUT_H}" rx="6" fill="{CYAN}12" stroke="{CYAN}" stroke-width="2"/>
<text x="{PAD + out_w//2}" y="{curr_y + 18}" fill="{CYAN}" font-size="{D.f_body + 1}" text-anchor="middle" font-weight="700">da/dN - Depth Growth Rate</text>
<text x="{PAD + 12}" y="{curr_y + 38}" fill="#475569" font-size="{D.f_small}">Input: ΔK₉₀ at θ=90° (crack depth point)</text>
<text x="{PAD + 12}" y="{curr_y + 54}" fill="#64748b" font-size="{D.f_small}">Output: mm/cycle increment for crack depth 'a'</text>
<text x="{PAD + 12}" y="{curr_y + 70}" fill="#94a3b8" font-size="{D.f_tiny}">Step 6: a_new = a + da/dN × dN</text>

<rect x="{w - PAD - out_w}" y="{curr_y}" width="{out_w}" height="{OUTPUT_H}" rx="6" fill="{BLUE}12" stroke="{BLUE}" stroke-width="2"/>
<text x="{w - PAD - out_w//2}" y="{curr_y + 18}" fill="{BLUE}" font-size="{D.f_body + 1}" text-anchor="middle" font-weight="700">dc/dN - Length Growth Rate</text>
<text x="{w - PAD - out_w + 12}" y="{curr_y + 38}" fill="#475569" font-size="{D.f_small}">Input: ΔK₀ at θ=0° (crack surface tips)</text>
<text x="{w - PAD - out_w + 12}" y="{curr_y + 54}" fill="#64748b" font-size="{D.f_small}">Output: mm/cycle increment for half-length 'c'</text>
<text x="{w - PAD - out_w + 12}" y="{curr_y + 70}" fill="#94a3b8" font-size="{D.f_tiny}">Step 6: c_new = c + dc/dN × dN</text>
''')
        
        h = curr_y + OUTPUT_H + 16
    
    # Input label
    input_h = 55 if D == Z1 else 42
    input_svg = f'''
<rect x="{-68}" y="{h//2 - input_h//2}" width="58" height="{input_h}" rx="5" fill="{ORANGE}10" stroke="{ORANGE}" stroke-dasharray="4,2"/>
<text x="{-39}" y="{h//2 - input_h//2 + 14}" fill="{ORANGE}" font-size="{D.f_label}" text-anchor="middle" font-weight="600">INPUT</text>
<text x="{-39}" y="{h//2 - input_h//2 + 28}" fill="{CYAN}" font-size="{D.f_small}" text-anchor="middle">ΔK₉₀</text>
<text x="{-39}" y="{h//2 - input_h//2 + 40}" fill="{BLUE}" font-size="{D.f_small}" text-anchor="middle">ΔK₀</text>
<line x1="-10" y1="{h//2}" x2="0" y2="{h//2}" stroke="{ORANGE}" stroke-dasharray="3,2"/>
'''
    
    svg = f'''<g transform="translate({x - w//2},{y})">
{input_svg}
<rect width="{w}" height="{h}" rx="12" fill="white" stroke="{ORANGE}" stroke-width="2" filter="url(#shadow)"/>
<rect width="{w}" height="{hdr}" rx="12" fill="{ORANGE}"/>
<rect y="{hdr-10}" width="{w}" height="10" fill="{ORANGE}"/>
<circle cx="20" cy="{hdr//2}" r="11" fill="white"/>
<text x="20" y="{hdr//2+4}" fill="{ORANGE}" font-size="{D.f_title}" text-anchor="middle" font-weight="700">5</text>
<text x="{w//2 + 12}" y="{hdr//2+4}" fill="white" font-size="{D.f_title}" text-anchor="middle" font-weight="600">Paris Law</text>
{layers.render()}
</g>'''
    
    anchors = {
        'paris_right': w - PAD,  # RIGHT side entry
        'paris_cy': h // 2,
    }
    
    return svg, h, anchors

def _location_growth_diamond(x: int, y: int, D: LadderDims, data: Dict[str, Any]) -> Tuple[str, int]:
    """
    Location Diamond - Determines growth multiplier and outputs
    
    Code reference (crack_growth_calculator.py lines 562-590):
        if self.crack_location == CrackLocation.EMBEDDED:
            a += 2 * da_dN * dN      # Grows BOTH directions
            p = max(0, p - da_dN * dN)  # Embedment decreases
        else:
            a += da_dN * dN          # Single direction
        
        c += dc_dN * dN              # Both tips (ALL types)
        Nc += dN                     # Cycle count
    """
    if D == Z0:
        DIAMOND_R = 30
        PILL_W = 95
        PILL_H = 72
        PILL_GAP = 16
        V_GAP_DIA_TO_PILLS = 35      # Diamond -> Pills
        V_GAP_PILLS_TO_COMMON = 35
        COMMON_H = 38
        COMMON_W = 80
    else:
        DIAMOND_R = 30
        PILL_W = 145
        PILL_H = 115
        PILL_GAP = 20
        V_GAP_DIA_TO_PILLS = 35      # Diamond -> Pills
        V_GAP_PILLS_TO_COMMON = 35
        COMMON_H = 65
        COMMON_W = 170
    
    crack_location = (
        data.get('crack_location') or 
        data.get('location') or 
        data.get('crack_loc') or
        'EXTERNAL'
    )
    if hasattr(crack_location, 'value'):
        crack_location = crack_location.value
    if isinstance(crack_location, str):
        crack_location = crack_location.upper().strip()
    
    is_embedded = crack_location in ('EMBEDDED', 'EMB', 'EPL', 'EDGE_PLATE_LIKE')
    selected_idx = 0 if is_embedded else 1
    selected_idx = 0 if is_embedded else 1
    
    layers = Layers()
    
    left_cx = x - PILL_W // 2 - PILL_GAP // 2
    right_cx = x + PILL_W // 2 + PILL_GAP // 2
    positions = [left_cx, right_cx]
    
    curr_y = y
    
    # Diamond
    dia_y = curr_y + DIAMOND_R
    dia_svg, _ = render_diamond(x, dia_y, DIAMOND_R, TEAL, "Location?")
    layers.add_elem(dia_svg)
    
    if D == Z1:
        layers.add_elem(f'<text x="{x + DIAMOND_R + 10}" y="{dia_y + 5}" fill="#64748b" font-size="{D.f_small}">Col②</text>')
    
    # Two pills
    pill_y = dia_y + DIAMOND_R + V_GAP_DIA_TO_PILLS
    
    # split_n_to_positions(layers, x, dia_y + DIAMOND_R, pill_y, TEAL, positions, selected_idx)
    
    spread = PILL_W // 2 + PILL_GAP // 2
    split2_sym(layers, x, dia_y + DIAMOND_R, spread, pill_y, TEAL,
            left_sel=(selected_idx == 0), right_sel=(selected_idx == 1))

    if D == Z0:
        # --- Z0: COMPACT PILLS WITH OUTPUTS ---
        
        # Left: EMBEDDED
        sel = is_embedded
        fill = f'{GREEN}20' if sel else '#f8fafc'
        stroke = GREEN if sel else '#e2e8f0'
        tc = GREEN if sel else '#94a3b8'
        sw = '2' if sel else '1'
        opacity = '1' if sel else '0.5'
        check = f'<circle cx="{left_cx + PILL_W//2 - 8}" cy="{pill_y + 8}" r="5" fill="{GREEN}"/><text x="{left_cx + PILL_W//2 - 8}" y="{pill_y + 11}" fill="white" font-size="6" text-anchor="middle">OK</text>' if sel else ''
        
        layers.add_elem(f'''<g opacity="{opacity}">
<rect x="{left_cx - PILL_W//2}" y="{pill_y}" width="{PILL_W}" height="{PILL_H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
{check}
<text x="{left_cx}" y="{pill_y + 14}" fill="{tc}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">EMBEDDED</text>
<line x1="{left_cx - PILL_W//2 + 8}" y1="{pill_y + 22}" x2="{left_cx + PILL_W//2 - 8}" y2="{pill_y + 22}" stroke="{stroke}"/>
<text x="{left_cx}" y="{pill_y + 36}" fill="{RED}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">a += 2×da×dN</text>
<text x="{left_cx}" y="{pill_y + 50}" fill="{AMBER}" font-size="{D.f_small}" text-anchor="middle">p -= da×dN</text>
<text x="{left_cx}" y="{pill_y + 64}" fill="{tc}80" font-size="{D.f_tiny}" text-anchor="middle">(both directions)</text>
</g>''')
        
        # Right: Standard (EXT/INT/PLT/EPL)
        sel = not is_embedded
        fill = f'{GREEN}20' if sel else '#f8fafc'
        stroke = GREEN if sel else '#e2e8f0'
        tc = GREEN if sel else '#94a3b8'
        sw = '2' if sel else '1'
        opacity = '1' if sel else '0.5'
        check = f'<circle cx="{right_cx + PILL_W//2 - 8}" cy="{pill_y + 8}" r="5" fill="{GREEN}"/><text x="{right_cx + PILL_W//2 - 8}" y="{pill_y + 11}" fill="white" font-size="6" text-anchor="middle">OK</text>' if sel else ''
        
        layers.add_elem(f'''<g opacity="{opacity}">
<rect x="{right_cx - PILL_W//2}" y="{pill_y}" width="{PILL_W}" height="{PILL_H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
{check}
<text x="{right_cx}" y="{pill_y + 14}" fill="{tc}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">STANDARD</text>
<line x1="{right_cx - PILL_W//2 + 8}" y1="{pill_y + 22}" x2="{right_cx + PILL_W//2 - 8}" y2="{pill_y + 22}" stroke="{stroke}"/>
<text x="{right_cx}" y="{pill_y + 36}" fill="{CYAN}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">a += da×dN</text>
<text x="{right_cx}" y="{pill_y + 50}" fill="{tc}80" font-size="{D.f_tiny}" text-anchor="middle">EXT/INT/PLT/EPL</text>
<text x="{right_cx}" y="{pill_y + 64}" fill="{tc}80" font-size="{D.f_tiny}" text-anchor="middle">(single direction)</text>
</g>''')
        
    else:
        # --- Z1: DETAILED PILLS WITH OUTPUTS ---
        
        # Left: EMBEDDED
        sel = is_embedded
        fill = f'{GREEN}12' if sel else '#fafafa'
        stroke = GREEN if sel else '#e2e8f0'
        tc = '#334155' if sel else '#94a3b8'
        hc = GREEN if sel else '#94a3b8'
        sw = '2.5' if sel else '1'
        opacity = '1' if sel else '0.4'
        check = f'''<circle cx="{left_cx + PILL_W//2 - 12}" cy="{pill_y + 12}" r="7" fill="{GREEN}"/>
<text x="{left_cx + PILL_W//2 - 12}" y="{pill_y + 16}" fill="white" font-size="9" text-anchor="middle" font-weight="700">OK</text>''' if sel else ''
        
        layers.add_elem(f'''<g opacity="{opacity}">
<rect x="{left_cx - PILL_W//2}" y="{pill_y}" width="{PILL_W}" height="{PILL_H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
{check}
<text x="{left_cx}" y="{pill_y + 20}" fill="{hc}" font-size="{D.f_body + 1}" text-anchor="middle" font-weight="700">EMBEDDED</text>
<text x="{left_cx}" y="{pill_y + 36}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle">Buried crack only</text>

<line x1="{left_cx - PILL_W//2 + 10}" y1="{pill_y + 44}" x2="{left_cx + PILL_W//2 - 10}" y2="{pill_y + 44}" stroke="{stroke}"/>

<text x="{left_cx}" y="{pill_y + 60}" fill="{RED}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">a += 2 × da/dN × dN</text>
<text x="{left_cx}" y="{pill_y + 76}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle">Both directions (2×)</text>

<text x="{left_cx}" y="{pill_y + 96}" fill="{AMBER}" font-size="{D.f_body}" text-anchor="middle" font-weight="600">p -= da/dN × dN</text>
<text x="{left_cx}" y="{pill_y + 110}" fill="{tc}" font-size="{D.f_tiny}" text-anchor="middle">Embedment decreases!</text>
</g>''')
        
        # Right: Standard
        sel = not is_embedded
        fill = f'{GREEN}12' if sel else '#fafafa'
        stroke = GREEN if sel else '#e2e8f0'
        tc = '#334155' if sel else '#94a3b8'
        hc = GREEN if sel else '#94a3b8'
        sw = '2.5' if sel else '1'
        opacity = '1' if sel else '0.4'
        check = f'''<circle cx="{right_cx + PILL_W//2 - 12}" cy="{pill_y + 12}" r="7" fill="{GREEN}"/>
<text x="{right_cx + PILL_W//2 - 12}" y="{pill_y + 16}" fill="white" font-size="9" text-anchor="middle" font-weight="700">OK</text>''' if sel else ''
        
        layers.add_elem(f'''<g opacity="{opacity}">
<rect x="{right_cx - PILL_W//2}" y="{pill_y}" width="{PILL_W}" height="{PILL_H}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
{check}
<text x="{right_cx}" y="{pill_y + 20}" fill="{hc}" font-size="{D.f_body + 1}" text-anchor="middle" font-weight="700">STANDARD</text>
<text x="{right_cx}" y="{pill_y + 36}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle">EXT / INT / PLT / EPL</text>

<line x1="{right_cx - PILL_W//2 + 10}" y1="{pill_y + 44}" x2="{right_cx + PILL_W//2 - 10}" y2="{pill_y + 44}" stroke="{stroke}"/>

<text x="{right_cx}" y="{pill_y + 60}" fill="{CYAN}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">a += da/dN × dN</text>
<text x="{right_cx}" y="{pill_y + 76}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle">Single direction (1×)</text>

<text x="{right_cx}" y="{pill_y + 96}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle">(crack tip into wall)</text>
</g>''')
    

    merge_y = pill_y + PILL_H
    common_y = merge_y + V_GAP_PILLS_TO_COMMON  # Add this to spacing panel, e.g. 35

    merge2_sym(layers, x, merge_y, spread, common_y, TEAL,
            left_sel=(selected_idx == 0), right_sel=(selected_idx == 1))

    right_col_x = x - COMMON_W//2 + COMMON_W * 0.65
    if D == Z0:
        layers.add_elem(f'''
<rect x="{x - COMMON_W//2}" y="{common_y}" width="{COMMON_W}" height="{COMMON_H}" rx="5" fill="{TEAL}08" stroke="{TEAL}" stroke-width="1.5"/>
<text x="{x - COMMON_W//2 + 10}" y="{common_y + 14}" fill="{TEAL}" font-size="{D.f_body}" font-weight="600">All types:</text>
<text x="{x - COMMON_W//2 + 10}" y="{common_y + 28}" fill="{BLUE}" font-size="{D.f_small}">c += dc×dN, Nc += dN</text>
''')
    else:
        layers.add_elem(f'''
<rect x="{x - COMMON_W//2}" y="{common_y}" width="{COMMON_W}" height="{COMMON_H}" rx="6" fill="{TEAL}08" stroke="{TEAL}" stroke-width="2"/>
<text x="{x - COMMON_W//2 + 12}" y="{common_y + 18}" fill="{TEAL}" font-size="{D.f_body + 1}" font-weight="700">All locations:</text>
<text x="{x - COMMON_W//2 + 12}" y="{common_y + 38}" fill="{BLUE}" font-size="{D.f_body}" font-weight="600">c += dc/dN × dN</text>
<text x="{right_col_x}" y="{common_y + 38}" fill="#64748b" font-size="{D.f_small}">- Both tips grow</text>
<text x="{x - COMMON_W//2 + 12}" y="{common_y + 56}" fill="#334155" font-size="{D.f_body}" font-weight="600">Nc += dN</text>
<text x="{right_col_x}" y="{common_y + 56}" fill="#64748b" font-size="{D.f_small}">- Cycle count</text>
''')
    
    h = common_y + COMMON_H  - y
    
    svg = f'''<g>
{layers.render()}
</g>'''
    
    anchors = {
        'location_diamond_cx': x,
        'location_diamond_cy': dia_y,
        'location_diamond_left': x - DIAMOND_R,  # Left edge of diamond
        'all_types_right': x + COMMON_W // 2,  # Right edge of All Types card
        'all_types_cy': common_y + COMMON_H // 2,  # Center Y of All Types card
    }
    
    return svg, h, anchors


def _step6_grow(x: int, y: int, D: LadderDims, data: Dict[str, Any]) -> Tuple[str, int]:
    """
    Step 6: Grow Crack - Apply growth rates to update crack dimensions
    
    Location-dependent growth:
        EMBEDDED: a += 2×da/dN×dN (both directions), p decreases
        Others:   a += da/dN×dN (single direction)
        All:      c += dc/dN×dN (both tips)
    
    Code reference:
        a += da_dN * dN  (or 2× for EMBEDDED)
        c += dc_dN * dN
        Nc += dN
    """
    # ===========================================================================
    # SPACING CONTROL PANEL
    # ===========================================================================
    
    if D == Z0:
        WIDTH_EXTRA = 160
        PAD = 14
        
        TITLE_TO_INTRO = 18
        INTRO_TO_DIAMOND = 22
        DIAMOND_TO_PILLS = 28
        PILLS_TO_COMMON = 28
        COMMON_TO_LOOP = 24
        LOOP_TO_BOTTOM = 14
        
        DIAMOND_R = 18
        INTRO_H = 42
        PILL_H = 48
        PILL_GAP = 8
        COMMON_H = 45
        LOOP_H = 38
        
    else:
        WIDTH_EXTRA = 320
        PAD = 16
        
        TITLE_TO_INTRO = 22
        INTRO_TO_DIAMOND = 26
        DIAMOND_TO_PILLS = 35
        PILLS_TO_COMMON = 35
        COMMON_TO_LOOP = 30
        LOOP_TO_BOTTOM = 18
        
        DIAMOND_R = 22
        INTRO_H = 80
        PILL_H = 95
        PILL_GAP = 10
        COMMON_H = 75
        LOOP_H = 65
    
    w = D.box_w + WIDTH_EXTRA
    hdr = 28
    
    # Extract data
    crack_location = (
        data.get('crack_location') or 
        data.get('location') or 
        data.get('crack_loc') or
        'EXTERNAL'
    )
    if hasattr(crack_location, 'value'):
        crack_location = crack_location.value
    if isinstance(crack_location, str):
        crack_location = crack_location.upper().strip()
    
    loc_map = {
        'EXTERNAL': 0, 'EXT': 0,
        'INTERNAL': 1, 'INT': 1,
        'EMBEDDED': 2, 'EMB': 2,
        'PLATE': 3, 'PLT': 3,
        'EDGE_PLATE': 4, 'EDGE': 4, 'EPL': 4
    }
    loc_idx = loc_map.get(crack_location, 0)
    
    # Location growth details
    loc_growth = [
        {'id': 'EXT', 'name': 'EXTERNAL', 'a_mult': '1×', 'a_formula': 'a += da×dN', 'p_update': False},
        {'id': 'INT', 'name': 'INTERNAL', 'a_mult': '1×', 'a_formula': 'a += da×dN', 'p_update': False},
        {'id': 'EMB', 'name': 'EMBEDDED', 'a_mult': '2×', 'a_formula': 'a += 2×da×dN', 'p_update': True},
        {'id': 'PLT', 'name': 'PLATE', 'a_mult': '1×', 'a_formula': 'a += da×dN', 'p_update': False},
        {'id': 'EPL', 'name': 'EDGE_PLT', 'a_mult': '1×', 'a_formula': 'a += da×dN', 'p_update': False},
    ]
    
    layers = Layers()
    
    cx = w // 2
    
    if D == Z0:
        # ===================================================================
        # Z0: COMPACT LAYOUT
        # ===================================================================
        
        # Title
        title_y = hdr + 14
        layers.add_elem(f'''
<text x="{PAD}" y="{title_y}" fill="{TEAL}" font-size="{D.f_body + 1}" font-weight="600">Grow Crack</text>
<text x="{w - PAD}" y="{title_y}" fill="#64748b" font-size="{D.f_small}" text-anchor="end">Update a, c</text>
''')
        
        # Intro
        intro_y = title_y + TITLE_TO_INTRO
        layers.add_elem(f'''
<rect x="{PAD}" y="{intro_y}" width="{w-2*PAD}" height="{INTRO_H}" rx="5" fill="{TEAL}08" stroke="{TEAL}40"/>
<text x="{PAD + 10}" y="{intro_y + 14}" fill="{TEAL}" font-size="{D.f_body}" font-weight="600">Apply growth rates from Step 5</text>
<text x="{PAD + 10}" y="{intro_y + 28}" fill="#64748b" font-size="{D.f_small}">dN = cycles × blocks / increments</text>
<text x="{PAD + 10}" y="{intro_y + 40}" fill="#64748b" font-size="{D.f_small}">EMBEDDED grows 2× (both directions)</text>
''')
        
        # Location diamond
        dia_y = intro_y + INTRO_H + INTRO_TO_DIAMOND
        dia_svg, _ = render_diamond(cx, dia_y, DIAMOND_R, TEAL, "Location?")
        layers.add_elem(dia_svg)
        
        # Location pills (simplified - just show selected + EMBEDDED difference)
        pill_y = dia_y + DIAMOND_R + DIAMOND_TO_PILLS
        pill_w = (w - 2*PAD - 16) // 2
        
        # Left pill: Most types (1×)
        left_cx = PAD + pill_w // 2
        is_embedded = loc_idx == 2
        left_sel = not is_embedded
        left_fill = f'{GREEN}20' if left_sel else '#f8fafc'
        left_stroke = GREEN if left_sel else '#e2e8f0'
        left_tc = GREEN if left_sel else '#94a3b8'
        
        layers.add_elem(f'''
<path d="M{cx - DIAMOND_R},{dia_y} L{left_cx},{dia_y} L{left_cx},{pill_y}" fill="none" stroke="{left_stroke}" stroke-width="1.5"/>

<rect x="{PAD}" y="{pill_y}" width="{pill_w}" height="{PILL_H}" rx="5" fill="{left_fill}" stroke="{left_stroke}" stroke-width="{'2' if left_sel else '1'}"/>
<text x="{left_cx}" y="{pill_y + 14}" fill="{left_tc}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">EXT/INT/PLT</text>
<text x="{left_cx}" y="{pill_y + 28}" fill="{left_tc}" font-size="{D.f_small}" text-anchor="middle">a += da×dN</text>
<text x="{left_cx}" y="{pill_y + 42}" fill="{left_tc}90" font-size="{D.f_tiny}" text-anchor="middle">(single direction)</text>
''')
        
        # Right pill: EMBEDDED (2×)
        right_cx = w - PAD - pill_w // 2
        right_fill = f'{GREEN}20' if is_embedded else '#f8fafc'
        right_stroke = GREEN if is_embedded else '#e2e8f0'
        right_tc = GREEN if is_embedded else '#94a3b8'
        
        layers.add_elem(f'''
<path d="M{cx + DIAMOND_R},{dia_y} L{right_cx},{dia_y} L{right_cx},{pill_y}" fill="none" stroke="{right_stroke}" stroke-width="1.5"/>

<rect x="{w - PAD - pill_w}" y="{pill_y}" width="{pill_w}" height="{PILL_H}" rx="5" fill="{right_fill}" stroke="{right_stroke}" stroke-width="{'2' if is_embedded else '1'}"/>
<text x="{right_cx}" y="{pill_y + 14}" fill="{right_tc}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">EMBEDDED</text>
<text x="{right_cx}" y="{pill_y + 28}" fill="{RED if is_embedded else right_tc}" font-size="{D.f_small}" text-anchor="middle" font-weight="{'700' if is_embedded else '400'}">a += 2×da×dN</text>
<text x="{right_cx}" y="{pill_y + 42}" fill="{right_tc}90" font-size="{D.f_tiny}" text-anchor="middle">p -= da×dN</text>
''')
        
        # Merge + common operations
        merge_y = pill_y + PILL_H + 10
        common_y = merge_y + PILLS_TO_COMMON
        
        layers.add_elem(f'''
<line x1="{left_cx}" y1="{pill_y + PILL_H}" x2="{left_cx}" y2="{merge_y}" stroke="{left_stroke}" stroke-width="1.5"/>
<line x1="{right_cx}" y1="{pill_y + PILL_H}" x2="{right_cx}" y2="{merge_y}" stroke="{right_stroke}" stroke-width="1.5"/>
<line x1="{left_cx}" y1="{merge_y}" x2="{right_cx}" y2="{merge_y}" stroke="{TEAL}" stroke-width="1.5"/>
<circle cx="{cx}" cy="{merge_y}" r="3" fill="{TEAL}"/>
<line x1="{cx}" y1="{merge_y}" x2="{cx}" y2="{common_y - 6}" stroke="{TEAL}" stroke-width="1.5"/>
<polygon points="{cx},{common_y} {cx-5},{common_y-6} {cx+5},{common_y-6}" fill="{TEAL}"/>

<rect x="{PAD}" y="{common_y}" width="{w-2*PAD}" height="{COMMON_H}" rx="5" fill="{TEAL}08" stroke="{TEAL}" stroke-width="1.5"/>
<text x="{PAD + 10}" y="{common_y + 14}" fill="{TEAL}" font-size="{D.f_body}" font-weight="600">All types:</text>
<text x="{PAD + 10}" y="{common_y + 28}" fill="{BLUE}" font-size="{D.f_small}">c += dc×dN (both tips)</text>
<text x="{PAD + 10}" y="{common_y + 42}" fill="#64748b" font-size="{D.f_small}">Nc += dN (cycle count)</text>
''')
        
        # Loop back indicator
        loop_y = common_y + COMMON_H + COMMON_TO_LOOP
        layers.add_elem(f'''
<rect x="{PAD}" y="{loop_y}" width="{w-2*PAD}" height="{LOOP_H}" rx="5" fill="{PURPLE}08" stroke="{PURPLE}" stroke-width="1.5"/>
<text x="{PAD + 10}" y="{loop_y + 14}" fill="{PURPLE}" font-size="{D.f_body}" font-weight="600">🔄 Loop to Step 2</text>
<text x="{PAD + 10}" y="{loop_y + 28}" fill="#64748b" font-size="{D.f_small}">Next histogram bin / increment</text>
''')
        
        h = loop_y + LOOP_H + LOOP_TO_BOTTOM
        
    else:
        # ===================================================================
        # Z1: FULL EDUCATIONAL DETAIL
        # ===================================================================
        
        # Title
        title_y = hdr + 20
        layers.add_elem(f'''
<text x="{PAD}" y="{title_y}" fill="{TEAL}" font-size="{D.f_body + 2}" font-weight="700">Grow Crack - Update Dimensions</text>
<text x="{w - PAD}" y="{title_y}" fill="#64748b" font-size="{D.f_body}" text-anchor="end">MATLAB fCrackGrow6.m</text>
''')
        
        # Educational intro
        intro_y = title_y + TITLE_TO_INTRO
        layers.add_elem(f'''
<rect x="{PAD}" y="{intro_y}" width="{w-2*PAD}" height="{INTRO_H}" rx="6" fill="{TEAL}08" stroke="{TEAL}40"/>
<text x="{PAD + 12}" y="{intro_y + 20}" fill="{TEAL}" font-size="{D.f_body + 1}" font-weight="700">💡 Apply growth rates to update crack size</text>

<text x="{PAD + 12}" y="{intro_y + 42}" fill="#334155" font-size="{D.f_body}">Using da/dN and dc/dN from Step 5, calculate new crack dimensions:</text>

<text x="{PAD + 12}" y="{intro_y + 62}" fill="#64748b" font-size="{D.f_small}">dN = N / n_increments × n_blocks  (cycles for this calculation step)</text>
<text x="{PAD + 12}" y="{intro_y + 78}" fill="#64748b" font-size="{D.f_small}">Growth is LOCATION-DEPENDENT - EMBEDDED cracks grow differently!</text>
''')
        
        # Location diamond
        dia_y = intro_y + INTRO_H + INTRO_TO_DIAMOND
        dia_svg, _ = render_diamond(cx, dia_y, DIAMOND_R, TEAL, "Location?")
        layers.add_elem(dia_svg)
        layers.add_elem(f'<text x="{cx + DIAMOND_R + 10}" y="{dia_y + 5}" fill="#64748b" font-size="{D.f_body}">Col②</text>')
        
        # Explanation above diamond
        layers.add_elem(f'''
<text x="{PAD}" y="{dia_y - 10}" fill="#64748b" font-size="{D.f_small}">Location determines depth growth multiplier (EMBEDDED grows both ways)</text>
''')
        
        # Two pills: Standard vs EMBEDDED
        pill_y = dia_y + DIAMOND_R + DIAMOND_TO_PILLS
        pill_w = (w - 2*PAD - 20) // 2
        
        is_embedded = loc_idx == 2
        
        # Left: Standard (EXT/INT/PLT/EPL)
        left_cx = PAD + pill_w // 2
        left_sel = not is_embedded
        left_fill = f'{GREEN}12' if left_sel else '#fafafa'
        left_stroke = GREEN if left_sel else '#e2e8f0'
        left_sw = '2.5' if left_sel else '1'
        left_tc = '#334155' if left_sel else '#94a3b8'
        left_hc = GREEN if left_sel else '#94a3b8'
        
        left_check = f'''<circle cx="{PAD + pill_w - 12}" cy="{pill_y + 12}" r="7" fill="{GREEN}"/>
<text x="{PAD + pill_w - 12}" y="{pill_y + 16}" fill="white" font-size="9" text-anchor="middle" font-weight="700">OK</text>''' if left_sel else ''
        
        layers.add_elem(f'''
<path d="M{cx - DIAMOND_R},{dia_y} L{left_cx},{dia_y} L{left_cx},{pill_y - 8}" fill="none" stroke="{left_stroke}" stroke-width="2"/>
<polygon points="{left_cx},{pill_y} {left_cx-5},{pill_y-8} {left_cx+5},{pill_y-8}" fill="{left_stroke}"/>

<rect x="{PAD}" y="{pill_y}" width="{pill_w}" height="{PILL_H}" rx="6" fill="{left_fill}" stroke="{left_stroke}" stroke-width="{left_sw}"/>
{left_check}
<text x="{left_cx}" y="{pill_y + 20}" fill="{left_hc}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">Standard</text>
<text x="{left_cx}" y="{pill_y + 36}" fill="{left_tc}" font-size="{D.f_small}" text-anchor="middle">EXT / INT / PLT / EPL</text>

<text x="{left_cx}" y="{pill_y + 56}" fill="{CYAN}" font-size="{D.f_body}" text-anchor="middle" font-weight="600">a += da/dN × dN</text>
<text x="{left_cx}" y="{pill_y + 72}" fill="{left_tc}" font-size="{D.f_small}" text-anchor="middle">Single direction growth</text>
<text x="{left_cx}" y="{pill_y + 88}" fill="#94a3b8" font-size="{D.f_tiny}" text-anchor="middle">(crack tip moves into wall)</text>
''')
        
        # Right: EMBEDDED (2×)
        right_cx = w - PAD - pill_w // 2
        right_fill = f'{GREEN}12' if is_embedded else '#fafafa'
        right_stroke = GREEN if is_embedded else '#e2e8f0'
        right_sw = '2.5' if is_embedded else '1'
        right_tc = '#334155' if is_embedded else '#94a3b8'
        right_hc = GREEN if is_embedded else '#94a3b8'
        
        right_check = f'''<circle cx="{w - PAD - 12}" cy="{pill_y + 12}" r="7" fill="{GREEN}"/>
<text x="{w - PAD - 12}" y="{pill_y + 16}" fill="white" font-size="9" text-anchor="middle" font-weight="700">OK</text>''' if is_embedded else ''
        
        layers.add_elem(f'''
<path d="M{cx + DIAMOND_R},{dia_y} L{right_cx},{dia_y} L{right_cx},{pill_y - 8}" fill="none" stroke="{right_stroke}" stroke-width="2"/>
<polygon points="{right_cx},{pill_y} {right_cx-5},{pill_y-8} {right_cx+5},{pill_y-8}" fill="{right_stroke}"/>

<rect x="{w - PAD - pill_w}" y="{pill_y}" width="{pill_w}" height="{PILL_H}" rx="6" fill="{right_fill}" stroke="{right_stroke}" stroke-width="{right_sw}"/>
{right_check}
<text x="{right_cx}" y="{pill_y + 20}" fill="{right_hc}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">EMBEDDED</text>
<text x="{right_cx}" y="{pill_y + 36}" fill="{right_tc}" font-size="{D.f_small}" text-anchor="middle">Buried crack only</text>

<text x="{right_cx}" y="{pill_y + 56}" fill="{RED}" font-size="{D.f_body}" text-anchor="middle" font-weight="700">a += 2 × da/dN × dN</text>
<text x="{right_cx}" y="{pill_y + 72}" fill="{right_tc}" font-size="{D.f_small}" text-anchor="middle">Both directions (2×)</text>
<text x="{right_cx}" y="{pill_y + 88}" fill="{AMBER}" font-size="{D.f_tiny}" text-anchor="middle">p -= da/dN × dN (toward surface!)</text>
''')
        
        # Merge to common operations
        merge_y = pill_y + PILL_H + 15
        common_y = merge_y + PILLS_TO_COMMON
        
        layers.add_elem(f'''
<line x1="{left_cx}" y1="{pill_y + PILL_H}" x2="{left_cx}" y2="{merge_y}" stroke="{left_stroke}" stroke-width="1.5"/>
<line x1="{right_cx}" y1="{pill_y + PILL_H}" x2="{right_cx}" y2="{merge_y}" stroke="{right_stroke}" stroke-width="1.5"/>
<line x1="{left_cx}" y1="{merge_y}" x2="{right_cx}" y2="{merge_y}" stroke="{TEAL}" stroke-width="2"/>
<circle cx="{cx}" cy="{merge_y}" r="4" fill="{TEAL}"/>
<line x1="{cx}" y1="{merge_y + 4}" x2="{cx}" y2="{common_y - 8}" stroke="{TEAL}" stroke-width="2"/>
<polygon points="{cx},{common_y} {cx-6},{common_y-8} {cx+6},{common_y-8}" fill="{TEAL}"/>
''')
        
        # Common operations box
        layers.add_elem(f'''
<rect x="{PAD}" y="{common_y}" width="{w-2*PAD}" height="{COMMON_H}" rx="6" fill="{TEAL}08" stroke="{TEAL}" stroke-width="2"/>
<text x="{PAD + 12}" y="{common_y + 20}" fill="{TEAL}" font-size="{D.f_body + 1}" font-weight="700">Common to ALL locations:</text>

<text x="{PAD + 12}" y="{common_y + 42}" fill="{BLUE}" font-size="{D.f_body}" font-weight="600">c += dc/dN × dN</text>
<text x="{PAD + 180}" y="{common_y + 42}" fill="#64748b" font-size="{D.f_small}">- Length grows at both tips (always)</text>

<text x="{PAD + 12}" y="{common_y + 62}" fill="#334155" font-size="{D.f_body}" font-weight="600">Nc += dN</text>
<text x="{PAD + 180}" y="{common_y + 62}" fill="#64748b" font-size="{D.f_small}">- Accumulate cycle count</text>
''')
        
        # Loop back indicator
        loop_y = common_y + COMMON_H + COMMON_TO_LOOP
        layers.add_elem(f'''
<rect x="{PAD}" y="{loop_y}" width="{w-2*PAD}" height="{LOOP_H}" rx="6" fill="{PURPLE}08" stroke="{PURPLE}" stroke-width="2"/>
<text x="{PAD + 12}" y="{loop_y + 20}" fill="{PURPLE}" font-size="{D.f_body + 1}" font-weight="700">🔄 Loop back to Step 2</text>

<text x="{PAD + 12}" y="{loop_y + 42}" fill="#334155" font-size="{D.f_body}">Continue to next histogram bin, then next increment</text>
<text x="{PAD + 12}" y="{loop_y + 58}" fill="#64748b" font-size="{D.f_small}">Until: FAD fails, geometry limit, or max years reached</text>
''')
        
        h = loop_y + LOOP_H + LOOP_TO_BOTTOM
    
    # Input source label
    input_h = 55 if D == Z1 else 45
    input_svg = f'''
<rect x="{-68}" y="{h//2 - input_h//2}" width="58" height="{input_h}" rx="6" fill="{TEAL}10" stroke="{TEAL}" stroke-dasharray="4,2"/>
<text x="{-39}" y="{h//2 - input_h//2 + 14}" fill="{TEAL}" font-size="{D.f_label + 1}" text-anchor="middle" font-weight="600">INPUT</text>
<text x="{-39}" y="{h//2 - input_h//2 + 28}" fill="{CYAN}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">da/dN</text>
<text x="{-39}" y="{h//2 - input_h//2 + 42}" fill="{BLUE}" font-size="{D.f_small}" text-anchor="middle" font-weight="600">dc/dN</text>
<line x1="-10" y1="{h//2}" x2="0" y2="{h//2}" stroke="{TEAL}" stroke-dasharray="3,2"/>
'''
    
    svg = f'''<g transform="translate({x - w//2},{y})">
{input_svg}
<rect width="{w}" height="{h}" rx="12" fill="white" stroke="{TEAL}" stroke-width="2" filter="url(#shadow)"/>
<rect width="{w}" height="{hdr}" rx="12" fill="{TEAL}"/>
<rect y="{hdr-10}" width="{w}" height="10" fill="{TEAL}"/>
<circle cx="20" cy="{hdr//2}" r="11" fill="white"/>
<text x="20" y="{hdr//2+4}" fill="{TEAL}" font-size="{D.f_title}" text-anchor="middle" font-weight="700">6</text>
<text x="{w//2 + 12}" y="{hdr//2+4}" fill="white" font-size="{D.f_title}" text-anchor="middle" font-weight="600">Grow Crack</text>
{layers.render()}
</g>'''
    
    return svg, h



# ===============================================================================
# REMAINING HELPERS (diamonds, pills, arrows, etc.)
# ===============================================================================

def _diamond(cx: int, cy: int, r: int, text: str, D: LadderDims) -> str:
    """Decision diamond."""
    inner = int(r * 0.71)
    return f'''<g transform="translate({cx},{cy})">
<g transform="rotate(45)">
<rect x="{-inner-3}" y="{-inner-3}" width="{(inner+3)*2}" height="{(inner+3)*2}" rx="4" fill="{AMBER}15"/>
<rect x="{-inner}" y="{-inner}" width="{inner*2}" height="{inner*2}" rx="4" fill="#fef3c7" stroke="{AMBER}" stroke-width="2"/>
</g>
<text y="4" fill="#92400e" font-size="{D.f_body}" text-anchor="middle" font-weight="700">{text}</text>
</g>'''


def _outcome_pill(x: int, y: int, w: int, h: int, color: str,
                  text: str, subtext: str, selected: bool, D: LadderDims) -> str:
    """Branch outcome pill."""
    bx = x - w // 2
    fill = f'{color}15' if selected else '#f8fafc'
    stroke = color if selected else '#e2e8f0'
    tc = color if selected else '#94a3b8'
    sw = '2' if selected else '1'
    opacity = '1' if selected else '0.5'
    
    check = f'<circle cx="{w-10}" cy="10" r="5" fill="{color}"/><text x="{w-10}" y="13" fill="white" font-size="6" text-anchor="middle">OK</text>' if selected else ''
    
    sub = f'<text x="{w//2}" y="{h//2+11}" fill="{tc}" font-size="{D.f_small}" text-anchor="middle" opacity="0.8">{subtext}</text>' if subtext else ''
    ty = h//2 + 4 if not subtext else h//2 - 2
    
    return f'''<g transform="translate({bx},{y})" opacity="{opacity}">
<rect width="{w}" height="{h}" rx="{h//2}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>
<text x="{w//2}" y="{ty}" fill="{tc}" font-size="{D.f_label}" text-anchor="middle" font-weight="600">{text}</text>
{sub}{check}
</g>'''


def _exit_pill(x: int, y: int, w: int, h: int, label: str, D: LadderDims) -> str:
    """Exit pill."""
    bx = x - w // 2
    return f'''<g transform="translate({bx},{y})" opacity="0.6">
<rect width="{w}" height="{h}" rx="{h//2}" fill="{RED}15" stroke="{RED}" stroke-width="1.5"/>
<text x="{w//2}" y="{h//2-3}" fill="{RED}" font-size="{D.f_label}" text-anchor="middle" font-weight="700">EXIT</text>
<text x="{w//2}" y="{h//2+9}" fill="{RED}" font-size="{D.f_small}" text-anchor="middle">{label}</text>
</g>'''


def _loop_header(x: int, y: int, w: int, color: str, title: str, 
                 condition: str, D: LadderDims) -> str:
    """Loop header."""
    return f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{D.loop_hdr_h}" rx="5" fill="{color}"/>
<text x="10" y="{D.loop_hdr_h//2+4}" fill="white" font-size="{D.f_body}" font-weight="700">{title}</text>
<rect x="{len(title)*7+18}" y="4" width="{len(condition)*5+12}" height="{D.loop_hdr_h-8}" rx="3" fill="white" opacity="0.2"/>
<text x="{len(title)*7+24}" y="{D.loop_hdr_h//2+3}" fill="white" font-size="{D.f_label}">{condition}</text>
</g>'''


def _loop_footer(x: int, y: int, w: int, color: str, text: str, D: LadderDims) -> str:
    """Loop footer."""
    h = 20
    return f'''<g transform="translate({x},{y})">
<rect width="{w}" height="{h}" rx="{h//2}" fill="{color}12" stroke="{color}" stroke-dasharray="4,2"/>
<text x="{w//2}" y="{h//2+4}" fill="{color}" font-size="{D.f_label}" text-anchor="middle">↺ {text}</text>
</g>'''


def _arrow_v(layers: Layers, x: int, y1: int, y2: int, color: str, selected: bool = True):
    """Vertical arrow."""
    c = color if selected else UNSELECTED
    add_dot(layers, x, y1, c)
    layers.add_conn('\n'.join([
        line_v(x, y1 + CONN_R, y2 - ARROW_H, c),
        arrow_down(x, y2, c),
    ]), selected)


def _side_diamond_split(layers: Layers, box_x: int, box_y: int, box_w: int, box_h: int,
                        dia_x: int, dia_r: int, yes_y: int, exit_x: int,
                        color: str, yes_sel: bool, D: LadderDims):
    """Side diamond with YES/NO split."""
    box_right = box_x + box_w // 2
    dia_y = box_y + box_h // 2
    
    add_dot(layers, box_right, dia_y, color)
    layers.add_conn('\n'.join([
        line_h(box_right + CONN_R, dia_y, dia_x - dia_r - ARROW_H, color),
        arrow_right(dia_x - dia_r, dia_y, color),
    ]), True)
    
    yes_c = GREEN if yes_sel else UNSELECTED
    add_dot(layers, dia_x, dia_y + dia_r, yes_c)
    layers.add_conn('\n'.join([
        line_v(dia_x, dia_y + dia_r + CONN_R, yes_y - ARROW_H, yes_c),
        arrow_down(dia_x, yes_y, yes_c),
    ]), yes_sel)
    layers.add_label(f'<text x="{dia_x + 8}" y="{dia_y + dia_r + 14}" fill="{GREEN}" font-size="{D.f_label}" font-weight="600">YES</text>')
    
    no_c = RED if not yes_sel else UNSELECTED
    add_dot(layers, dia_x + dia_r, dia_y, no_c)
    layers.add_conn('\n'.join([
        line_h(dia_x + dia_r + CONN_R, dia_y, exit_x - D.pill_w//2 - ARROW_H, no_c),
        arrow_right(exit_x - D.pill_w//2, dia_y, no_c),
    ]), not yes_sel)
    layers.add_label(f'<text x="{dia_x + dia_r + 8}" y="{dia_y - 6}" fill="{RED}" font-size="{D.f_label}" font-weight="600">NO</text>')
    
    return dia_y


def _split_three_way(layers: Layers, dia_cx: int, dia_cy: int, dia_r: int,
                     left_x: int, center_x: int, right_x: int, target_y: int,
                     color: str, selected_idx: int, D: LadderDims):
    """Three-way split."""
    bar_y = dia_cy + dia_r + (target_y - dia_cy - dia_r) // 3
    
    add_dot(layers, dia_cx, dia_cy + dia_r, color)
    layers.add_conn(line_v(dia_cx, dia_cy + dia_r + CONN_R, bar_y, color), True)
    
    for i, pos in enumerate([left_x, center_x, right_x]):
        sel = (i == selected_idx)
        c = color if sel else UNSELECTED
        
        if pos < dia_cx:
            layers.add_conn('\n'.join([
                corner_dl(dia_cx, bar_y, CORNER_R, c),
                line_h(pos + CORNER_R, bar_y, dia_cx - CORNER_R, c),
                corner_ld(pos, bar_y, CORNER_R, c),
                line_v(pos, bar_y + CORNER_R, target_y - ARROW_H, c),
                arrow_down(pos, target_y, c),
            ]), sel)
        elif pos > dia_cx:
            layers.add_conn('\n'.join([
                corner_dr(dia_cx, bar_y, CORNER_R, c),
                line_h(dia_cx + CORNER_R, bar_y, pos - CORNER_R, c),
                corner_rd(pos, bar_y, CORNER_R, c),
                line_v(pos, bar_y + CORNER_R, target_y - ARROW_H, c),
                arrow_down(pos, target_y, c),
            ]), sel)
        else:
            layers.add_conn('\n'.join([
                line_v(dia_cx, bar_y, target_y - ARROW_H, c),
                arrow_down(dia_cx, target_y, c),
            ]), sel)


def _merge_three_way(layers: Layers, left_x: int, center_x: int, right_x: int,
                     y1: int, target_x: int, target_y: int,
                     color: str, selected_idx: int, D: LadderDims):
    """Three-way merge."""
    bar_y = y1 + (target_y - y1) // 2
    
    for i, pos in enumerate([left_x, center_x, right_x]):
        sel = (i == selected_idx)
        c = color if sel else UNSELECTED
        add_dot(layers, pos, y1, c)
        
        if pos < target_x:
            layers.add_conn('\n'.join([
                line_v(pos, y1 + CONN_R, bar_y - CORNER_R, c),
                corner_dr(pos, bar_y, CORNER_R, c),
                line_h(pos + CORNER_R, bar_y, target_x - CORNER_R, c),
                corner_rd(target_x, bar_y, CORNER_R, c),
            ]), sel)
        elif pos > target_x:
            layers.add_conn('\n'.join([
                line_v(pos, y1 + CONN_R, bar_y - CORNER_R, c),
                corner_dl(pos, bar_y, CORNER_R, c),
                line_h(target_x + CORNER_R, bar_y, pos - CORNER_R, c),
                corner_ld(target_x, bar_y, CORNER_R, c),
            ]), sel)
        else:
            layers.add_conn(line_v(pos, y1 + CONN_R, bar_y, c), sel)
    
    layers.add_conn('\n'.join([
        line_v(target_x, bar_y + CORNER_R, target_y - ARROW_H, color),
        arrow_down(target_x, target_y, color),
    ]), True)


# ===============================================================================
# MAIN RENDERER
# ===============================================================================

def _render_ladder(D: LadderDims, data: Dict[str, Any]) -> Tuple[str, Dict]:
    """Render ladder flowchart with rich educational cards."""
    layers = Layers()
    
    # Data
    init_a = data.get('init_a', data.get('a', 2.0))
    init_2c = data.get('init_2c', data.get('2c', 15.0))
    wt = data.get('wt', 31.75)
    paris = data.get('paris', {'m1': 4.30, 'm2': 3.00, 'dk_th': 57})
    m1, m2 = paris.get('m1', 4.30), paris.get('m2', 3.00)
    kr = data.get('final_kr', 0.65)
    lr = data.get('final_lr', 0.72)
    life_color = data.get('life_color', GREEN)
    n_bins = data.get('n_bins', 87)
    crack_loc = data.get('crack_location', 'EXTERNAL')
    
    is_fad_safe = kr < 0.95 if kr else True
    is_geom_ok = (init_a / wt) < 1.0 and (init_a / (init_2c/2)) <= 1.0
    is_embedded = crack_loc == 'EMBEDDED'
    paris_sel = 1
    grow_sel = 0 if is_embedded else 1
    


    if D == Z0:
        START_Y = 0
        FAD_LINE_LENGTH = 120      # Horizontal line: FAD card -> Safe diamond
        GEOM_LINE_LENGTH = 140     # Horizontal line: Geometry card -> OK diamond
        MAIN_X = 270
        HIST_TO_FAD_OFFSET = 50
        HIST_TO_FAD_V_GAP = 40
        YEAR_W = TOTAL_WIDTH - 80     # Outermost loop
        LOOP_INDENT = 30
        YEAR_X = 35
        INC_X = 50
        BIN_X = 65
        FOOTER_GAP = 35
    else:
        START_Y = 300
        FAD_LINE_LENGTH = 190
        GEOM_LINE_LENGTH = 220
        MAIN_X = 300
        HIST_TO_FAD_OFFSET = 150
        HIST_TO_FAD_V_GAP = 40
        YEAR_W = TOTAL_WIDTH + 30     # Wider for Z1
        LOOP_INDENT = 35
        YEAR_X = 30
        INC_X = 45
        BIN_X = 60
        FOOTER_GAP = 40

    CENTER_X = TOTAL_WIDTH // 2
    # MAIN_X = 300
    
    y = START_Y
    
#     # Header
#     header = f'''
# <text x="{CENTER_X}" y="22" fill="{PURPLE}" font-size="{D.f_title + 4}" font-weight="700" text-anchor="middle">🔄 MAIN CALCULATION LOOP</text>
# <text x="{CENTER_X}" y="42" fill="#94a3b8" font-size="{D.f_body}" text-anchor="middle">Cycle-by-cycle crack growth simulation</text>
# '''
    # y = 60
    
#     # Initialize pill
#     init_w, init_h = 150, 42
    init_x = MAIN_X
#     layers.add_elem(f'''<g transform="translate({init_x - init_w//2},{y})">
# <rect width="{init_w}" height="{init_h}" rx="{init_h//2}" fill="{GREEN}12" stroke="{GREEN}" stroke-width="2"/>
# <text x="{init_w//2}" y="17" fill="{GREEN}" font-size="{D.f_title}" text-anchor="middle" font-weight="700">INITIALIZE</text>
# <text x="{init_w//2}" y="32" fill="#64748b" font-size="{D.f_body}" text-anchor="middle">a₀={init_a:.2f}, 2c₀={init_2c:.1f}</text>
# </g>''')
    
#     # Input label for init
#     layers.add_elem(f'''
# <rect x="{init_x - init_w//2 - 58}" y="{y + 7}" width="50" height="28" rx="4" fill="{GREEN}10" stroke="{GREEN}" stroke-dasharray="3,2"/>
# <text x="{init_x - init_w//2 - 33}" y="{y + 18}" fill="{GREEN}" font-size="{D.f_label}" text-anchor="middle" font-weight="600">Col ③</text>
# <text x="{init_x - init_w//2 - 33}" y="{y + 30}" fill="#64748b" font-size="{D.f_small}" text-anchor="middle">Crack</text>
# ''')
    
#     y += init_h + D.v_gap
    
    # Loop headers
    year_y = y
    # year_w = TOTAL_WIDTH - 80
    year_w = YEAR_W
    layers.add_elem(_loop_header(40, y, year_w, PURPLE, "YEAR", "< 60", D))
    # _arrow_v(layers, init_x, y - D.v_gap + init_h, y, GREEN)
    y += D.loop_hdr_h + D.v_gap
    
    inc_y = y
    # inc_w = year_w - 30
    inc_w = year_w - LOOP_INDENT
    layers.add_elem(_loop_header(55, y, inc_w, BLUE, "INCREMENT", "< 100", D))
    y += D.loop_hdr_h + D.v_gap
    
    bin_y = y
    # bin_w = inc_w - 30
    bin_w = inc_w - LOOP_INDENT
    layers.add_elem(_loop_header(70, y, bin_w, CYAN, "BIN", f"< {n_bins}", D))
    y += D.loop_hdr_h + D.v_gap
    
    # Step 1: Get Histogram
    s1_x = MAIN_X
    s1_y = y
    s1_svg, s1_h, s1_anchors = _step1_histogram(s1_x, s1_y, D, data)
    layers.add_elem(s1_svg)
    y += s1_h + HIST_TO_FAD_V_GAP
    
    # Step 2: FAD Check
    s2_x = s1_x + HIST_TO_FAD_OFFSET   
    s2_y = y
    # s2_svg, s2_h = _step2_fad(s2_x, s2_y, D, data)
    s2_svg, s2_h, s2_anchors = _step2_fad(s2_x, s2_y, D, data) 
    layers.add_elem(s2_svg)
    
    # Diagonal arrow s1 -> s2
    add_dot(layers, s1_x, s1_y + s1_h, AMBER)
    corner_y = s1_y + s1_h + (s2_y - s1_y - s1_h) // 2
    layers.add_conn('\n'.join([
        line_v(s1_x, s1_y + s1_h + CONN_R, corner_y - CORNER_R, AMBER),
        corner_dr(s1_x, corner_y, CORNER_R, AMBER),
        line_h(s1_x + CORNER_R, corner_y, s2_x - CORNER_R, AMBER),
        corner_rd(s2_x, corner_y, CORNER_R, AMBER),
        line_v(s2_x, corner_y + CORNER_R, s2_y - ARROW_H, AMBER),
        arrow_down(s2_x, s2_y, AMBER),
    ]), True)
    
    # FAD diamond and branches
    # fad_dia_x = s2_x + D.box_w//2 + D.h_gap + D.diamond_r + 10
    fad_w = D.box_w + (100 if D == Z0 else 295)  # Match WIDTH_EXTRA from _step2_fad
    fad_dia_x = s2_x + fad_w//2 + FAD_LINE_LENGTH + D.diamond_r
    fad_dia_y = s2_y + s2_h // 2
    layers.add_elem(_diamond(fad_dia_x, fad_dia_y, D.diamond_r, "Safe?", D))
    
    fad_exit_x = fad_dia_x + D.diamond_r + D.exit_gap
    layers.add_elem(_exit_pill(fad_exit_x, fad_dia_y - D.pill_h//2, D.pill_w, D.pill_h, "FAD", D))
    
    fad_yes_y = fad_dia_y + D.diamond_r + D.v_gap
    layers.add_elem(_outcome_pill(fad_dia_x, fad_yes_y, D.pill_w, D.pill_h, GREEN, "YES", "Continue", is_fad_safe, D))
    
    _side_diamond_split(layers, s2_x, s2_y, fad_w, s2_h, fad_dia_x, D.diamond_r, fad_yes_y, fad_exit_x, GREEN, is_fad_safe, D)
    
    y = fad_yes_y + D.pill_h + D.v_gap
    
    # Step 3: Geometry
    s3_x = fad_dia_x
    s3_y = y
    s3_svg, s3_h, s3_anchors = _step3_geometry(s3_x, s3_y, D, data)
    layers.add_elem(s3_svg)
    _arrow_v(layers, fad_dia_x, fad_yes_y + D.pill_h, s3_y, GREEN, is_fad_safe)
    
    geom_w = D.box_w + (30 if D == Z0 else 70)  # Match WIDTH_EXTRA
    geom_dia_x = s3_x + geom_w//2 + GEOM_LINE_LENGTH + D.diamond_r

    # geom_dia_x = s3_x + D.box_w//2 + D.h_gap + D.diamond_r + 10
    geom_dia_y = s3_y + s3_h // 2
    layers.add_elem(_diamond(geom_dia_x, geom_dia_y, D.diamond_r, "OK?", D))
    
    geom_exit_x = geom_dia_x + D.diamond_r + D.exit_gap
    layers.add_elem(_exit_pill(geom_exit_x, geom_dia_y - D.pill_h//2, D.pill_w, D.pill_h, "GEOM", D))
    
    geom_yes_y = geom_dia_y + D.diamond_r + D.v_gap
    layers.add_elem(_outcome_pill(geom_dia_x, geom_yes_y, D.pill_w, D.pill_h, GREEN, "YES", "Continue", is_geom_ok, D))
    
    _side_diamond_split(layers, s3_x, s3_y,geom_w, s3_h, geom_dia_x, D.diamond_r, geom_yes_y, geom_exit_x, ORANGE, is_geom_ok, D)
    
    y = geom_yes_y + D.pill_h + D.v_gap
    
    # Step 4: Calculate K
    s4_x = geom_dia_x
    s4_y = y
    s4_svg, s4_h, s4_anchors = _step4_calculate_k(s4_x, s4_y, D, data)
    layers.add_elem(s4_svg)
    _arrow_v(layers, geom_dia_x, geom_yes_y + D.pill_h, s4_y, GREEN, is_geom_ok)
    
    y += s4_h + D.v_gap
    

    # ===========================================================================
    # ΔK DIAMOND (standalone, after Step 4)
    # ===========================================================================
    
    dk_x = s4_x
    dk_y = y
    dk_svg, dk_h = _delta_k_diamond(dk_x, dk_y, D, data)
    layers.add_elem(dk_svg)
    
    # Arrow from Step 4 to ΔK diamond
    _arrow_v(layers, s4_x, s4_y + s4_h, dk_y, PURPLE)
    
    # ΔK label on arrow
    layers.add_elem(f'''
<rect x="{s4_x + 8}" y="{s4_y + s4_h + 3}" width="28" height="16" rx="3" fill="{PURPLE}15" stroke="{PURPLE}"/>
<text x="{s4_x + 22}" y="{s4_y + s4_h + 14}" fill="{PURPLE}" font-size="{D.f_small}" text-anchor="middle">ΔK</text>
''')
    
    y += dk_h + D.v_gap
    
    # ===========================================================================
    # STEP 5: PARIS LAW (simplified card)
    # ===========================================================================
    
    s5_x = dk_x
    s5_y = y
    s5_svg, s5_h, s5_anchors = _step5_paris(s5_x, s5_y, D, data)
    layers.add_elem(s5_svg)
    
    # Arrow from ΔK diamond merge point to Step 5
    _arrow_v(layers, dk_x, dk_y + dk_h, s5_y, ORANGE)
    
    y += s5_h + D.v_gap
    
    # ===========================================================================
    # LOCATION DIAMOND (EMBEDDED vs Standard - replaces Step 6 + Type diamond)
    # ===========================================================================
    
    loc_x = s5_x
    loc_y = y +20
    loc_svg, loc_h, loc_anchors = _location_growth_diamond(loc_x, loc_y, D, data)
    layers.add_elem(loc_svg)
    
    # Arrow from Step 5 to Location diamond
    _arrow_v(layers, s5_x, s5_y + s5_h, loc_y, TEAL)
    
    # da/dN, dc/dN label on arrow
    layers.add_elem(f'''
<rect x="{s5_x + 8}" y="{s5_y + s5_h + 10}" width="55" height="16" rx="3" fill="{TEAL}15" stroke="{TEAL}"/>
<text x="{s5_x + 35}" y="{s5_y + s5_h + 21}" fill="{TEAL}" font-size="{D.f_small}" text-anchor="middle">da/dN, dc/dN</text>
''')
    
    y += loc_h + D.v_gap + 20

    # ===========================================================================
    # LOOP FOOTERS
    # ===========================================================================
    
    FOOTER_PAD = 10
    # Arrow from location diamond to first footer
    loc_bottom = loc_y + loc_h 
    merge_y = y + 15
    add_dot(layers, loc_x, loc_bottom, TEAL)  # Changed: y -> loc_bottom
    layers.add_conn(line_v(loc_x, loc_bottom + CONN_R, merge_y, TEAL), True)
    
    # BIN footer
    layers.add_elem(_loop_footer(BIN_X + FOOTER_PAD, merge_y, bin_w - FOOTER_PAD, CYAN, "j++ next bin", D))
    bin_end_y = merge_y + 28
    
    # INCREMENT footer
    y = bin_end_y + 20  # Was: merge_y + 35
    layers.add_elem(_loop_footer(INC_X + FOOTER_PAD, y, inc_w - FOOTER_PAD, BLUE, "i++ next increment", D))
    inc_end_y = y + 28
    
    # Safety note
    y = inc_end_y + 20  # Was: y += 35
    layers.add_elem(f'''
<rect x="{YEAR_X + FOOTER_PAD}" y="{y}" width="{year_w - FOOTER_PAD}" height="24" rx="5" fill="{PURPLE}08" stroke="{PURPLE}" stroke-dasharray="4,2"/>
<text x="{YEAR_X + FOOTER_PAD + 15}" y="{y+16}" fill="{PURPLE}" font-size="{D.f_body}">Safety: loops × blocks &lt; 5000</text>
''')
    
    # YEAR footer
    y += 32
    layers.add_elem(_loop_footer(YEAR_X + FOOTER_PAD, y, year_w - FOOTER_PAD, PURPLE, "year++ next year", D))
    year_end_y = y + 28
    
    y = year_end_y
    
    # ===========================================================================
    # LOOP CONTAINERS
    # ===========================================================================
    
    layers.elements.insert(0, f'''
<rect x="{BIN_X}" y="{bin_y-3}" width="{bin_w+10}" height="{bin_end_y - bin_y + 10}"
      rx="8" fill="{CYAN}02" stroke="{CYAN}" stroke-width="1.5" stroke-dasharray="6,3"/>
''')
    layers.elements.insert(0, f'''
<rect x="{INC_X}" y="{inc_y-3}" width="{inc_w+10}" height="{inc_end_y - inc_y + 10}"
      rx="10" fill="{BLUE}02" stroke="{BLUE}" stroke-width="1.5" stroke-dasharray="6,3"/>
''')
    layers.elements.insert(0, f'''
<rect x="{YEAR_X}" y="{year_y-3}" width="{year_w+10}" height="{year_end_y - year_y + 10}"
      rx="12" fill="{PURPLE}02" stroke="{PURPLE}" stroke-width="1.5" stroke-dasharray="6,3"/>
''')
    
    
    

    # Results pill
    results_y = y + 20
    results_svg, results_h = results_pill(CENTER_X, results_y, D, data)
    layers.add_elem(results_svg)
    
    _arrow_v(layers, CENTER_X, year_end_y, results_y, get_life_color(data.get('life')))
    
    y = results_y + results_h + 40
    
    # ===========================================================================
    # RESULTS CARDS (embedded, positioned correctly for this zoom level)
    # ===========================================================================
    
    cards_svg, cards_h, cards_w = _results_cards(D, data)
    cards_x = CENTER_X - cards_w // 2  # Center horizontally
    
    layers.add_elem(f'''
<g class="results-cards" transform="translate({cards_x}, {y})">
    <text x="{cards_w // 2}" y="20" fill="#475569" font-size="13" font-weight="700" letter-spacing="0.05em" text-anchor="middle">RESULTS</text>
    <text x="{cards_w // 2}" y="40" fill="#94a3b8" font-size="9" text-anchor="middle">Analysis output summary</text>
    <g transform="translate(0, 55)">{cards_svg}</g>
</g>
''')
    

    # FAD region position (s2_x is center, fad_w is width)
    s1_w = D.box_w 
    fad_left = s2_x - fad_w // 2
    s4_w = D.box_w + (70 if D == Z0 else 140)  # Match WIDTH_EXTRA from _step4_calculate_k
    # Get card widths
    s3_w = D.box_w + (30 if D == Z0 else 70)
    s4_w = D.box_w + (70 if D == Z0 else 140)
    s5_w = D.box_w + (80 if D == Z0 else 140)

    anchors = {
        # Step 1 Get Histogram (right side entry)
        'histogram_right': s1_x + s1_w//2 - PAD,
        'histogram_cy': s1_y + s1_anchors['histogram_cy'],
        
        # Step 4 Context box (right side entry for histogram Pm,Pb)
        'step4_context_right': s4_x + s4_w//2 - PAD,
        'step4_context_cy': s4_y + s4_anchors['context_cy'],

        # Static Load Check (inside FAD region)
        'static_load_right': fad_left + s2_anchors['static_load_right'],  # NOT static_load_left!
        'static_load_cy': s2_y + s2_anchors['static_load_cy'],
        # Location Diamond (inside FAD region)  
        'location_diamond_left': fad_left + s2_anchors['location_diamond_cx'] - D.diamond_r,
        'location_diamond_cy': s2_y + s2_anchors['location_diamond_cy'],
        
        # Geometry Check Location Diamond (Step 3)
        'geom_diamond_right': s3_x - (D.box_w + (30 if D == Z0 else 70))//2 + s3_anchors['location_diamond_right'],
        'geom_diamond_cy': s3_y + s3_anchors['location_diamond_cy'],

        # Step 4 Calculate ΔK Location Diamond
        'step4_diamond_left': s4_x - s4_w//2 + s4_anchors['location_diamond_left'],
        'step4_diamond_cy': s4_y + s4_anchors['location_diamond_cy'],
        
        # Step 4 Y Factor box (right side)
        'step4_y_factor_left': s4_x - s4_w//2 + s4_anchors['y_factor_left'],
        'step4_y_factor_cy': s4_y + s4_anchors['y_factor_cy'],

        # Location Growth Diamond
        'loc_growth_diamond_left': loc_anchors['location_diamond_left'],
        'loc_growth_diamond_cy': loc_anchors['location_diamond_cy'],

        # FAD Apply SCF (2.3)
        'apply_scf_left': fad_left + s2_anchors['apply_scf_left'],
        'apply_scf_cy': s2_y + s2_anchors['apply_scf_cy'],
        
        # FAD Load Ratio (2.5a)
        'load_ratio_left': fad_left + s2_anchors['load_ratio_left'],
        'load_ratio_cy': s2_y + s2_anchors['load_ratio_cy'],

        # Step 3 Geometry Check card (right side)
        'geom_check_right': s3_x + s3_w//2 - PAD,
        'geom_check_top': s3_y + s3_anchors['geom_check_top'],
        
        # Step 3 All Limits Satisfied box (right side entry)
        'all_limits_right': (s3_x - s3_w//2) + s3_anchors['all_limits_right'],
        'all_limits_cy': s3_y + s3_anchors['all_limits_cy'],
        
        # Step 4 left edge (for lane calculation between Step 3 and Step 4)
        'step4_calc_left': s4_x - s4_w//2 + s4_anchors['calc_left'],
        
        # Step 4 Y Factor box (right side for geometry entry)
        'step4_y_factor_right': s4_x + s4_w//2 - PAD,
        
        # Location Growth All Types card (right side entry)
        'all_types_right': loc_anchors['all_types_right'],
        'all_types_cy': loc_anchors['all_types_cy'],

        'paris_right': s5_x + s5_w//2 - PAD,
        'paris_cy': s5_y + s5_anchors['paris_cy'],

        # Loop boundaries
        'year_loop_left': YEAR_X,
        'year_loop_top': year_y,
    }
    

    return  layers.render(), anchors


# def main_loop_section(data: Dict[str, Any]) -> str:
#     """Generate main loop section with both zoom levels."""
#     z0 = _render_ladder(Z0, data)
#     z1 = _render_ladder(Z1, data)
    
#     return f'''
# <g class="main-loop-section" transform="translate(30, {SECTION_MAIN_LOOP_Y})">
#     <g class="zoom-1-only">{z0}</g>
#     <g class="zoom-2">{z1}</g>
# </g>
# '''


def main_loop_section(data: Dict[str, Any]) -> Tuple[str, Dict, Dict]:
    """Generate main loop section with both zoom levels. Returns SVG and anchor points."""
    z0_svg, z0_anchors = _render_ladder(Z0, data)
    z1_svg, z1_anchors = _render_ladder(Z1, data)
    
    svg = f'''
<g class="main-loop-section" transform="translate(30, {SECTION_MAIN_LOOP_Y})">
    <g class="zoom-1-only">{z0_svg}</g>
    <g class="zoom-2">{z1_svg}</g>
</g>
'''
    return svg, z0_anchors, z1_anchors


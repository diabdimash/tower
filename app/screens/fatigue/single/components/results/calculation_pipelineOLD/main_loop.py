# """
# Main Loop Section for Calculation Pipeline Flowchart.

# Three calculation steps in the fatigue crack growth loop:
# 1. K Calculation - Stress intensity factor with all correction factors
# 2. FAD Check - Failure Assessment Diagram evaluation
# 3. Crack Growth - Paris law crack extension

# Each step has:
# - Zoom level 1: Simplified block with key equation
# - Zoom level 2+: Expanded detail with all sub-components
# """

# from typing import Dict, Any, Optional
# from .styles import BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY, ORANGE
# from .svg_utils import step_header, factor_box


# def k_calculation_block(zoom_level: int = 1, x: int = 150, y: int = 180) -> str:
#     """
#     Generate the K Calculation block (Step 1).
    
#     Args:
#         zoom_level: 1 for simple, 2 for expanded
#         x, y: Position offset within loop container
#     """
#     if zoom_level == 1:
#         return f'''
#         <g class="zoom-1 zoom-1-only" transform="translate({x}, {y})">
#             <rect width="180" height="100" rx="10" fill="white" stroke="{PURPLE}" stroke-width="2"/>
#             <rect width="180" height="35" rx="10" fill="{PURPLE}"/>
#             <circle cx="22" cy="17" r="12" fill="white"/>
#             <text x="22" y="22" fill="{PURPLE}" font-size="12" text-anchor="middle" font-weight="700">1</text>
#             <text x="45" y="23" fill="white" font-size="12" font-weight="600">K Calculation</text>
#             <text x="15" y="60" fill="#334155" font-size="10">K = M·fw·kt·Mk·Mm·σ·√πa</text>
#             <text x="15" y="80" fill="{BLUE}" font-size="9">Zoom in for factors -></text>
#         </g>'''
#     else:
#         return f'''
#         <g class="zoom-2" transform="translate({x}, {y - 15})">
#             <rect width="320" height="180" rx="10" fill="white" stroke="{PURPLE}" stroke-width="2"/>
#             <rect width="320" height="35" rx="10" fill="{PURPLE}"/>
#             <circle cx="22" cy="17" r="12" fill="white"/>
#             <text x="22" y="22" fill="{PURPLE}" font-size="12" text-anchor="middle" font-weight="700">1</text>
#             <text x="45" y="23" fill="white" font-size="12" font-weight="600">Stress Intensity Factor K</text>
            
#             <text x="15" y="55" fill="#334155" font-size="11" font-weight="500">K = M · fw · kt · Mk · km · Mm · Pm · √(πa)</text>
            
#             <!-- Factor boxes -->
#             <g transform="translate(15, 70)">
#                 <rect width="45" height="35" rx="4" fill="{PURPLE}15" stroke="{PURPLE}"/>
#                 <text x="22" y="15" fill="{PURPLE}" font-size="10" text-anchor="middle" font-weight="600">Mm</text>
#                 <text x="22" y="28" fill="#64748b" font-size="7" text-anchor="middle">geometry</text>
#             </g>
#             <g transform="translate(65, 70)">
#                 <rect width="45" height="35" rx="4" fill="{PURPLE}15" stroke="{PURPLE}"/>
#                 <text x="22" y="15" fill="{PURPLE}" font-size="10" text-anchor="middle" font-weight="600">Mk</text>
#                 <text x="22" y="28" fill="#64748b" font-size="7" text-anchor="middle">weld toe</text>
#             </g>
#             <g transform="translate(115, 70)">
#                 <rect width="45" height="35" rx="4" fill="{BLUE}15" stroke="{BLUE}"/>
#                 <text x="22" y="15" fill="{BLUE}" font-size="10" text-anchor="middle" font-weight="600">fw</text>
#                 <text x="22" y="28" fill="#64748b" font-size="7" text-anchor="middle">width</text>
#             </g>
#             <g transform="translate(165, 70)">
#                 <rect width="45" height="35" rx="4" fill="{BLUE}15" stroke="{BLUE}"/>
#                 <text x="22" y="15" fill="{BLUE}" font-size="10" text-anchor="middle" font-weight="600">M</text>
#                 <text x="22" y="28" fill="#64748b" font-size="7" text-anchor="middle">bulging</text>
#             </g>
#             <g transform="translate(215, 70)">
#                 <rect width="45" height="35" rx="4" fill="{AMBER}15" stroke="{AMBER}"/>
#                 <text x="22" y="15" fill="{AMBER}" font-size="10" text-anchor="middle" font-weight="600">kt</text>
#                 <text x="22" y="28" fill="#64748b" font-size="7" text-anchor="middle">SCF</text>
#             </g>
#             <g transform="translate(265, 70)">
#                 <rect width="45" height="35" rx="4" fill="#64748b15" stroke="#94a3b8"/>
#                 <text x="22" y="15" fill="#64748b" font-size="10" text-anchor="middle" font-weight="600">km</text>
#                 <text x="22" y="28" fill="#94a3b8" font-size="7" text-anchor="middle">=1.1</text>
#             </g>
            
#             <text x="15" y="130" fill="#94a3b8" font-size="9">Annex M: geometry factors | Annex P: parametric solutions</text>
            
#             <!-- Outputs -->
#             <rect x="15" y="145" width="140" height="25" rx="4" fill="{GREEN}10" stroke="{GREEN}"/>
#             <text x="85" y="162" fill="{GREEN}" font-size="9" text-anchor="middle">-> K to FAD (static)</text>
#             <rect x="165" y="145" width="140" height="25" rx="4" fill="{AMBER}10" stroke="{AMBER}"/>
#             <text x="235" y="162" fill="{AMBER}" font-size="9" text-anchor="middle">-> ΔK to Growth</text>
#         </g>'''


# def fad_check_block(final_kr: Optional[float] = None, final_lr: Optional[float] = None,
#                     life_color: str = GRAY, zoom_level: int = 1) -> str:
#     """
#     Generate the FAD Check block (Step 2).
    
#     Args:
#         final_kr, final_lr: Final assessment point coordinates
#         life_color: Color for the result point
#         zoom_level: 1 for simple, 2 for expanded
#     """
#     kr_str = f'{final_kr:.3f}' if final_kr else '--'
#     lr_str = f'{final_lr:.3f}' if final_lr else '--'
    
#     # Calculate point position on mini FAD (scaled)
#     if final_kr and final_lr:
#         point_x = 15 + min(final_lr / 1.2, 1) * 105
#         point_y = 80 - min(final_kr, 1) * 60
#         point_svg = f'<circle cx="{point_x}" cy="{point_y}" r="4" fill="{life_color}"/>'
#     else:
#         point_svg = ''
    
#     if zoom_level == 1:
#         return f'''
#         <g class="zoom-1 zoom-1-only" transform="translate(410, 80)">
#             <rect width="180" height="100" rx="10" fill="white" stroke="{GREEN}" stroke-width="2"/>
#             <rect width="180" height="35" rx="10" fill="{GREEN}"/>
#             <circle cx="22" cy="17" r="12" fill="white"/>
#             <text x="22" y="22" fill="{GREEN}" font-size="12" text-anchor="middle" font-weight="700">2</text>
#             <text x="45" y="23" fill="white" font-size="12" font-weight="600">FAD Check</text>
#             <text x="15" y="55" fill="#334155" font-size="10">Kr = K/Kmat</text>
#             <text x="15" y="70" fill="#334155" font-size="10">Lr = σref/σy</text>
#             <text x="15" y="88" fill="{AMBER}" font-size="8">! Static loads</text>
#         </g>'''
#     else:
#         return f'''
#         <g class="zoom-2" transform="translate(540, 65)">
#             <rect width="380" height="220" rx="10" fill="white" stroke="{GREEN}" stroke-width="2"/>
#             <rect width="380" height="35" rx="10" fill="{GREEN}"/>
#             <circle cx="22" cy="17" r="12" fill="white"/>
#             <text x="22" y="22" fill="{GREEN}" font-size="12" text-anchor="middle" font-weight="700">2</text>
#             <text x="45" y="23" fill="white" font-size="12" font-weight="600">Failure Assessment Diagram</text>
            
#             <!-- Warning -->
#             <rect x="15" y="45" width="350" height="25" rx="4" fill="#fef3c7" stroke="{AMBER}"/>
#             <text x="25" y="62" fill="#92400e" font-size="9">! Uses STATIC loads: Pm0 = 0.8×σy (not fatigue Pm)</text>
            
#             <!-- Kr box -->
#             <g transform="translate(15, 80)">
#                 <rect width="100" height="55" rx="6" fill="{PURPLE}10" stroke="{PURPLE}"/>
#                 <text x="50" y="20" fill="{PURPLE}" font-size="11" text-anchor="middle" font-weight="600">Kr</text>
#                 <text x="50" y="35" fill="#334155" font-size="9" text-anchor="middle">= K / Kmat</text>
#                 <text x="50" y="48" fill="{PURPLE}" font-size="10" text-anchor="middle" font-weight="600">{kr_str}</text>
#             </g>
            
#             <!-- Lr box -->
#             <g transform="translate(125, 80)">
#                 <rect width="100" height="55" rx="6" fill="{GREEN}10" stroke="{GREEN}"/>
#                 <text x="50" y="20" fill="{GREEN}" font-size="11" text-anchor="middle" font-weight="600">Lr</text>
#                 <text x="50" y="35" fill="#334155" font-size="9" text-anchor="middle">= σref / σy</text>
#                 <text x="50" y="48" fill="{GREEN}" font-size="10" text-anchor="middle" font-weight="600">{lr_str}</text>
#             </g>
            
#             <!-- Mini FAD curve -->
#             <g transform="translate(235, 80)">
#                 <rect width="130" height="90" rx="4" fill="#f8fafc" stroke="#e2e8f0"/>
#                 <path d="M15 80 Q40 20 70 35 Q100 55 115 80" fill="{GREEN}10" stroke="{GREEN}" stroke-width="1.5"/>
#                 <line x1="15" y1="80" x2="120" y2="80" stroke="#cbd5e1"/>
#                 <line x1="15" y1="80" x2="15" y2="15" stroke="#cbd5e1"/>
#                 <text x="70" y="75" fill="{GREEN}" font-size="8" text-anchor="middle">SAFE</text>
#                 {point_svg}
#             </g>
            
#             <!-- Decision -->
#             <rect x="15" y="145" width="350" height="30" rx="4" fill="#f8fafc"/>
#             <text x="30" y="165" fill="#334155" font-size="10">Check: Kr ≤ f(Lr)?  where f(Lr) = (1+0.5Lr²)^(-0.5) × [0.3+0.7exp(-μLr⁶)]</text>
            
#             <g transform="translate(15, 185)">
#                 <rect width="80" height="25" rx="4" fill="{GREEN}20" stroke="{GREEN}"/>
#                 <text x="40" y="17" fill="{GREEN}" font-size="9" text-anchor="middle" font-weight="600">OK SAFE</text>
#             </g>
#             <text x="105" y="202" fill="#64748b" font-size="10">-> Continue</text>
            
#             <g transform="translate(200, 185)">
#                 <rect width="80" height="25" rx="4" fill="{RED}20" stroke="{RED}"/>
#                 <text x="40" y="17" fill="{RED}" font-size="9" text-anchor="middle" font-weight="600">X FAIL</text>
#             </g>
#             <text x="290" y="202" fill="#64748b" font-size="10">-> EXIT</text>
#         </g>'''


# def crack_growth_block(paris: Dict[str, Any], zoom_level: int = 1) -> str:
#     """
#     Generate the Crack Growth block (Step 3).
    
#     Args:
#         paris: Paris law parameters
#         zoom_level: 1 for simple, 2 for expanded
#     """
#     m1 = paris.get('m1', 4.30)
#     m2 = paris.get('m2', 3.00)
    
#     if zoom_level == 1:
#         return f'''
#         <g class="zoom-1 zoom-1-only" transform="translate(620, 260)">
#             <rect width="200" height="100" rx="10" fill="white" stroke="{AMBER}" stroke-width="2"/>
#             <rect width="200" height="35" rx="10" fill="{AMBER}"/>
#             <circle cx="22" cy="17" r="12" fill="white"/>
#             <text x="22" y="22" fill="{AMBER}" font-size="12" text-anchor="middle" font-weight="700">3</text>
#             <text x="45" y="23" fill="white" font-size="12" font-weight="600">Crack Growth</text>
#             <text x="15" y="55" fill="#334155" font-size="10">da/dN = C · ΔK^m</text>
#             <text x="15" y="72" fill="#94a3b8" font-size="9">Two-stage Paris Law</text>
#             <text x="15" y="88" fill="{CYAN}" font-size="8">Zoom in for stages -></text>
#         </g>'''
#     else:
#         return f'''
#         <g class="zoom-2" transform="translate(830, 270)">
#             <rect width="380" height="180" rx="10" fill="white" stroke="{AMBER}" stroke-width="2"/>
#             <rect width="380" height="35" rx="10" fill="{AMBER}"/>
#             <circle cx="22" cy="17" r="12" fill="white"/>
#             <text x="22" y="22" fill="{AMBER}" font-size="12" text-anchor="middle" font-weight="700">3</text>
#             <text x="45" y="23" fill="white" font-size="12" font-weight="600">Crack Growth (Paris Law)</text>
            
#             <text x="15" y="55" fill="#334155" font-size="12" font-weight="500">da/dN = C · ΔK^m</text>
#             <text x="15" y="72" fill="#94a3b8" font-size="9">Two-stage law from BS7910 Table 8.1</text>
            
#             <!-- Stage boxes -->
#             <g transform="translate(15, 85)">
#                 <rect width="170" height="50" rx="6" fill="{AMBER}15" stroke="{AMBER}"/>
#                 <text x="85" y="18" fill="{AMBER}" font-size="10" text-anchor="middle" font-weight="600">Stage 1: ΔK &lt; ΔKtr</text>
#                 <text x="85" y="35" fill="#334155" font-size="10" text-anchor="middle">m₁ = {m1:.2f}</text>
#                 <text x="85" y="46" fill="#64748b" font-size="8" text-anchor="middle">Steeper slope</text>
#             </g>
#             <g transform="translate(195, 85)">
#                 <rect width="170" height="50" rx="6" fill="{ORANGE}20" stroke="{ORANGE}"/>
#                 <text x="85" y="18" fill="{ORANGE}" font-size="10" text-anchor="middle" font-weight="600">Stage 2: ΔK ≥ ΔKtr</text>
#                 <text x="85" y="35" fill="#334155" font-size="10" text-anchor="middle">m₂ = {m2:.2f}</text>
#                 <text x="85" y="46" fill="#64748b" font-size="8" text-anchor="middle">Shallower slope</text>
#             </g>
            
#             <!-- Output -->
#             <rect x="15" y="145" width="350" height="25" rx="4" fill="#f8fafc"/>
#             <text x="25" y="162" fill="#334155" font-size="9">Δa = (da/dN) × N_cycles -> a_new = a + Δa | ! K in MPa√mm</text>
#         </g>'''


# def decision_diamond(zoom_level: int = 1) -> str:
#     """Generate the decision diamond for FAD check."""
#     if zoom_level == 1:
#         return f'''
#         <g class="zoom-1 zoom-1-only" transform="translate(720, 130)">
#             <polygon points="0,-40 55,0 0,40 -55,0" fill="#fef3c7" stroke="{AMBER}" stroke-width="2"/>
#             <text y="-8" fill="#92400e" font-size="11" text-anchor="middle" font-weight="700">Safe?</text>
#             <text y="8" fill="#92400e" font-size="9" text-anchor="middle">Kr ≤ f(Lr)</text>
#         </g>'''
#     else:
#         return f'''
#         <g class="zoom-2" transform="translate(950, 155)">
#             <polygon points="0,-45 60,0 0,45 -60,0" fill="#fef3c7" stroke="{AMBER}" stroke-width="2"/>
#             <text y="-10" fill="#92400e" font-size="12" text-anchor="middle" font-weight="700">Safe?</text>
#             <text y="8" fill="#92400e" font-size="10" text-anchor="middle">Kr ≤ f(Lr)</text>
            
#             <!-- YES arrow -->
#             <line x1="0" y1="45" x2="0" y2="100" stroke="{GREEN}" stroke-width="2" marker-end="url(#arrG)"/>
#             <text x="15" y="75" fill="{GREEN}" font-size="11" font-weight="700">YES</text>
            
#             <!-- NO arrow -->
#             <line x1="60" y1="0" x2="140" y2="0" stroke="{RED}" stroke-width="2" marker-end="url(#arrR)"/>
#             <text x="100" y="-10" fill="{RED}" font-size="11" font-weight="700">NO</text>
            
#             <!-- EXIT box -->
#             <rect x="150" y="-25" width="80" height="50" rx="8" fill="{RED}"/>
#             <text x="190" y="5" fill="white" font-size="14" text-anchor="middle" font-weight="700">EXIT</text>
#         </g>'''


# def update_block(zoom_level: int = 1) -> str:
#     """Generate the crack update block."""
#     if zoom_level == 1:
#         return f'''
#         <g class="zoom-1 zoom-1-only" transform="translate(420, 280)">
#             <rect width="120" height="60" rx="8" fill="white" stroke="#cbd5e1" stroke-width="1.5"/>
#             <text x="60" y="22" fill="#64748b" font-size="11" text-anchor="middle" font-weight="600">Update</text>
#             <text x="60" y="40" fill="{AMBER}" font-size="10" text-anchor="middle" font-family="monospace">a += Δa</text>
#             <text x="60" y="54" fill="{AMBER}" font-size="10" text-anchor="middle" font-family="monospace">c += Δc</text>
#         </g>'''
#     else:
#         return f'''
#         <g class="zoom-2" transform="translate(600, 330)">
#             <rect width="140" height="70" rx="8" fill="white" stroke="#cbd5e1" stroke-width="1.5"/>
#             <text x="70" y="22" fill="#64748b" font-size="11" text-anchor="middle" font-weight="600">Update Crack</text>
#             <text x="70" y="42" fill="{AMBER}" font-size="11" text-anchor="middle" font-family="monospace">a_new = a + Δa</text>
#             <text x="70" y="58" fill="{AMBER}" font-size="11" text-anchor="middle" font-family="monospace">c_new = c + Δc</text>
#         </g>'''


# def check_limits_block(zoom_level: int = 1) -> str:
#     """Generate the limits check block."""
#     if zoom_level == 1:
#         return f'''
#         <g class="zoom-1 zoom-1-only" transform="translate(200, 275)">
#             <rect width="140" height="70" rx="8" fill="white" stroke="{RED}" stroke-width="1.5"/>
#             <text x="70" y="22" fill="{RED}" font-size="11" text-anchor="middle" font-weight="600">Check Limits</text>
#             <text x="70" y="42" fill="#64748b" font-size="9" text-anchor="middle">a ≥ B? (through wall)</text>
#             <text x="70" y="58" fill="#64748b" font-size="9" text-anchor="middle">a/c > 1? year > 60?</text>
#         </g>'''
#     else:
#         return f'''
#         <g class="zoom-2" transform="translate(320, 320)">
#             <rect width="190" height="100" rx="8" fill="white" stroke="{RED}" stroke-width="1.5"/>
#             <text x="95" y="22" fill="{RED}" font-size="11" text-anchor="middle" font-weight="600">Check Termination</text>
#             <text x="20" y="45" fill="#64748b" font-size="10">• a ≥ B (through wall)</text>
#             <text x="20" y="62" fill="#64748b" font-size="10">• a/c > 1.0 (invalid geometry)</text>
#             <text x="20" y="79" fill="#64748b" font-size="10">• year > 60</text>
#             <text x="20" y="96" fill="{RED}" font-size="9">Any true -> EXIT</text>
#         </g>'''


# def loop_arrows(zoom_level: int = 1) -> str:
#     """Generate connecting arrows for the main loop."""
#     if zoom_level == 1:
#         return f'''
#         <!-- Arrows for zoom level 1 -->
#         <g class="zoom-1 zoom-1-only">
#             <!-- K -> FAD -->
#             <line x1="330" y1="130" x2="400" y2="130" stroke="{PURPLE}" stroke-width="2" marker-end="url(#arr)"/>
#             <text x="365" y="120" fill="{PURPLE}" font-size="11" font-weight="600">K</text>
            
#             <!-- FAD -> Decision -->
#             <line x1="590" y1="130" x2="660" y2="130" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arr)"/>
            
#             <!-- Decision YES/NO -->
#             <line x1="720" y1="170" x2="720" y2="250" stroke="{GREEN}" stroke-width="2" marker-end="url(#arrG)"/>
#             <text x="735" y="210" fill="{GREEN}" font-size="11" font-weight="700">YES</text>
            
#             <line x1="775" y1="130" x2="870" y2="130" stroke="{RED}" stroke-width="2" marker-end="url(#arrR)"/>
#             <text x="820" y="120" fill="{RED}" font-size="11" font-weight="700">NO</text>
            
#             <!-- EXIT box -->
#             <rect x="880" y="105" width="80" height="50" rx="8" fill="{RED}"/>
#             <text x="920" y="135" fill="white" font-size="14" text-anchor="middle" font-weight="700">EXIT</text>
            
#             <!-- Growth -> Update -->
#             <line x1="620" y1="310" x2="550" y2="310" stroke="{AMBER}" stroke-width="2" marker-end="url(#arr)"/>
#             <text x="580" y="300" fill="{AMBER}" font-size="10" font-weight="600">Δa</text>
            
#             <!-- Update -> Check -->
#             <line x1="420" y1="310" x2="350" y2="310" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arr)"/>
            
#             <!-- Loop back -->
#             <path d="M 200 310 L 80 310 L 80 170" fill="none" stroke="{GREEN}" stroke-width="2" marker-end="url(#arrG)"/>
#             <text x="100" y="300" fill="{GREEN}" font-size="10" font-weight="600">Continue</text>
#         </g>'''
#     else:
#         return f'''
#         <!-- Arrows for zoom level 2 -->
#         <g class="zoom-2">
#             <!-- K -> FAD -->
#             <line x1="470" y1="155" x2="530" y2="155" stroke="{PURPLE}" stroke-width="2" marker-end="url(#arr)"/>
#             <text x="500" y="145" fill="{PURPLE}" font-size="11" font-weight="600">K</text>
            
#             <!-- Growth -> Update -->
#             <line x1="830" y1="360" x2="750" y2="360" stroke="{AMBER}" stroke-width="2" marker-end="url(#arr)"/>
#             <text x="790" y="350" fill="{AMBER}" font-size="10" font-weight="600">Δa</text>
            
#             <!-- Update -> Check -->
#             <line x1="600" y1="365" x2="520" y2="365" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arr)"/>
            
#             <!-- Loop back -->
#             <path d="M 320 370 L 100 370 L 100 200" fill="none" stroke="{GREEN}" stroke-width="2" marker-end="url(#arrG)"/>
#             <text x="140" y="360" fill="{GREEN}" font-size="10" font-weight="600">Continue to next bin/year</text>
#         </g>'''


# def main_loop_section(data: Dict[str, Any]) -> str:
#     """
#     Generate the complete MAIN LOOP section.
    
#     Args:
#         data: Dictionary with calculation data
#     """
#     init_a = data.get('init_a', 0.5)
#     final_kr = data.get('final_kr')
#     final_lr = data.get('final_lr')
#     life_color = data.get('life_color', GRAY)
#     paris = data.get('paris', {'m1': 4.30, 'm2': 3.00})
    
#     return f'''
#     <!-- Arrow to Loop -->
#     <g class="zoom-1">
#         <line x1="750" y1="560" x2="750" y2="610" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arr)"/>
#     </g>
    
#     <!-- ========================================================================== -->
#     <!-- MAIN LOOP -->
#     <!-- ========================================================================== -->
#     <g transform="translate(50, 620)">
#         <!-- Loop container -->
#         <rect class="zoom-1" width="1360" height="450" rx="12" fill="white" stroke="{PURPLE}" stroke-width="2" filter="url(#sh)"/>
#         <rect class="zoom-1" width="1360" height="50" rx="12" fill="{PURPLE}"/>
#         <text class="zoom-1" x="25" y="32" fill="white" font-size="15" font-weight="700">🔄 MAIN LOOP</text>
#         <text class="zoom-1" x="160" y="32" fill="#c4b5fd" font-size="12">for year = 0 -> 60:  for each (Δσ, N) in histogram:</text>
        
#         <!-- START -->
#         <g class="zoom-1" transform="translate(50, 130)">
#             <circle r="40" fill="#f8fafc" stroke="#cbd5e1" stroke-width="2"/>
#             <text y="-5" fill="#64748b" font-size="12" text-anchor="middle" font-weight="600">START</text>
#             <text y="12" fill="#94a3b8" font-size="10" text-anchor="middle">a={init_a:.2f}</text>
#         </g>
        
#         <line class="zoom-1" x1="90" y1="130" x2="140" y2="130" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arr)"/>
        
#         <!-- Step blocks -->
#         {k_calculation_block(zoom_level=1)}
#         {k_calculation_block(zoom_level=2)}
        
#         {fad_check_block(final_kr, final_lr, life_color, zoom_level=1)}
#         {fad_check_block(final_kr, final_lr, life_color, zoom_level=2)}
        
#         {decision_diamond(zoom_level=1)}
#         {decision_diamond(zoom_level=2)}
        
#         {crack_growth_block(paris, zoom_level=1)}
#         {crack_growth_block(paris, zoom_level=2)}
        
#         {update_block(zoom_level=1)}
#         {update_block(zoom_level=2)}
        
#         {check_limits_block(zoom_level=1)}
#         {check_limits_block(zoom_level=2)}
        
#         {loop_arrows(zoom_level=1)}
#         {loop_arrows(zoom_level=2)}
#     </g>
#     '''



"""
Main Loop Section for Calculation Pipeline Flowchart.

Three calculation steps in the fatigue crack growth loop:
1. K Calculation - Stress intensity factor with all correction factors
2. FAD Check - Failure Assessment Diagram evaluation
3. Crack Growth - Paris law crack extension

Each step has:
- Zoom level 1: Simplified block with key equation
- Zoom level 2+: Expanded detail with all sub-components
"""

from typing import Dict, Any, Optional
from .styles import BLUE, PURPLE, CYAN, AMBER, GREEN, RED, GRAY, ORANGE
from .svg_utils import step_header, factor_box
from .layout import SECTION_MAIN_LOOP_Y, LOOP_HEADER_Y, LOOP_CONTENT_Y


def k_calculation_block(zoom_level: int = 1, x: int = 150, y: int = 80) -> str:
    """
    Generate the K Calculation block (Step 1).
    
    Args:
        zoom_level: 1 for simple, 2 for expanded
        x, y: Position offset within loop container
    """
    if zoom_level == 1:
        return f'''
        <g class="zoom-1 zoom-1-only" transform="translate({x}, {y})">
            <rect width="180" height="100" rx="10" fill="white" stroke="{PURPLE}" stroke-width="2"/>
            <rect width="180" height="35" rx="10" fill="{PURPLE}"/>
            <circle cx="22" cy="17" r="12" fill="white"/>
            <text x="22" y="22" fill="{PURPLE}" font-size="12" text-anchor="middle" font-weight="700">1</text>
            <text x="45" y="23" fill="white" font-size="12" font-weight="600">K Calculation</text>
            <text x="15" y="60" fill="#334155" font-size="10">K = M·fw·kt·Mk·Mm·σ·√πa</text>
            <text x="15" y="80" fill="{BLUE}" font-size="9">Zoom in for factors -></text>
        </g>'''
    else:
        return f'''
        <g class="zoom-2" transform="translate({x}, {y - 15})">
            <rect width="320" height="180" rx="10" fill="white" stroke="{PURPLE}" stroke-width="2"/>
            <rect width="320" height="35" rx="10" fill="{PURPLE}"/>
            <circle cx="22" cy="17" r="12" fill="white"/>
            <text x="22" y="22" fill="{PURPLE}" font-size="12" text-anchor="middle" font-weight="700">1</text>
            <text x="45" y="23" fill="white" font-size="12" font-weight="600">Stress Intensity Factor K</text>
            
            <text x="15" y="55" fill="#334155" font-size="11" font-weight="500">K = M · fw · kt · Mk · km · Mm · Pm · √(πa)</text>
            
            <!-- Factor boxes -->
            <g transform="translate(15, 70)">
                <rect width="45" height="35" rx="4" fill="{PURPLE}15" stroke="{PURPLE}"/>
                <text x="22" y="15" fill="{PURPLE}" font-size="10" text-anchor="middle" font-weight="600">Mm</text>
                <text x="22" y="28" fill="#64748b" font-size="7" text-anchor="middle">geometry</text>
            </g>
            <g transform="translate(65, 70)">
                <rect width="45" height="35" rx="4" fill="{PURPLE}15" stroke="{PURPLE}"/>
                <text x="22" y="15" fill="{PURPLE}" font-size="10" text-anchor="middle" font-weight="600">Mk</text>
                <text x="22" y="28" fill="#64748b" font-size="7" text-anchor="middle">weld toe</text>
            </g>
            <g transform="translate(115, 70)">
                <rect width="45" height="35" rx="4" fill="{BLUE}15" stroke="{BLUE}"/>
                <text x="22" y="15" fill="{BLUE}" font-size="10" text-anchor="middle" font-weight="600">fw</text>
                <text x="22" y="28" fill="#64748b" font-size="7" text-anchor="middle">width</text>
            </g>
            <g transform="translate(165, 70)">
                <rect width="45" height="35" rx="4" fill="{BLUE}15" stroke="{BLUE}"/>
                <text x="22" y="15" fill="{BLUE}" font-size="10" text-anchor="middle" font-weight="600">M</text>
                <text x="22" y="28" fill="#64748b" font-size="7" text-anchor="middle">bulging</text>
            </g>
            <g transform="translate(215, 70)">
                <rect width="45" height="35" rx="4" fill="{AMBER}15" stroke="{AMBER}"/>
                <text x="22" y="15" fill="{AMBER}" font-size="10" text-anchor="middle" font-weight="600">kt</text>
                <text x="22" y="28" fill="#64748b" font-size="7" text-anchor="middle">SCF</text>
            </g>
            <g transform="translate(265, 70)">
                <rect width="45" height="35" rx="4" fill="#64748b15" stroke="#94a3b8"/>
                <text x="22" y="15" fill="#64748b" font-size="10" text-anchor="middle" font-weight="600">km</text>
                <text x="22" y="28" fill="#94a3b8" font-size="7" text-anchor="middle">=1.1</text>
            </g>
            
            <text x="15" y="130" fill="#94a3b8" font-size="9">Annex M: geometry factors | Annex P: parametric solutions</text>
            
            <!-- Outputs -->
            <rect x="15" y="145" width="140" height="25" rx="4" fill="{GREEN}10" stroke="{GREEN}"/>
            <text x="85" y="162" fill="{GREEN}" font-size="9" text-anchor="middle">-> K to FAD (static)</text>
            <rect x="165" y="145" width="140" height="25" rx="4" fill="{AMBER}10" stroke="{AMBER}"/>
            <text x="235" y="162" fill="{AMBER}" font-size="9" text-anchor="middle">-> ΔK to Growth</text>
        </g>'''


def fad_check_block(final_kr: Optional[float] = None, final_lr: Optional[float] = None,
                    life_color: str = GRAY, zoom_level: int = 1) -> str:
    """
    Generate the FAD Check block (Step 2).
    
    Args:
        final_kr, final_lr: Final assessment point coordinates
        life_color: Color for the result point
        zoom_level: 1 for simple, 2 for expanded
    """
    kr_str = f'{final_kr:.3f}' if final_kr else '--'
    lr_str = f'{final_lr:.3f}' if final_lr else '--'
    
    # Calculate point position on mini FAD (scaled)
    if final_kr and final_lr:
        point_x = 15 + min(final_lr / 1.2, 1) * 105
        point_y = 80 - min(final_kr, 1) * 60
        point_svg = f'<circle cx="{point_x}" cy="{point_y}" r="4" fill="{life_color}"/>'
    else:
        point_svg = ''
    
    if zoom_level == 1:
        return f'''
        <g class="zoom-1 zoom-1-only" transform="translate(410, 80)">
            <rect width="180" height="100" rx="10" fill="white" stroke="{GREEN}" stroke-width="2"/>
            <rect width="180" height="35" rx="10" fill="{GREEN}"/>
            <circle cx="22" cy="17" r="12" fill="white"/>
            <text x="22" y="22" fill="{GREEN}" font-size="12" text-anchor="middle" font-weight="700">2</text>
            <text x="45" y="23" fill="white" font-size="12" font-weight="600">FAD Check</text>
            <text x="15" y="55" fill="#334155" font-size="10">Kr = K/Kmat</text>
            <text x="15" y="70" fill="#334155" font-size="10">Lr = σref/σy</text>
            <text x="15" y="88" fill="{AMBER}" font-size="8">! Static loads</text>
        </g>'''
    else:
        return f'''
        <g class="zoom-2" transform="translate(540, 65)">
            <rect width="380" height="220" rx="10" fill="white" stroke="{GREEN}" stroke-width="2"/>
            <rect width="380" height="35" rx="10" fill="{GREEN}"/>
            <circle cx="22" cy="17" r="12" fill="white"/>
            <text x="22" y="22" fill="{GREEN}" font-size="12" text-anchor="middle" font-weight="700">2</text>
            <text x="45" y="23" fill="white" font-size="12" font-weight="600">Failure Assessment Diagram</text>
            
            <!-- Warning -->
            <rect x="15" y="45" width="350" height="25" rx="4" fill="#fef3c7" stroke="{AMBER}"/>
            <text x="25" y="62" fill="#92400e" font-size="9">! Uses STATIC loads: Pm0 = 0.8×σy (not fatigue Pm)</text>
            
            <!-- Kr box -->
            <g transform="translate(15, 80)">
                <rect width="100" height="55" rx="6" fill="{PURPLE}10" stroke="{PURPLE}"/>
                <text x="50" y="20" fill="{PURPLE}" font-size="11" text-anchor="middle" font-weight="600">Kr</text>
                <text x="50" y="35" fill="#334155" font-size="9" text-anchor="middle">= K / Kmat</text>
                <text x="50" y="48" fill="{PURPLE}" font-size="10" text-anchor="middle" font-weight="600">{kr_str}</text>
            </g>
            
            <!-- Lr box -->
            <g transform="translate(125, 80)">
                <rect width="100" height="55" rx="6" fill="{GREEN}10" stroke="{GREEN}"/>
                <text x="50" y="20" fill="{GREEN}" font-size="11" text-anchor="middle" font-weight="600">Lr</text>
                <text x="50" y="35" fill="#334155" font-size="9" text-anchor="middle">= σref / σy</text>
                <text x="50" y="48" fill="{GREEN}" font-size="10" text-anchor="middle" font-weight="600">{lr_str}</text>
            </g>
            
            <!-- Mini FAD curve -->
            <g transform="translate(235, 80)">
                <rect width="130" height="90" rx="4" fill="#f8fafc" stroke="#e2e8f0"/>
                <path d="M15 80 Q40 20 70 35 Q100 55 115 80" fill="{GREEN}10" stroke="{GREEN}" stroke-width="1.5"/>
                <line x1="15" y1="80" x2="120" y2="80" stroke="#cbd5e1"/>
                <line x1="15" y1="80" x2="15" y2="15" stroke="#cbd5e1"/>
                <text x="70" y="75" fill="{GREEN}" font-size="8" text-anchor="middle">SAFE</text>
                {point_svg}
            </g>
            
            <!-- Decision -->
            <rect x="15" y="145" width="350" height="30" rx="4" fill="#f8fafc"/>
            <text x="30" y="165" fill="#334155" font-size="10">Check: Kr ≤ f(Lr)?  where f(Lr) = (1+0.5Lr²)^(-0.5) × [0.3+0.7exp(-μLr⁶)]</text>
            
            <g transform="translate(15, 185)">
                <rect width="80" height="25" rx="4" fill="{GREEN}20" stroke="{GREEN}"/>
                <text x="40" y="17" fill="{GREEN}" font-size="9" text-anchor="middle" font-weight="600">OK SAFE</text>
            </g>
            <text x="105" y="202" fill="#64748b" font-size="10">-> Continue</text>
            
            <g transform="translate(200, 185)">
                <rect width="80" height="25" rx="4" fill="{RED}20" stroke="{RED}"/>
                <text x="40" y="17" fill="{RED}" font-size="9" text-anchor="middle" font-weight="600">X FAIL</text>
            </g>
            <text x="290" y="202" fill="#64748b" font-size="10">-> EXIT</text>
        </g>'''


def crack_growth_block(paris: Dict[str, Any], zoom_level: int = 1) -> str:
    """
    Generate the Crack Growth block (Step 3).
    
    Args:
        paris: Paris law parameters
        zoom_level: 1 for simple, 2 for expanded
    """
    m1 = paris.get('m1', 4.30)
    m2 = paris.get('m2', 3.00)
    
    if zoom_level == 1:
        return f'''
        <g class="zoom-1 zoom-1-only" transform="translate(620, 260)">
            <rect width="200" height="100" rx="10" fill="white" stroke="{AMBER}" stroke-width="2"/>
            <rect width="200" height="35" rx="10" fill="{AMBER}"/>
            <circle cx="22" cy="17" r="12" fill="white"/>
            <text x="22" y="22" fill="{AMBER}" font-size="12" text-anchor="middle" font-weight="700">3</text>
            <text x="45" y="23" fill="white" font-size="12" font-weight="600">Crack Growth</text>
            <text x="15" y="55" fill="#334155" font-size="10">da/dN = C · ΔK^m</text>
            <text x="15" y="72" fill="#94a3b8" font-size="9">Two-stage Paris Law</text>
            <text x="15" y="88" fill="{CYAN}" font-size="8">Zoom in for stages -></text>
        </g>'''
    else:
        return f'''
        <g class="zoom-2" transform="translate(830, 270)">
            <rect width="380" height="180" rx="10" fill="white" stroke="{AMBER}" stroke-width="2"/>
            <rect width="380" height="35" rx="10" fill="{AMBER}"/>
            <circle cx="22" cy="17" r="12" fill="white"/>
            <text x="22" y="22" fill="{AMBER}" font-size="12" text-anchor="middle" font-weight="700">3</text>
            <text x="45" y="23" fill="white" font-size="12" font-weight="600">Crack Growth (Paris Law)</text>
            
            <text x="15" y="55" fill="#334155" font-size="12" font-weight="500">da/dN = C · ΔK^m</text>
            <text x="15" y="72" fill="#94a3b8" font-size="9">Two-stage law from BS7910 Table 8.1</text>
            
            <!-- Stage boxes -->
            <g transform="translate(15, 85)">
                <rect width="170" height="50" rx="6" fill="{AMBER}15" stroke="{AMBER}"/>
                <text x="85" y="18" fill="{AMBER}" font-size="10" text-anchor="middle" font-weight="600">Stage 1: ΔK &lt; ΔKtr</text>
                <text x="85" y="35" fill="#334155" font-size="10" text-anchor="middle">m₁ = {m1:.2f}</text>
                <text x="85" y="46" fill="#64748b" font-size="8" text-anchor="middle">Steeper slope</text>
            </g>
            <g transform="translate(195, 85)">
                <rect width="170" height="50" rx="6" fill="{ORANGE}20" stroke="{ORANGE}"/>
                <text x="85" y="18" fill="{ORANGE}" font-size="10" text-anchor="middle" font-weight="600">Stage 2: ΔK ≥ ΔKtr</text>
                <text x="85" y="35" fill="#334155" font-size="10" text-anchor="middle">m₂ = {m2:.2f}</text>
                <text x="85" y="46" fill="#64748b" font-size="8" text-anchor="middle">Shallower slope</text>
            </g>
            
            <!-- Output -->
            <rect x="15" y="145" width="350" height="25" rx="4" fill="#f8fafc"/>
            <text x="25" y="162" fill="#334155" font-size="9">Δa = (da/dN) × N_cycles -> a_new = a + Δa | ! K in MPa√mm</text>
        </g>'''


def decision_diamond(zoom_level: int = 1) -> str:
    """Generate the decision diamond for FAD check."""
    if zoom_level == 1:
        return f'''
        <g class="zoom-1 zoom-1-only" transform="translate(720, 130)">
            <polygon points="0,-40 55,0 0,40 -55,0" fill="#fef3c7" stroke="{AMBER}" stroke-width="2"/>
            <text y="-8" fill="#92400e" font-size="11" text-anchor="middle" font-weight="700">Safe?</text>
            <text y="8" fill="#92400e" font-size="9" text-anchor="middle">Kr ≤ f(Lr)</text>
        </g>'''
    else:
        return f'''
        <g class="zoom-2" transform="translate(950, 155)">
            <polygon points="0,-45 60,0 0,45 -60,0" fill="#fef3c7" stroke="{AMBER}" stroke-width="2"/>
            <text y="-10" fill="#92400e" font-size="12" text-anchor="middle" font-weight="700">Safe?</text>
            <text y="8" fill="#92400e" font-size="10" text-anchor="middle">Kr ≤ f(Lr)</text>
            
            <!-- YES arrow -->
            <line x1="0" y1="45" x2="0" y2="100" stroke="{GREEN}" stroke-width="2" marker-end="url(#arrG)"/>
            <text x="15" y="75" fill="{GREEN}" font-size="11" font-weight="700">YES</text>
            
            <!-- NO arrow -->
            <line x1="60" y1="0" x2="140" y2="0" stroke="{RED}" stroke-width="2" marker-end="url(#arrR)"/>
            <text x="100" y="-10" fill="{RED}" font-size="11" font-weight="700">NO</text>
            
            <!-- EXIT box -->
            <rect x="150" y="-25" width="80" height="50" rx="8" fill="{RED}"/>
            <text x="190" y="5" fill="white" font-size="14" text-anchor="middle" font-weight="700">EXIT</text>
        </g>'''


def update_block(zoom_level: int = 1) -> str:
    """Generate the crack update block."""
    if zoom_level == 1:
        return f'''
        <g class="zoom-1 zoom-1-only" transform="translate(420, 280)">
            <rect width="120" height="60" rx="8" fill="white" stroke="#cbd5e1" stroke-width="1.5"/>
            <text x="60" y="22" fill="#64748b" font-size="11" text-anchor="middle" font-weight="600">Update</text>
            <text x="60" y="40" fill="{AMBER}" font-size="10" text-anchor="middle" font-family="monospace">a += Δa</text>
            <text x="60" y="54" fill="{AMBER}" font-size="10" text-anchor="middle" font-family="monospace">c += Δc</text>
        </g>'''
    else:
        return f'''
        <g class="zoom-2" transform="translate(600, 330)">
            <rect width="140" height="70" rx="8" fill="white" stroke="#cbd5e1" stroke-width="1.5"/>
            <text x="70" y="22" fill="#64748b" font-size="11" text-anchor="middle" font-weight="600">Update Crack</text>
            <text x="70" y="42" fill="{AMBER}" font-size="11" text-anchor="middle" font-family="monospace">a_new = a + Δa</text>
            <text x="70" y="58" fill="{AMBER}" font-size="11" text-anchor="middle" font-family="monospace">c_new = c + Δc</text>
        </g>'''


def check_limits_block(zoom_level: int = 1) -> str:
    """Generate the limits check block."""
    if zoom_level == 1:
        return f'''
        <g class="zoom-1 zoom-1-only" transform="translate(200, 275)">
            <rect width="140" height="70" rx="8" fill="white" stroke="{RED}" stroke-width="1.5"/>
            <text x="70" y="22" fill="{RED}" font-size="11" text-anchor="middle" font-weight="600">Check Limits</text>
            <text x="70" y="42" fill="#64748b" font-size="9" text-anchor="middle">a ≥ B? (through wall)</text>
            <text x="70" y="58" fill="#64748b" font-size="9" text-anchor="middle">a/c > 1? year > 60?</text>
        </g>'''
    else:
        return f'''
        <g class="zoom-2" transform="translate(320, 320)">
            <rect width="190" height="100" rx="8" fill="white" stroke="{RED}" stroke-width="1.5"/>
            <text x="95" y="22" fill="{RED}" font-size="11" text-anchor="middle" font-weight="600">Check Termination</text>
            <text x="20" y="45" fill="#64748b" font-size="10">• a ≥ B (through wall)</text>
            <text x="20" y="62" fill="#64748b" font-size="10">• a/c > 1.0 (invalid geometry)</text>
            <text x="20" y="79" fill="#64748b" font-size="10">• year > 60</text>
            <text x="20" y="96" fill="{RED}" font-size="9">Any true -> EXIT</text>
        </g>'''


def loop_arrows(zoom_level: int = 1) -> str:
    """Generate connecting arrows for the main loop."""
    if zoom_level == 1:
        return f'''
        <!-- Arrows for zoom level 1 -->
        <g class="zoom-1 zoom-1-only">
            <!-- K -> FAD -->
            <line x1="330" y1="130" x2="400" y2="130" stroke="{PURPLE}" stroke-width="2" marker-end="url(#arr)"/>
            <text x="365" y="120" fill="{PURPLE}" font-size="11" font-weight="600">K</text>
            
            <!-- FAD -> Decision -->
            <line x1="590" y1="130" x2="660" y2="130" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arr)"/>
            
            <!-- Decision YES/NO -->
            <line x1="720" y1="170" x2="720" y2="250" stroke="{GREEN}" stroke-width="2" marker-end="url(#arrG)"/>
            <text x="735" y="210" fill="{GREEN}" font-size="11" font-weight="700">YES</text>
            
            <line x1="775" y1="130" x2="870" y2="130" stroke="{RED}" stroke-width="2" marker-end="url(#arrR)"/>
            <text x="820" y="120" fill="{RED}" font-size="11" font-weight="700">NO</text>
            
            <!-- EXIT box -->
            <rect x="880" y="105" width="80" height="50" rx="8" fill="{RED}"/>
            <text x="920" y="135" fill="white" font-size="14" text-anchor="middle" font-weight="700">EXIT</text>
            
            <!-- Growth -> Update -->
            <line x1="620" y1="310" x2="550" y2="310" stroke="{AMBER}" stroke-width="2" marker-end="url(#arr)"/>
            <text x="580" y="300" fill="{AMBER}" font-size="10" font-weight="600">Δa</text>
            
            <!-- Update -> Check -->
            <line x1="420" y1="310" x2="350" y2="310" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arr)"/>
            
            <!-- Loop back -->
            <path d="M 200 310 L 80 310 L 80 170" fill="none" stroke="{GREEN}" stroke-width="2" marker-end="url(#arrG)"/>
            <text x="100" y="300" fill="{GREEN}" font-size="10" font-weight="600">Continue</text>
        </g>'''
    else:
        return f'''
        <!-- Arrows for zoom level 2 -->
        <g class="zoom-2">
            <!-- K -> FAD -->
            <line x1="470" y1="155" x2="530" y2="155" stroke="{PURPLE}" stroke-width="2" marker-end="url(#arr)"/>
            <text x="500" y="145" fill="{PURPLE}" font-size="11" font-weight="600">K</text>
            
            <!-- Growth -> Update -->
            <line x1="830" y1="360" x2="750" y2="360" stroke="{AMBER}" stroke-width="2" marker-end="url(#arr)"/>
            <text x="790" y="350" fill="{AMBER}" font-size="10" font-weight="600">Δa</text>
            
            <!-- Update -> Check -->
            <line x1="600" y1="365" x2="520" y2="365" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arr)"/>
            
            <!-- Loop back -->
            <path d="M 320 370 L 100 370 L 100 200" fill="none" stroke="{GREEN}" stroke-width="2" marker-end="url(#arrG)"/>
            <text x="140" y="360" fill="{GREEN}" font-size="10" font-weight="600">Continue to next bin/year</text>
        </g>'''


def main_loop_section(data: Dict[str, Any]) -> str:
    """
    Generate the complete MAIN LOOP section.
    
    Args:
        data: Dictionary with calculation data
    """
    init_a = data.get('init_a', 0.5)
    final_kr = data.get('final_kr')
    final_lr = data.get('final_lr')
    life_color = data.get('life_color', GRAY)
    paris = data.get('paris', {'m1': 4.30, 'm2': 3.00})
    
    return f'''
    <!-- ========================================================================== -->
    <!-- MAIN LOOP - positioned at y={SECTION_MAIN_LOOP_Y} -->
    <!-- ========================================================================== -->
    <g transform="translate(50, {SECTION_MAIN_LOOP_Y})">
        <!-- Loop container -->
        <rect class="zoom-1" width="1360" height="450" rx="12" fill="white" stroke="{PURPLE}" stroke-width="2" filter="url(#sh)"/>
        <rect class="zoom-1" width="1360" height="50" rx="12" fill="{PURPLE}"/>
        <text class="zoom-1" x="25" y="32" fill="white" font-size="15" font-weight="700">🔄 MAIN LOOP</text>
        <text class="zoom-1" x="160" y="32" fill="#c4b5fd" font-size="12">for year = 0 -> 60:  for each (Δσ, N) in histogram:</text>
        
        <!-- START -->
        <g class="zoom-1" transform="translate(50, 130)">
            <circle r="40" fill="#f8fafc" stroke="#cbd5e1" stroke-width="2"/>
            <text y="-5" fill="#64748b" font-size="12" text-anchor="middle" font-weight="600">START</text>
            <text y="12" fill="#94a3b8" font-size="10" text-anchor="middle">a={init_a:.2f}</text>
        </g>
        
        <line class="zoom-1" x1="90" y1="130" x2="140" y2="130" stroke="#cbd5e1" stroke-width="2" marker-end="url(#arr)"/>
        
        <!-- Step blocks -->
        {k_calculation_block(zoom_level=1)}
        {k_calculation_block(zoom_level=2)}
        
        {fad_check_block(final_kr, final_lr, life_color, zoom_level=1)}
        {fad_check_block(final_kr, final_lr, life_color, zoom_level=2)}
        
        {decision_diamond(zoom_level=1)}
        {decision_diamond(zoom_level=2)}
        
        {crack_growth_block(paris, zoom_level=1)}
        {crack_growth_block(paris, zoom_level=2)}
        
        {update_block(zoom_level=1)}
        {update_block(zoom_level=2)}
        
        {check_limits_block(zoom_level=1)}
        {check_limits_block(zoom_level=2)}
        
        {loop_arrows(zoom_level=1)}
        {loop_arrows(zoom_level=2)}
    </g>
    '''
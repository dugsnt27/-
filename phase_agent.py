from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple


REQUIRED_FIELDS = ("element_composition", "sample_type", "process_info")
ALLOWED_UNITS = {"wt%", "ppm", "mg/kg", "mol%", "atomic%", "oxide wt%"}

# Representative formulas are used for solid-solution/non-stoichiometric phases.
PHASES_100: List[Tuple[str, str, str]] = [
    ("Hematite", "Fe2O3", "iron ore, sinter"),
    ("Magnetite", "Fe3O4", "iron ore, sinter"),
    ("Maghemite", "Fe2O3", "oxidized magnetite"),
    ("Wustite", "FeO", "high-temperature reducing"),
    ("Goethite", "FeO(OH)", "weathered ore"),
    ("Lepidocrocite", "FeO(OH)", "weathered ore"),
    ("Akaganeite", "FeO(OH)Cl", "chloride corrosion"),
    ("Ferrihydrite", "Fe5HO8", "sludge, low crystallinity"),
    ("Siderite", "FeCO3", "carbonate environment"),
    ("Pyrite", "FeS2", "sulfide ore"),
    ("Pyrrhotite", "FeS", "sulfide ore"),
    ("Troilite", "FeS", "reducing sulfide"),
    ("Mackinawite", "FeS", "aqueous reducing"),
    ("Marcasite", "FeS2", "low-temperature sulfide"),
    ("Fayalite", "Fe2SiO4", "slag, sinter"),
    ("Ferrosilite", "FeSiO3", "silicate byproduct"),
    ("Andradite", "Ca3Fe2(SiO4)3", "slag"),
    ("Aegirine", "NaFeSi2O6", "Na-Fe silicate"),
    ("Acmite", "NaFeSi2O6", "Na-Fe silicate"),
    ("Olivine", "Mg2SiO4", "ore, slag"),
    ("Forsterite", "Mg2SiO4", "Mg-rich ore, slag"),
    ("Tephroite", "Mn2SiO4", "Mn-bearing slag"),
    ("Monticellite", "CaMgSiO4", "lime-rich slag"),
    ("Merwinite", "Ca3Mg(SiO4)2", "basic slag"),
    ("Larnite", "Ca2SiO4", "basic slag"),
    ("Belite", "Ca2SiO4", "basic slag"),
    ("Rankinite", "Ca3Si2O7", "slag"),
    ("Wollastonite", "CaSiO3", "silicate"),
    ("Pseudowollastonite", "CaSiO3", "high-temperature silicate"),
    ("Akermanite", "Ca2MgSi2O7", "blast furnace slag"),
    ("Gehlenite", "Ca2Al2SiO7", "blast furnace slag"),
    ("Melilite", "Ca2MgSi2O7", "blast furnace slag"),
    ("Akermanite-rich melilite", "Ca2MgSi2O7", "blast furnace slag"),
    ("Diopside", "CaMgSi2O6", "slag"),
    ("Hedenbergite", "CaFeSi2O6", "Fe-rich slag"),
    ("Augite", "CaMgSi2O6", "complex pyroxene"),
    ("Enstatite", "MgSiO3", "Mg silicate"),
    ("Protoenstatite", "MgSiO3", "high-temperature Mg silicate"),
    ("Brucite", "Mg(OH)2", "hydrated Mg"),
    ("Periclase", "MgO", "refractory, slag"),
    ("Lime", "CaO", "free lime"),
    ("Portlandite", "Ca(OH)2", "hydrated lime"),
    ("Calcite", "CaCO3", "limestone"),
    ("Aragonite", "CaCO3", "CaCO3 polymorph"),
    ("Vaterite", "CaCO3", "metastable CaCO3"),
    ("Dolomite", "CaMg(CO3)2", "dolomitic limestone"),
    ("Magnesite", "MgCO3", "Mg carbonate"),
    ("Siderite-alt", "FeCO3", "Fe carbonate"),
    ("Rhodochrosite", "MnCO3", "Mn carbonate"),
    ("Quartz", "SiO2", "common silicate"),
    ("Cristobalite", "SiO2", "high-temperature silica"),
    ("Tridymite", "SiO2", "high-temperature silica"),
    ("Coesite", "SiO2", "high-pressure silica"),
    ("Corundum", "Al2O3", "alumina refractory"),
    ("Gibbsite", "Al(OH)3", "hydrous alumina"),
    ("Diaspore", "AlO(OH)", "hydrous alumina"),
    ("Boehmite", "AlO(OH)", "hydrous alumina"),
    ("Spinel", "MgAl2O4", "refractory, slag"),
    ("Hercynite", "FeAl2O4", "Fe-Al spinel"),
    ("Magnetoplumbite", "PbFe12O19", "special Pb-Fe oxide"),
    ("Ilmenite", "FeTiO3", "Ti-bearing ore"),
    ("Rutile", "TiO2", "Ti-bearing ore"),
    ("Anatase", "TiO2", "Ti-bearing low-temp"),
    ("Brookite", "TiO2", "Ti polymorph"),
    ("Perovskite", "CaTiO3", "Ti-bearing slag"),
    ("Geikielite", "MgTiO3", "Mg-Ti oxide"),
    ("Chromite", "FeCr2O4", "Cr-bearing feed"),
    ("Magnesiochromite", "MgCr2O4", "Cr refractory"),
    ("Trevorite", "NiFe2O4", "Ni-Fe spinel"),
    ("Nikelite", "NiAs", "special Ni ore"),
    ("Pentlandite", "Fe9S8", "Ni sulfide ore"),
    ("Millerite", "NiS", "Ni sulfide"),
    ("Heazlewoodite", "Ni3S2", "Ni sulfide"),
    ("Violarite", "FeNi2S4", "Ni-Fe sulfide"),
    ("Garnierite", "Ni3Si2O5(OH)4", "Ni laterite representative"),
    ("Lizardite", "Mg3Si2O5(OH)4", "serpentine"),
    ("Antigorite", "Mg3Si2O5(OH)4", "serpentine"),
    ("Chrysotile", "Mg3Si2O5(OH)4", "serpentine"),
    ("Sepiolite", "Mg4Si6O15(OH)2", "clay mineral"),
    ("Talc", "Mg3Si4O10(OH)2", "layered silicate"),
    ("Kaolinite", "Al2Si2O5(OH)4", "clay mineral"),
    ("Illite", "KAl3Si3O12H2", "clay mineral representative"),
    ("Montmorillonite", "NaAl2Si4O12H2", "swelling clay representative"),
    ("Chlorite", "Mg5Al2Si3O18H8", "layered silicate representative"),
    ("Muscovite", "KAl3Si3O12H2", "mica"),
    ("Biotite", "KMg3AlSi3O12H2", "mica representative"),
    ("Albite", "NaAlSi3O8", "feldspar"),
    ("Anorthite", "CaAl2Si2O8", "feldspar"),
    ("Orthoclase", "KAlSi3O8", "feldspar"),
    ("Microcline", "KAlSi3O8", "feldspar"),
    ("Plagioclase", "NaAlSi3O8", "feldspar representative"),
    ("Thenardite", "Na2SO4", "sulfate"),
    ("Mirabilite", "Na2SO4H20", "hydrated sulfate representative"),
    ("Anhydrite", "CaSO4", "sulfate"),
    ("Gypsum", "CaSO4H4O2", "hydrated sulfate representative"),
    ("Bassanite", "CaSO4H1", "semi-hydrate representative"),
    ("Barite", "BaSO4", "sulfate"),
    ("Halite", "NaCl", "chloride"),
    ("Sylvite", "KCl", "chloride"),
    ("Zincite", "ZnO", "EAF dust"),
]

ATOMIC_WEIGHTS = {
    "H": 1.008,
    "C": 12.011,
    "O": 15.999,
    "Na": 22.989769,
    "Mg": 24.305,
    "Al": 26.981538,
    "Si": 28.085,
    "P": 30.973762,
    "S": 32.06,
    "Cl": 35.45,
    "K": 39.0983,
    "Ca": 40.078,
    "Ti": 47.867,
    "Cr": 51.9961,
    "Mn": 54.938044,
    "Fe": 55.845,
    "Ni": 58.6934,
    "Zn": 65.38,
    "As": 74.921595,
    "Ba": 137.327,
    "Pb": 207.2,
}

MAIN_HINTS = {"Fe", "Ca", "Si", "Mg", "Al"}
SECONDARY_HINTS = {"Mn", "Ti", "Cr", "Ni", "Zn", "P", "S", "Na", "K", "Cl", "Ba", "As"}


@dataclass(frozen=True)
class Phase:
    name: str
    formula: str
    context: str


def _parse_formula(formula: str) -> Dict[str, float]:
    """Very small chemical formula parser for representative stoichiometric formulas."""

    token_re = re.compile(r"([A-Z][a-z]?|\(|\)|\d+(?:\.\d+)?)")
    tokens = token_re.findall(formula)
    if not tokens:
        return {}

    def parse_group(i: int) -> Tuple[Dict[str, float], int]:
        out: Dict[str, float] = {}
        while i < len(tokens):
            tk = tokens[i]
            if tk == ")":
                return out, i + 1
            if tk == "(":
                inner, i = parse_group(i + 1)
                mult = 1.0
                if i < len(tokens) and re.fullmatch(r"\d+(?:\.\d+)?", tokens[i]):
                    mult = float(tokens[i])
                    i += 1
                for el, cnt in inner.items():
                    out[el] = out.get(el, 0.0) + cnt * mult
                continue
            if re.fullmatch(r"[A-Z][a-z]?", tk):
                el = tk
                i += 1
                cnt = 1.0
                if i < len(tokens) and re.fullmatch(r"\d+(?:\.\d+)?", tokens[i]):
                    cnt = float(tokens[i])
                    i += 1
                out[el] = out.get(el, 0.0) + cnt
                continue
            i += 1
        return out, i

    parsed, _ = parse_group(0)
    return parsed


def _mass_fractions(formula: str) -> Dict[str, float]:
    atoms = _parse_formula(formula)
    masses: Dict[str, float] = {}
    for el, cnt in atoms.items():
        if el in ATOMIC_WEIGHTS:
            masses[el] = cnt * ATOMIC_WEIGHTS[el]
    total = sum(masses.values())
    if total <= 0:
        return {}
    return {k: v / total for k, v in masses.items()}


def _matrix_rank(mat: Sequence[Sequence[float]], tol: float = 1e-9) -> int:
    # Simple Gaussian-elimination rank (rows x cols)
    a = [list(row) for row in mat]
    if not a:
        return 0
    n_rows = len(a)
    n_cols = len(a[0])
    r = 0
    c = 0
    while r < n_rows and c < n_cols:
        pivot = None
        for i in range(r, n_rows):
            if abs(a[i][c]) > tol:
                pivot = i
                break
        if pivot is None:
            c += 1
            continue
        a[r], a[pivot] = a[pivot], a[r]
        piv = a[r][c]
        for j in range(c, n_cols):
            a[r][j] /= piv
        for i in range(n_rows):
            if i == r:
                continue
            factor = a[i][c]
            if abs(factor) > tol:
                for j in range(c, n_cols):
                    a[i][j] -= factor * a[r][j]
        r += 1
        c += 1
    return r


def _optimize_nonnegative(
    a: Sequence[Sequence[float]],
    b: Sequence[float],
    weights: Sequence[float],
    enforce_sum_100: bool,
    steps: int = 4000,
    lr: float = 0.06,
) -> List[float]:
    cols = len(a[0]) if a else 0
    if cols == 0:
        return []
    x = [100.0 / cols] * cols

    for _ in range(steps):
        residual = [0.0 for _ in b]
        for i in range(len(b)):
            predicted = sum(a[i][j] * x[j] for j in range(cols))
            residual[i] = (predicted - b[i]) * weights[i]

        grad = [0.0] * cols
        for j in range(cols):
            grad[j] = 2.0 * sum(a[i][j] * residual[i] for i in range(len(b)))

        for j in range(cols):
            x[j] = max(0.0, x[j] - lr * grad[j])

        if enforce_sum_100:
            s = sum(x)
            if s > 0:
                scale = 100.0 / s
                x = [v * scale for v in x]

    return x


class MineralPhaseAgent:
    def __init__(self, phase_rows: Optional[Iterable[Tuple[str, str, str]]] = None):
        rows = phase_rows or PHASES_100
        self.phases: List[Phase] = [Phase(*r) for r in rows]

    def validate_input(self, payload: Mapping[str, object]) -> None:
        missing = [k for k in REQUIRED_FIELDS if not payload.get(k)]
        if missing:
            raise ValueError(f"Missing required fields: {', '.join(missing)}")

        unit = str(payload.get("unit", "")).strip()
        if not unit:
            raise ValueError("Unit must be specified before calculation")
        if unit not in ALLOWED_UNITS:
            raise ValueError(f"Unsupported unit: {unit}")

    def classify_elements(
        self,
        composition: Mapping[str, float],
        force_main: Optional[Sequence[str]] = None,
        force_secondary: Optional[Sequence[str]] = None,
    ) -> Dict[str, Dict[str, float]]:
        main = set(force_main or ())
        secondary = set(force_secondary or ())

        for el in composition:
            if el in MAIN_HINTS:
                main.add(el)
            elif el in SECONDARY_HINTS:
                secondary.add(el)

        main_map = {k: composition[k] for k in composition if k in main}
        secondary_map = {k: composition[k] for k in composition if k in secondary and k not in main}
        trace_map = {k: composition[k] for k in composition if k not in main and k not in secondary}

        return {"main": main_map, "secondary": secondary_map, "trace": trace_map}

    def generate_phase_candidates(
        self,
        composition: Mapping[str, float],
        xrd_detected: Sequence[str],
        sample_type: str,
    ) -> Dict[str, List[str]]:
        elements = set(composition.keys())
        xrd = {n.lower() for n in xrd_detected}
        sample_text = sample_type.lower()
        high, medium, low = [], [], []

        for p in self.phases:
            frac = _mass_fractions(p.formula)
            phase_elements = set(frac)
            chem_match = bool(elements & phase_elements)
            in_xrd = p.name.lower() in xrd
            process_match = any(token in p.context.lower() for token in sample_text.split())

            if in_xrd and chem_match:
                high.append(p.name)
            elif chem_match and process_match:
                medium.append(p.name)
            elif chem_match:
                low.append(p.name)

        return {
            "high": sorted(set(high)),
            "possible": sorted(set(medium)),
            "low": sorted(set(low)),
        }

    def select_phases(self, include: Sequence[str], exclude: Sequence[str]) -> List[Phase]:
        ex = {e.lower() for e in exclude}
        inc = {i.lower() for i in include}
        selected = [p for p in self.phases if p.name.lower() in inc and p.name.lower() not in ex]
        return selected

    def check_identifiability(self, selected: Sequence[Phase], elements: Sequence[str]) -> str:
        a = []
        for el in elements:
            row = []
            for p in selected:
                row.append(_mass_fractions(p.formula).get(el, 0.0))
            a.append(row)

        rank = _matrix_rank(a)
        if len(selected) > rank:
            return (
                "현재 데이터만으로는 결정상 함량을 유일하게 결정하기 어려울 수 있습니다. "
                f"(phase={len(selected)}, independent={rank})"
            )
        return "유일해 가능성이 상대적으로 높습니다."

    def quantify(
        self,
        composition: Mapping[str, float],
        selected: Sequence[Phase],
        threshold: float,
        tolerances: Optional[Mapping[str, float]] = None,
        enforce_sum_100: bool = True,
        amorphous_below_threshold: bool = False,
    ) -> Dict[str, object]:
        active = list(selected)
        history = []
        tolerances = tolerances or {}

        while True:
            if not active:
                return {
                    "final": {},
                    "removed": history,
                    "iterations": [],
                    "rmse": None,
                    "max_error": None,
                    "within_tolerance": False,
                }

            elements = list(composition.keys())
            b = [float(composition[e]) for e in elements]
            w = [1.0 / max(tolerances.get(e, 1.0), 1e-6) for e in elements]
            a = [[_mass_fractions(p.formula).get(e, 0.0) for p in active] for e in elements]

            x = _optimize_nonnegative(a, b, w, enforce_sum_100=enforce_sum_100)
            result = {active[i].name: x[i] for i in range(len(active))}
            low = [n for n, v in result.items() if v < threshold]

            iteration_record = {
                "phase_count": len(active),
                "result": result,
                "removed": low,
            }
            history.append(iteration_record)

            if not low:
                break
            active = [p for p in active if p.name not in low]

        final_elements = {}
        max_error = 0.0
        sq = 0.0
        keys = list(composition.keys())
        for e in keys:
            calc = 0.0
            for p, value in result.items():
                phase = next(ph for ph in active if ph.name == p)
                calc += _mass_fractions(phase.formula).get(e, 0.0) * value
            diff = calc - composition[e]
            final_elements[e] = {
                "measured": composition[e],
                "calculated": calc,
                "difference": diff,
            }
            sq += diff * diff
            max_error = max(max_error, abs(diff))

        rmse = math.sqrt(sq / max(len(keys), 1))
        within_tol = all(abs(v["difference"]) <= tolerances.get(k, float("inf")) for k, v in final_elements.items())

        removed_summary = []
        for iter_row in history:
            for n in iter_row["removed"]:
                removed_summary.append(
                    {
                        "phase": n,
                        "reason": f"정량 임계값 {threshold} wt% 미만으로 제거",
                        "classification": "비정질 후보" if amorphous_below_threshold else "미정량 영역",
                    }
                )

        return {
            "final": result,
            "total": sum(result.values()),
            "removed": removed_summary,
            "iterations": history,
            "rmse": rmse,
            "max_error": max_error,
            "within_tolerance": within_tol,
            "element_validation": final_elements,
        }

"""يطابق كل رقم مذكور في الورقتين مع results.json؛ يفشل إن غاب رقم أو اختلف."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
R = json.loads((ROOT / "experiments/results/results.json").read_text())
E3, E2, D = R["E3_localization_repair"], R["E2_emptiness"], R["E3b_fault_density"]
pct = lambda x: f"{100 * x:.1f}%"
EXPECTED = [
    pct(R["E1_routing"]["top1"]["mean"]), pct(R["E1_routing"]["top2"]["mean"]),
    pct(E3["loc_exact"]["mean"]), pct(E3["loc_inset"]["mean"]), pct(E3["flag_precision"]["mean"]),
    pct(E3["blame_precision"]["mean"]), pct(E3["repair_restored"]["mean"]),
    pct(E3["silent_before_noring"]["mean"]), pct(E3["abstain_before_ring"]["mean"]),
    pct(E3["acc_after_ring"]["mean"]), f"{E3['tx_rolled_back']['mean']:.1f}",
    f"{E3['tx_rolled_back']['sd']:.1f}", f"{E3['blame_size']['mean']:,.0f}",
    f"{E3['entities_with_multi_faults']['mean']:.0f}",
    f"{E2['Bn']['kei_1hop']['mean']:.3f}", f"{E2['Bn']['follow_error_1hop']['mean']:.3f}",
    f"{E2['Bn']['robust_1hop']['mean']:.3f}", f"{E2['Bn']['kei_2hop']['mean']:.3f}",
    pct(E2["A"]["ripple_2hop"]["mean"]), pct(E2["A"]["retention"]["mean"]),
    pct(D["100"]["loc_exact"]["mean"]), pct(D["2000"]["loc_exact"]["mean"]),
    pct(D["4000"]["loc_exact"]["mean"]), pct(D["4000"]["loc_inset"]["mean"]),
    pct(R["E9_continual"][0]["acc"]["mean"]).replace(".0%", "%") if False else f"{100 * R['E9_continual'][0]['acc']['mean']:.2f}%",
    f"{100 * R['E9_continual'][-1]['acc']['mean']:.2f}%",
]
E11 = R["E11_redundancy_density"]
EXPECTED += [pct(E11["R1+R2+R4+R5+R6|1000"]["loc_exact"]["mean"]), pct(E11["R1+R2+R3+R4+R5+R6|1000"]["loc_exact"]["mean"]),
             pct(E11["R1+R2+R3+R4+R5|1000"]["ambiguous"]["mean"]), pct(E11["R1+R2+R3+R4+R5|1000"]["undetectable"]["mean"])]
# القضية 2: صفر خطأ مفكك على الكيانات أحادية الخطأ القابلة للتمييز في كل خلية مقيسة
assert all(c["decoder_error_single_identifiable"].get("max", 0) == 0 for c in E11.values())
# قيم صحيحة إضافية يجب أن تكون صفراً أو كاملة
assert E3["wrong_repairs"]["max"] == 0 and E3["unaffected_unchanged"]["min"] == 1.0
assert E3["wrong_commits_any"]["max"] == 0 and all(D[f]["wrong_commits_any"]["max"] == 0 for f in D)
assert all(E2[m]["robust_1hop"]["mean"] == 0 for m in ("B", "C25", "C50", "C90", "Cn50", "Cn80"))
assert R["E8_parametric"]["512"]["projected_edit_applied"]["mean"] == 0
assert E3["silent_after_ring"]["max"] == 0 and E3["silent_before_ring"]["max"] == 0
assert all(v["identified"] == 1 and v["repaired"] == 1 for v in R["E5_global_faults"].values())
assert R["E7_poisoning"]["naive"]["mean"] == 0 and R["E7_poisoning"]["adaptive"]["mean"] == 1
assert all(E2[m]["kei_1hop"]["mean"] == 1 and E2[m]["kei_2hop"]["mean"] >= 0.999 for m in ("B", "C25", "C50", "C90", "Cn50", "Cn80"))
bad = 0
for name in ("ANA-ECC_v0.3_EN.html", "ANA-ECC_v0.3_AR.html"):
    text = (ROOT / "paper" / name).read_text(encoding="utf-8")
    for e in EXPECTED:
        if e not in text and (e.rstrip("%") + " ±") not in text:
            print(f"MISSING in {name}: {e}")
            bad += 1
print("checked", len(EXPECTED), "numbers x 2 papers; missing:", bad)
sys.exit(1 if bad else 0)

import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fractions import Fraction
from refillio_lab import *

def show(title, rows):
    print(f"\n== {title} ==")
    for k, v in rows: print(f"{k:55s} {v}")

show("1. Headline census (GB/s)", [
    ("media budget / target (95%)", f"{float(MEDIA_GBS)} / {float(TARGET_GBS)}"),
    ("RefillIO / SPDK Raw", f"{float(REFILL_GBS)} / {float(RAW_GBS)}"),
    ("ratio", f"{REFILL_GBS/RAW_GBS} = {float(REFILL_GBS/RAW_GBS):.4f}x"),
    ("RefillIO % media, Raw % media", f"{float(REFILL_GBS/MEDIA_GBS)*100:.2f}%, {float(RAW_GBS/MEDIA_GBS)*100:.2f}%"),
    ("RefillIO excess over target", f"{float(REFILL_GBS-TARGET_GBS)} GB/s (+{float((REFILL_GBS-TARGET_GBS)/TARGET_GBS)*100:.2f}%)"),
])
show("2. Little's law at 4 KiB (outstanding reads)", [
    (f"{bw} GB/s @2.5us / @20us", f"{float(concurrency_needed(Fraction(str(bw)),Fraction(5,2))):.1f} / {float(concurrency_needed(Fraction(str(bw)),20)):.1f}")
    for bw in (512, 486.4, 496.21, 199.07, 419.03, 201.39)])
show("3. Host CPU budget (4 cores, ns per 4 KiB page)", [
    (f"{bw} GB/s", f"{float(cpu_budget_ns_per_page(Fraction(str(bw)))):.2f} ns/page/core, {float(Fraction(str(bw))/4):.2f} GB/s/core")
    for bw in (512, 486.4, 496.21, 199.07)])
show("4. Threshold 128 -> 8 pages", [
    ("concurrency 382 -> 946", f"ratio {Fraction(946,382)} = {946/382:.4f}x, delta 564"),
    ("modeled BW factor", "+40.4% = 1.404x"),
    ("implied residence-time ratio", f"{float(residence_ratio(Fraction(473,191),BW_GAIN)):.4f}x (+76.4%)"),
    ("elasticity ln(BW)/ln(conc)", f"{elasticity(Fraction(473,191),BW_GAIN):.4f}"),
    ("base BW ceiling if capped at 512", f"{float(MEDIA_GBS/BW_GAIN):.2f} GB/s"),
])
show("5. Toy hold model vs observed delta", [
    ("toy delta concurrency (hold T/2)", "60 for any buffer count"),
    ("observed delta", "564 = 9.4x the toy"),
    ("toy BW B=1000 T=128/8 @2.5us GB/s", f"{float(hold_model_bw_gbs(1000,128,Fraction(5,2))):.1f} / {float(hold_model_bw_gbs(1000,8,Fraction(5,2))):.1f} (uncapped)"),
])
show("6. Scaled-media scenario (cap 128)", [
    ("RefillIO / Raw GB/s", f"{float(REFILL_SCALED_GBS)} / {float(RAW_SCALED_GBS)} = {float(REFILL_SCALED_GBS/RAW_SCALED_GBS):.4f}x"),
    ("RefillIO vs headline", f"-{float((REFILL_GBS-REFILL_SCALED_GBS)/REFILL_GBS)*100:.2f}%"),
    ("Raw vs headline", f"+{float((RAW_SCALED_GBS-RAW_GBS)/RAW_GBS)*100:.2f}% (host ceiling ~200)"),
    ("RefillIO % target", f"{float(REFILL_SCALED_GBS/TARGET_GBS)*100:.2f}%"),
    ("if cap128 capped outstanding @20us", f"max {float(latency_bound_bw_gbs(128,20)):.2f} GB/s << 419.03, so cap is not concurrency"),
])
show("7. Batch footprint", [
    ("128-page batch", "512 KiB"), ("8-page batch", "32 KiB"),
    ("per-stack media (4 stacks)", "128 GB/s"), ("per-stack RefillIO", f"{float(REFILL_GBS/4):.4f} GB/s"),
])

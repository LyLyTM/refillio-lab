"""RefillIO census: exact arithmetic on the numbers in arXiv:2612.44770's abstract.

Only the abstract was read. Nothing here reimplements RefillIO, SPDK, or the
closed-loop HBF model; toy models are labelled as toys.
"""
from fractions import Fraction
import math

PAGE_BYTES = 4096
MEDIA_GBS = Fraction(512)
TARGET_GBS = Fraction(4864, 10)          # 95% of 512
REFILL_GBS = Fraction(49621, 100)
RAW_GBS = Fraction(19907, 100)
REFILL_SCALED_GBS = Fraction(41903, 100)
RAW_SCALED_GBS = Fraction(20139, 100)
CONC_LOW, CONC_HIGH = 382, 946            # refill threshold 128 -> 8 pages
BW_GAIN = Fraction(1404, 1000)           # +40.4% modeled bandwidth
CORES = 4
STACKS = 4

def iops(bw_gbs, page_bytes=PAGE_BYTES):
    """Reads/second for a bandwidth in GB/s (1 GB = 1e9 bytes)."""
    return Fraction(bw_gbs) * 10**9 / page_bytes

def concurrency_needed(bw_gbs, latency_us, page_bytes=PAGE_BYTES):
    """Little's law: outstanding reads to sustain bw at a page latency."""
    return iops(bw_gbs, page_bytes) * Fraction(latency_us) / 10**6

def cpu_budget_ns_per_page(bw_gbs, cores=CORES, page_bytes=PAGE_BYTES):
    """Host CPU nanoseconds available per page if `cores` share the load."""
    return Fraction(cores) * 10**9 / iops(bw_gbs, page_bytes)

def residence_ratio(conc_ratio, bw_factor):
    """Implied per-read residence-time ratio from concurrency and BW ratios."""
    return Fraction(conc_ratio) / Fraction(bw_factor)

def elasticity(conc_ratio, bw_factor):
    return math.log(float(bw_factor)) / math.log(float(conc_ratio))

def hold_model_concurrency(buffers, threshold):
    """Toy: completed reads held until `threshold` accumulate hold on average
    threshold/2 buffers, so outstanding = buffers - threshold/2."""
    return Fraction(buffers) - Fraction(threshold, 2)

def hold_model_bw_gbs(buffers, threshold, latency_us, page_bytes=PAGE_BYTES):
    conc = hold_model_concurrency(buffers, threshold)
    return conc * page_bytes / (Fraction(latency_us) / 10**6) / 10**9

def latency_bound_bw_gbs(concurrency_cap, latency_us, page_bytes=PAGE_BYTES):
    """Max BW if `concurrency_cap` really capped outstanding reads."""
    return Fraction(concurrency_cap) * page_bytes / (Fraction(latency_us) / 10**6) / 10**9

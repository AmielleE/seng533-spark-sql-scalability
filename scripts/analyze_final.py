# Final analysis for the Spark SQL scalability project (SENG 533).

""" 
Usage (folder containing results_final/ or results/):
    pip install pandas matplotlib scipy
    python analyze_final.py results_final out [label1,label2,...]
The optional 3rd argument lists experiment labels to EXCLUDE (like invalid runs).
Baseline = SF 4, 2 workers, 200 shuffle partitions, 768m executors.
"""
import sys, os, re, glob
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

src = sys.argv[1] if len(sys.argv) > 1 else "results_final"
out = sys.argv[2] if len(sys.argv) > 2 else "out"
excl = set(sys.argv[3].split(",")) if len(sys.argv) > 3 and sys.argv[3] else set()
os.makedirs(out, exist_ok=True)

ORDER = ["s1", "q9", "q28", "j1", "q19", "q25", "a1", "a2", "q1", "q22"]
CAT = {"s1": "Scan", "q9": "Scan", "q28": "Scan+agg", "j1": "Join", "q19": "Join", "q25": "Join", "a1": "Aggregation", "a2": "Aggregation", "q1": "Mixed", "q22": "Join+rollup"}
CCOL = {"Scan": "tab:blue", "Scan+agg": "tab:cyan", "Join": "tab:orange", "Aggregation": "tab:green", "Mixed": "tab:purple", "Join+rollup": "tab:brown"}
LS = {q: ("-" if i % 2 == 0 else "--") for i, q in enumerate(ORDER)}

df = pd.read_csv(f"{src}/results.csv")
df = df[(df.status == "ok") & (~df.label.isin(excl))].copy()
df["seconds"] = df["seconds"].astype(float)

KEYS = ["label", "sf", "workers", "shuffle_partitions", "executor_memory", "query"]

g = df.groupby(KEYS)["seconds"].agg(["mean", "std", "count"]).reset_index()
g["ci95"] = g.apply(lambda r: stats.t.ppf(0.975, r["count"] - 1) * r["std"] / np.sqrt(r["count"]), axis=1)
g["category"] = g["query"].map(CAT)

runs = {k: v["seconds"].values for k, v in df.groupby(["label", "query"])}
g.round(3).to_csv(f"{out}/summary_all.csv", index=False)
M = lambda label, q: g[(g.label == label) & (g["query"] == q)].iloc[0]
have = set(g.label)

def welch(l1, l2, q):
    a, b = runs[(l1, q)], runs[(l2, q)]
    return stats.ttest_ind(a, b, equal_var=False).pvalue

# Table 1: dataset size (2 workers)
sfl = [("base_sf1_w2", 1), ("base_sf2_w2", 2), ("base_sf4_w2", 4), ("base_sf8_w2", 8)]
rows = []
for q in ORDER:
    r = {"query": q, "category": CAT[q]}
    for l, sf in sfl:
        m = M(l, q); r[f"SF{sf}"] = f"{m['mean']:.2f} ± {m['ci95']:.2f}"
    t = np.array([M(l, q)["mean"] for l, _ in sfl]); x = np.array([sf for _, sf in sfl])
    r["x_SF1_to_SF8"] = round(t[-1] / t[0], 1)
    r["exponent_b"] = round(np.polyfit(np.log(x), np.log(t), 1)[0], 2)
    rows.append(r)
t1 = pd.DataFrame(rows); t1.to_csv(f"{out}/table_scale.csv", index=False)

# Table 2: worker scaling
rows = []
for sf, labs in [(4, ["scale_sf4_w1", "base_sf4_w2", "scale_sf4_w3"]), (8, ["scale_sf8_w1", "base_sf8_w2", "scale_sf8_w3"])]:
    for q in ORDER:
        t1m = M(labs[0], q)["mean"]
        for n, l in zip([1, 2, 3], labs):
            m = M(l, q)
            rows.append({"sf": sf, "query": q, "category": CAT[q], "workers": n, "mean_s": round(m["mean"], 2), "ci95": round(m["ci95"], 2), "speedup": round(t1m / m["mean"], 2), "efficiency": round(t1m / m["mean"] / n, 2), "p_vs_1worker": (round(welch(labs[0], l, q), 4) if n > 1 else np.nan)})
t2 = pd.DataFrame(rows); t2.to_csv(f"{out}/table_speedup.csv", index=False)

# Table 3: throughput (10-query workload run sequentially, queries/min)
cfg = g.groupby("label").agg(sf=("sf", "first"), workers=("workers", "first"), shuffle=("shuffle_partitions", "first"), mem=("executor_memory", "first"))
tot = g.groupby("label")["mean"].sum()
cfg["total_time_s"] = tot.round(1)
cfg["throughput_qpm"] = (60 * 10 / tot).round(2)
cfg.reset_index().to_csv(f"{out}/table_throughput.csv", index=False)

# Table 4: sensitivity at SF4, 2 workers
sens = [("shuf50_sf4_w2", "shuffle partitions", "50"), ("shuf100_sf4_w2", "shuffle partitions", "100"), ("shuf400_sf4_w2", "shuffle partitions", "400"), ("mem512_sf4_w2", "executor memory", "512 MB"), ("mem1g_sf4_w2", "executor memory", "1 GB")]
rows = []
for l, fac, lev in sens:
    if l not in have: continue
    for q in ORDER:
        b, m = M("base_sf4_w2", q), M(l, q)
        rows.append({"factor": fac, "level": lev, "query": q, "category": CAT[q], "mean_s": round(m["mean"], 2), "baseline_s": round(b["mean"], 2), "pct_change": round(100 * (m["mean"] / b["mean"] - 1), 1), "p_welch": round(welch("base_sf4_w2", l, q), 4)})
t4 = pd.DataFrame(rows); t4.to_csv(f"{out}/table_sensitivity.csv", index=False)

# Table 5: utilization (active workers only)
u = []
for f in sorted(glob.glob(f"{src}/monitor/*.csv")):
    mm = re.match(r"(.+)_(spark-worker-\d)\.csv$", os.path.basename(f))
    if not mm or mm.group(1) in excl: continue
    d = pd.read_csv(f)
    u.append((mm.group(1), mm.group(2), d.cpu_busy_pct.mean(), d.cpu_busy_pct.max(), d.mem_used_mb.mean(), d.mem_used_mb.max()))
ut = pd.DataFrame(u, columns=["label", "worker", "cpu_mean", "cpu_peak", "mem_mean", "mem_peak"])
act = ut[ut.cpu_mean > 10].groupby("label").agg(active_workers=("worker", "count"), cpu_mean_pct=("cpu_mean", "mean"), cpu_peak_pct=("cpu_peak", "max"), mem_mean_mb=("mem_mean", "mean"), mem_peak_mb=("mem_peak", "max")).round(1)
act.reset_index().to_csv(f"{out}/table_utilization.csv", index=False)

# Figures
fig, ax = plt.subplots(figsize=(7.5, 5))
x = np.array([1, 2, 4, 8])
for q in ORDER:
    t = np.array([M(l, q)["mean"] for l, _ in sfl]); ax.plot(x, t / t[0], marker="o", color=CCOL[CAT[q]], linestyle=LS[q], label=f"{q} ({CAT[q]})")
ax.plot(x, x, "k:", label="linear (ideal)")
ax.set_xscale("log", base=2); ax.set_yscale("log", base=2)
ax.set_xticks(x); ax.set_xticklabels(x); ax.set_yticks([1, 2, 4, 8, 16, 32]); ax.set_yticklabels([1, 2, 4, 8, 16, 32])
ax.set_xlabel("TPC-DS scale factor (SF)"); ax.set_ylabel("Execution time relative to SF 1")
ax.set_title("Growth of execution time with data size (2 workers)"); ax.grid(alpha=.3); ax.legend(fontsize=7, ncol=2)
fig.tight_layout(); fig.savefig(f"{out}/fig_time_vs_sf.png", dpi=200); plt.close(fig)

fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
for ax, sf in zip(axes, [4, 8]):
    d = t2[t2.sf == sf]
    for q in ORDER:
        e = d[d["query"] == q].sort_values("workers")
        ax.plot(e.workers, e.speedup, marker="o", color=CCOL[CAT[q]], linestyle=LS[q], label=f"{q}")
    ax.plot([1, 2, 3], [1, 2, 3], "k:", label="ideal"); ax.set_xticks([1, 2, 3]); ax.set_xlabel("Number of workers")
    ax.set_title(f"Speedup at SF {sf}"); ax.grid(alpha=.3)
axes[0].set_ylabel("Speedup T(1)/T(n)"); axes[1].legend(fontsize=7, ncol=2)
fig.tight_layout(); fig.savefig(f"{out}/fig_speedup.png", dpi=200); plt.close(fig)

if len(t4):
    facs = [f for f in ["shuffle partitions", "executor memory"] if f in set(t4.factor)]
    fig, axes = plt.subplots(1, len(facs), figsize=(5.8 * len(facs), 4.6), squeeze=False)
    for ax, fac in zip(axes[0], facs):
        d = t4[t4.factor == fac]; levs = list(dict.fromkeys(d.level)); w = 0.8 / len(levs)
        for i, lv in enumerate(levs):
            v = [d[(d.level == lv) & (d["query"] == q)]["pct_change"].iloc[0] for q in ORDER]
            ax.bar(np.arange(len(ORDER)) + i * w, v, w, label=lv)
        ax.axhline(0, color="k", lw=.8); ax.set_xticks(np.arange(len(ORDER)) + w * (len(levs) - 1) / 2); ax.set_xticklabels(ORDER, rotation=45)
        ax.set_ylabel("Change vs baseline (%)"); ax.set_title(f"{fac} (SF 4, 2 workers)"); ax.legend(fontsize=8); ax.grid(alpha=.3, axis="y")
    fig.tight_layout(); fig.savefig(f"{out}/fig_sensitivity.png", dpi=200); plt.close(fig)

c = cfg.reset_index(); c = c[c.label.isin(["base_sf1_w2", "base_sf2_w2", "base_sf4_w2", "base_sf8_w2", "scale_sf4_w1", "scale_sf4_w3", "scale_sf8_w1", "scale_sf8_w3"])]
fig, ax = plt.subplots(figsize=(8, 4.2)); ax.bar(c.label, c.throughput_qpm, color="tab:gray")
ax.set_ylabel("Throughput (queries per minute)"); ax.set_title("Throughput of the 10-query workload (run sequentially)")
plt.setp(ax.get_xticklabels(), rotation=35, ha="right"); ax.grid(alpha=.3, axis="y"); fig.tight_layout()
fig.savefig(f"{out}/fig_throughput.png", dpi=200); plt.close(fig)

pd.set_option("display.width", 220); pd.set_option("display.max_columns", 30)
print("\n=== Dataset size (2 workers) ===\n", t1.to_string(index=False))
print("\n=== Worker scaling ===\n", t2.pivot_table(index=["sf", "query"], columns="workers", values=["speedup", "efficiency"]).round(2).reindex(ORDER, level=1).to_string())
print("\n=== Throughput ===\n", cfg.to_string())
print("\n=== Sensitivity ===\n", t4.to_string(index=False) if len(t4) else "none")
print("\n=== Utilization ===\n", act.to_string())

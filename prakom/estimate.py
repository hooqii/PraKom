"""Model estimasi Monte Carlo untuk funnel Prakom BPS Aceh.

Rantai:  pelamar nasional akhir -> pelamar BPS -> pelamar Prakom Aceh
         -> submit -> lulus administrasi -> hadir SKD -> lulus ambang batas -> SKB (maks 33)

Prinsip:
  * Setiap tahap yang punya ANGKA AKTUAL resmi untuk Prakom Aceh menggantikan
    estimasi, dan tahap berikutnya diturunkan dari angka itu.
  * Asumsi di data/model_params.json; hasil = p10/p50/p90 (interval 80%),
    dibulatkan ke 2 angka penting agar tidak ada presisi palsu.
"""
import json
import math
import random
from datetime import datetime

from . import db
from .config import BPS_TOTAL_QUOTA, MODEL_PARAMS, QUOTA, SKB_MULTIPLIER
from .validate import best_values

Z90 = 1.2815515655446004


def _sampler(spec, rng):
    if spec["dist"] == "lognormal":
        mu = (math.log(spec["p10"]) + math.log(spec["p90"])) / 2
        sigma = (math.log(spec["p90"]) - math.log(spec["p10"])) / (2 * Z90)
        return lambda: rng.lognormvariate(mu, sigma)
    if spec["dist"] == "uniform":
        return lambda: rng.uniform(spec["lo"], spec["hi"])
    raise ValueError(spec)


def _q(xs, p):
    xs = sorted(xs)
    i = (len(xs) - 1) * p
    lo, hi = int(math.floor(i)), int(math.ceil(i))
    return xs[lo] + (xs[hi] - xs[lo]) * (i - lo)


def nice(x):
    """Bulatkan ke 2 angka penting (untuk x >= 100), agar tidak ada presisi palsu."""
    if x is None:
        return None
    if x < 100:
        return int(round(x))
    mag = 10 ** (int(math.floor(math.log10(x))) - 1)
    return int(round(x / mag) * mag)


def _ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def _series(con, scope, field="applicant_count"):
    rows = [r for r in db.observations(con, scope)
            if r[field] is not None and r["data_status"] != "statistical_estimate"]
    # satu nilai per timestamp: kredibilitas tertinggi
    by_ts = {}
    for r in rows:
        by_ts.setdefault(r["timestamp"], r)
    return sorted(by_ts.values(), key=lambda r: r["timestamp"])


def run(con, save=True):
    P = json.loads(MODEL_PARAMS.read_text())
    rng = random.Random(P["seed"])
    S = {k: _sampler(v, rng) for k, v in P.items() if isinstance(v, dict) and "dist" in v}
    close = _ts(P["registration_close"])

    nat = _series(con, "NASIONAL")
    bps = _series(con, "BPS_ALL")
    if len(nat) < 2 or not bps:
        raise SystemExit("Butuh >= 2 observasi NASIONAL dan >= 1 observasi BPS_ALL.")
    n_last, n_prev = nat[-1], nat[-2]
    days_obs = (_ts(n_last["timestamp"]) - _ts(n_prev["timestamp"])).total_seconds() / 86400
    rate = (n_last["applicant_count"] - n_prev["applicant_count"]) / days_obs
    days_left = max(0.0, (close - _ts(n_last["timestamp"])).total_seconds() / 86400)
    # pangsa BPS pada timestamp yang sama dengan observasi nasional terakhir (atau terdekat)
    b_last = min(bps, key=lambda r: abs((_ts(r["timestamp"]) - _ts(n_last["timestamp"])).total_seconds()))
    share_obs = b_last["applicant_count"] / n_last["applicant_count"]
    seat_share = (QUOTA["UMUM"] + QUOTA["PENYANDANG DISABILITAS"]) / BPS_TOTAL_QUOTA

    actual = best_values(con, "PRAKOM_ACEH_UMUM")
    act = {k: (v["value"] if v and v["data_status"] == "verified_official" else None) for k, v in actual.items()}
    cap = SKB_MULTIPLIER * QUOTA["UMUM"]

    sims = {k: [] for k in ("nasional_final", "bps_final", "prakom_aceh_all", "umum_applicants",
                            "umum_submitted", "umum_admin_pass", "umum_skd_attend", "umum_skd_pass",
                            "umum_skb", "applicants_per_seat", "skb_top_share")}
    for _ in range(P["n_sims"]):
        n_final = n_last["applicant_count"] + rate * days_left * S["surge_factor"]()
        b_final = n_final * min(share_obs * S["bps_share_rel"](), 0.5)
        pa_all = b_final * seat_share * S["demand_factor_k"]()
        umum = act["applicant_count"] or pa_all * S["umum_share"]()
        sub = act["submitted_count"] or umum * S["submit_rate_final"]()
        adm = act["administrative_pass_count"] or sub * S["admin_pass_rate"]()
        att = act["skd_attendance_count"] or adm * S["skd_attendance_rate"]()
        pas = act["skd_pass_count"] or att * S["passing_grade_rate"]()
        skb = act["skb_count"] or min(cap, pas)
        for k, v in (("nasional_final", n_final), ("bps_final", b_final), ("prakom_aceh_all", pa_all),
                     ("umum_applicants", umum), ("umum_submitted", sub), ("umum_admin_pass", adm),
                     ("umum_skd_attend", att), ("umum_skd_pass", pas), ("umum_skb", skb),
                     ("applicants_per_seat", sub / QUOTA["UMUM"]),
                     ("skb_top_share", min(1.0, cap / att) if att > 0 else 1.0)):
            sims[k].append(v)

    res = {"as_of": n_last["timestamp"], "inputs": {
        "nasional_last": n_last["applicant_count"], "nasional_prev": n_prev["applicant_count"],
        "nasional_rate_per_day": round(rate), "days_left": round(days_left, 1),
        "bps_share_observed": round(share_obs, 4), "bps_obs_timestamp": b_last["timestamp"],
        "seat_share": round(seat_share, 5), "skb_cap_umum": cap,
        "actuals_used": {k: v for k, v in act.items() if v is not None}},
        "metrics": {}}
    for k, xs in sims.items():
        p10, p50, p90 = _q(xs, .10), _q(xs, .50), _q(xs, .90)
        if k in ("applicants_per_seat",):
            r = (round(p10, 1), round(p50, 1), round(p90, 1))
        elif k == "skb_top_share":
            r = (round(p10, 3), round(p50, 3), round(p90, 3))
        else:
            r = (nice(p10), nice(p50), nice(p90))
        res["metrics"][k] = {"p10": r[0], "p50": r[1], "p90": r[2]}

    if save:
        now = db.utcnow()
        for k, m in res["metrics"].items():
            con.execute("INSERT INTO estimates (run_at, as_of, metric, p10, p50, p90, params_json) VALUES (?,?,?,?,?,?,?)",
                        (now, res["as_of"], k, m["p10"], m["p50"], m["p90"], json.dumps(P)))
        con.commit()
    return res


if __name__ == "__main__":
    print(json.dumps(run(db.connect()), indent=1, ensure_ascii=False))

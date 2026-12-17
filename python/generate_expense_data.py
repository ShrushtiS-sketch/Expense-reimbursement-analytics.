"""Synthetic Expense & Reimbursement Analytics System, v2.

Install: python -m pip install numpy pandas
Trial:   python generate_expense_data.py --rows 100000 --out data/trial
Full:    python generate_expense_data.py --rows 10000000 --out data/full
All data, policies, exchange rates and business assumptions are fictional.
One claim row represents one submitted expense line; amounts are reported in INR.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

START = pd.Timestamp("2023-01-01")
END = pd.Timestamp("2025-12-31")
AS_OF = pd.Timestamp("2026-03-31")
BATCH = 100_000
N_EMP, N_VEN = 30_000, 2_000
DEPTS = ["Sales", "Marketing", "Engineering", "Finance", "HR", "Operations",
         "IT", "Legal", "Customer Support", "Procurement"]
UNITS = ["Commercial", "Commercial", "Technology", "Corporate", "Corporate",
         "Delivery", "Technology", "Corporate", "Delivery", "Delivery"]
LOCATIONS = ["Mumbai", "Bengaluru", "Delhi", "Pune", "Hyderabad",
             "Singapore", "London", "Dubai"]
COUNTRIES = ["India"] * 5 + ["Singapore", "United Kingdom", "United Arab Emirates"]
CURRENCIES = np.array(["INR"] * 5 + ["SGD", "GBP", "AED"])
# Fictional, fixed INR per unit; not historical market exchange rates.
FX = np.array([1.] * 5 + [62., 107., 23.])
CATS = [("Airfare", 9000, 25000, .08), ("Hotel", 6000, 15000, .09),
        ("Meals", 700, 2000, .28), ("Local Travel", 450, 1500, .25),
        ("Fuel", 1800, 5000, .10), ("Office Supplies", 900, 4000, .08),
        ("Software", 3500, 12000, .04), ("Training", 7000, 20000, .03),
        ("Client Entertainment", 3000, 8000, .05)]
TYPICAL = np.array([c[1] for c in CATS])
LIMITS = np.array([c[2] for c in CATS])
# Each row describes a department's relative category preferences.
CAT_MULT = np.array([
    [3,2,1,1.5,1,.4,.5,.5,3], [2,2,1,1,.6,1,1,.8,2.5],
    [.5,.5,1,.7,.5,1,3,2,.2], [.4,.5,1,.8,.4,1.6,2,1,.3],
    [.5,.6,1,.8,.5,1.3,.9,3,.3], [.8,1,1,2,3,1,.4,.6,.3],
    [.5,.5,.8,.7,.4,1,4,1.6,.2], [1,1,1,.9,.3,1.4,1.2,1.5,.5],
    [.4,.4,1.4,1.1,.4,1.3,1.2,1.4,.3], [1.5,1.3,1,1.5,2,1,.5,.7,1]
])
CAT_PROB = CAT_MULT * np.array([c[3] for c in CATS])
CAT_PROB /= CAT_PROB.sum(axis=1, keepdims=True)
DEPT_ACTIVITY = np.array([2,1.4,.65,.55,.65,1.6,.65,.5,.8,1.3])
DEPT_SHARE = [.15,.08,.18,.07,.06,.16,.09,.04,.11,.06]
LOCATION_SHARE = [.27,.18,.13,.12,.12,.06,.06,.06]
METHODS = ["Cash", "Personal Credit Card", "Personal Debit Card", "UPI", "Bank Transfer"]
# Selected fixed public holidays; not a complete country-specific calendar.
HOLIDAYS = {"India": ["01-26","05-01","08-15","10-02","12-25"],
            "Singapore": ["01-01","05-01","08-09","12-25"],
            "United Kingdom": ["01-01","12-25","12-26"],
            "United Arab Emirates": ["01-01","12-02","12-03"]}
MONTH_WEIGHT = np.array([.85,.9,1.25,.8,.95,1.08,.95,1.,1.12,1.05,1.03,1.24])


def save(df, path):
    # UTF-8, ISO dates, blank nulls. No index column in SQL source files.
    df.to_csv(path, index=False, date_format="%Y-%m-%d", float_format="%.2f")


def require(condition, message):
    """Raise even when Python is run with -O (unlike assert)."""
    if not bool(condition):
        raise ValueError("Validation failed: " + message)


def masters(out, rng, n_emp):
    """Create small dimension tables and a persistent employee activity profile."""
    save(pd.DataFrame({"department_id": range(1, 11), "department_name": DEPTS,
                       "business_unit": UNITS}), out / "departments.csv")
    ids = np.arange(1, n_emp + 1)
    dept = rng.choice(10, n_emp, p=DEPT_SHARE)
    loc = rng.choice(8, n_emp, p=LOCATION_SHARE)
    grade = rng.choice(["G1","G2","G3","G4"], n_emp, p=[.4,.35,.18,.07])
    managers = np.zeros(n_emp, dtype=bool)
    manager_ids = np.zeros(n_emp, dtype=np.int32)
    # Managers and direct reports belong to the same department and office.
    for d in range(10):
        for l in range(8):
            group = np.flatnonzero((dept == d) & (loc == l))
            if not len(group):
                continue
            n_mgr = max(1, int(np.ceil(len(group) / 20)))
            chosen = rng.choice(group, n_mgr, replace=False)
            managers[chosen] = True
            grade[chosen] = rng.choice(["G3","G4"], n_mgr, p=[.65,.35])
            reports = group[~managers[group]]
            manager_ids[reports] = rng.choice(ids[chosen], len(reports))
    first = "Aarav Diya Kabir Ananya Rohan Meera Arjun Sara Vivaan Isha Neha Priya Dev Riya Ravi Tara Maya Aditya Nisha Karan Neil Asha Rahul Anika".split()
    last = "Sharma Patel Iyer Khan Das Nair Mehta Singh Reddy Joshi Rao Sethi Shah Kumar Bose Verma Menon Gupta Thomas Roy Kulkarni Jain Bhat Sen".split()
    hired = START - pd.to_timedelta(rng.integers(30, 2500, n_emp), unit="D")
    # A stable cohort, plus 12% of non-managers joining during the observation window.
    new_hire = (~managers) & (rng.random(n_emp) < .12)
    hired = hired.to_numpy(copy=True)
    hired[new_hire] = (START + pd.to_timedelta(
        rng.integers(0, 900, new_hire.sum()), unit="D")).to_numpy()
    emp = pd.DataFrame({
        "employee_id": ids, "employee_name": [f"{a} {b}" for a,b in
            zip(rng.choice(first,n_emp), rng.choice(last,n_emp))],
        "department_id": dept + 1, "location": np.array(LOCATIONS)[loc],
        "grade": grade, "manager_id": pd.array(manager_ids, dtype="Int32"),
        "hire_date": hired, "country": np.array(COUNTRIES)[loc],
        "is_manager": managers.astype(int)})
    emp.loc[managers, "manager_id"] = pd.NA
    save(emp, out / "employees.csv")
    # Reuse the same weights in every batch; grade and department influence activity.
    weights = rng.gamma(2, 1, n_emp) * DEPT_ACTIVITY[dept]
    weights *= np.select([grade=="G3",grade=="G4"], [1.25,1.5], default=1.)
    save(pd.DataFrame({"category_id": range(1,10),
                       "category_name": [c[0] for c in CATS],
                       "policy_limit": LIMITS}), out / "categories.csv")
    vid = np.arange(1, N_VEN+1)
    vcat = (vid-1) % 9
    vloc = rng.choice(8, N_VEN, p=LOCATION_SHARE)
    save(pd.DataFrame({"vendor_id": vid, "vendor_name": [f"Vendor {i:04d}" for i in vid],
                       "category_id": vcat+1, "city": np.array(LOCATIONS)[vloc]}),
         out / "vendors.csv")
    d = pd.date_range(START, AS_OF)
    dates = pd.DataFrame({"date": d, "year": d.year, "quarter": d.quarter,
                          "month": d.month, "month_name": d.month_name(),
                          "day_name": d.day_name(), "is_weekend": (d.dayofweek>=5).astype(int),
                          "is_holiday": d.strftime("%m-%d").isin(HOLIDAYS["India"]).astype(int)})
    for country, holidays in HOLIDAYS.items():
        key = country.lower().replace(" ","_")
        dates["is_holiday_"+key] = d.strftime("%m-%d").isin(holidays).astype(int)
    save(dates, out / "dates.csv")
    return emp, dept, loc, weights, vcat


def calendar():
    """Daily probabilities: weekday activity, seasonality and annual growth."""
    days = pd.date_range(START, END)
    w = MONTH_WEIGHT[days.month - 1] * np.where(days.dayofweek >= 5, .32, 1.)
    w *= 1.09 ** (days.year - START.year)
    w *= np.where(days.strftime("%m-%d").isin(HOLIDAYS["India"]), .65, 1.)
    return days.to_numpy(), np.asarray(w / w.sum())


def planned_budgets(out, rng, total_rows, emp, dept, weights, days, date_prob):
    """Generate plan BEFORE any claims; no dependency on observed spend."""
    months = pd.period_range(START, END, freq="M")
    records = []
    expected_category_cost = CAT_PROB @ (TYPICAL * np.exp(.45**2/2))
    for month in months:
        mask = (days >= month.start_time.to_datetime64()) & (days <= month.end_time.to_datetime64())
        expected_volume = total_rows * date_prob[mask].sum()
        # Use budgeted headcount/activity as of the month-end, not actual claims.
        active_weights = weights * (emp.hire_date.to_numpy() <= month.end_time.to_datetime64())
        shares = np.bincount(dept, weights=active_weights, minlength=10)
        shares /= shares.sum()
        plan = expected_volume * shares * expected_category_cost * .93
        plan *= rng.uniform(.88,1.13,10)
        for d, amount in enumerate(plan,1):
            records.append((d,month.year,month.month,round(float(amount),2)))
    save(pd.DataFrame(records, columns=["department_id","year","month","budget_amount"]),
         out/"budgets.csv")


def choose_employees(rng, n, weights, hired, dates):
    """Re-sample only invalid choices so employees never claim before joining."""
    prob = weights / weights.sum()
    e = rng.choice(len(weights), n, p=prob)
    bad = hired[e] > dates
    while bad.any():
        e[bad] = rng.choice(len(weights), bad.sum(), p=prob)
        bad = hired[e] > dates
    return e


def claims_batch(first_id, size, emp, dept, loc, weight, vcat, days, date_prob, rng):
    n_copy = int(size * .005)
    n = size - n_copy
    hired = emp.hire_date.to_numpy()
    exp = rng.choice(days, n, p=date_prob)
    e = choose_employees(rng, n, weight, hired, exp)
    cat = np.empty(n, dtype=np.int8)
    for d in range(10):
        mask = dept[e] == d
        cat[mask] = rng.choice(9, mask.sum(), p=CAT_PROB[d])
    amount = (TYPICAL[cat] * rng.lognormal(0,.45,n) *
              (1.04 ** (pd.DatetimeIndex(exp).year.to_numpy()-2023)))
    spike = rng.random(n)<.002
    amount[spike] *= rng.uniform(8,20,spike.sum())
    lag = rng.integers(0,21,n)
    late = rng.random(n)<.02
    lag[late] = rng.integers(61,85,late.sum())
    ven = np.empty(n, dtype=np.int32)
    for c in range(9):
        mask = cat==c
        # Select all eligible vendors, including IDs 1999 and 2000.
        ven[mask] = rng.choice(np.flatnonzero(vcat==c)+1, mask.sum())
    vendor = pd.array(ven,dtype="Int32")
    vendor[rng.random(n)<.01] = pd.NA
    # Original receipt numbers are unique; duplicates deliberately reuse receipts.
    receipts = pd.array(np.arange(first_id, first_id+n,dtype=np.int64)*10+1_000_000_000,
                        dtype="Int64")
    receipts[rng.random(n)<.03] = pd.NA
    methods = rng.choice(METHODS,n,p=[.12,.33,.18,.25,.12])
    abroad = (loc[e]>=5)&(methods=="UPI")
    methods[abroad] = rng.choice(["Personal Credit Card","Personal Debit Card","Bank Transfer"],
                                abroad.sum(),p=[.5,.3,.2])
    df = pd.DataFrame({"employee_id":e+1,"category_id":cat+1,"vendor_id":vendor,
                       "expense_date":exp,"submission_date":exp+lag.astype("timedelta64[D]"),
                       "amount":amount.round(2),"payment_method":methods,"receipt_no":receipts})
    # One copied row per sampled source. Labels kept separate from analytical data.
    truth = pd.DataFrame(columns=["source_claim_id","claim_id","pattern"])
    if n_copy:
        src = rng.choice(n,n_copy,replace=False)
        pattern = rng.choice(["Exact duplicate","Near duplicate","Cross-employee duplicate","Split expense"],
                             n_copy,p=[.50,.20,.15,.15])
        # A cross-employee duplicate must have a different, already-hired employee.
        # With a tiny workforce, fall back to an exact duplicate if no alternative exists.
        copy = df.iloc[src].copy().reset_index(drop=True)
        for j in np.flatnonzero(pattern=="Cross-employee duplicate"):
            old = int(copy.at[j,"employee_id"])-1
            eligible = np.flatnonzero((hired<=copy.at[j,"expense_date"].to_datetime64()) &
                                      (np.arange(len(emp))!=old))
            if len(eligible):
                copy.at[j,"employee_id"] = int(rng.choice(eligible))+1
            else:
                pattern[j] = "Exact duplicate"
        near = np.flatnonzero(pattern=="Near duplicate")
        copy.loc[near,"amount"] = (copy.loc[near,"amount"]*rng.uniform(1.03,1.12,len(near))).round(2)
        # Seed split pairs whose individual amounts are within policy, but total exceeds it.
        split = np.flatnonzero(pattern=="Split expense")
        if len(split):
            lim = LIMITS[copy.loc[split,"category_id"].to_numpy()-1]
            df.loc[src[split],"amount"] = (lim*.60).round(2)
            copy.loc[split,"amount"] = (lim*.55).round(2)
            copy.loc[split,"receipt_no"] = (first_id+n+split)*10+1_000_000_000
        df = pd.concat([df,copy],ignore_index=True)
    # Shuffle rows, then assign unique sequential claim IDs.
    order = rng.permutation(size)
    ids_by_row = np.empty(size,dtype=np.int64)
    ids_by_row[order] = np.arange(first_id,first_id+size)
    df = df.iloc[order].reset_index(drop=True)
    df.insert(0,"claim_id",np.arange(first_id,first_id+size))
    if n_copy:
        truth = pd.DataFrame({"source_claim_id":ids_by_row[src],
                              "claim_id":ids_by_row[n:],"pattern":pattern})
    # Foreign currency is a simplified office-location proxy, not a real transaction FX feed.
    # Quantize in local currency before deriving the canonical INR amount.
    ix = df.employee_id.to_numpy()-1
    currency_loc = loc[ix].copy()
    if n_copy:
        # A cross-employee submission reuses the original receipt currency.
        positions = ids_by_row[n:]-first_id
        src_positions = ids_by_row[src]-first_id
        currency_loc[positions] = currency_loc[src_positions]
    df["original_currency"] = CURRENCIES[currency_loc]
    df["exchange_rate"] = FX[currency_loc]
    df["original_amount"] = (df.amount/df.exchange_rate).round(2).clip(lower=.01)
    df["amount"] = (df.original_amount*df.exchange_rate).round(2)
    lim = LIMITS[df.category_id.to_numpy()-1]
    df["over_limit"] = (df.amount>lim).astype(int)
    df["late_submission"] = ((df.submission_date-df.expense_date).dt.days>60).astype(int)
    df["missing_required_receipt"] = (df.receipt_no.isna()&(df.amount>1000)).astype(int)
    df["policy_violation"] = df[["over_limit","late_submission","missing_required_receipt"]].max(axis=1)
    return df, truth


def decisions_and_reimbursements(df, rng):
    """Generate decision and payment events, then evaluate as of AS_OF."""
    n = len(df)
    violation = df.policy_violation.to_numpy().astype(bool)
    reject_prob = np.where(violation,.65,.035)
    rejected = rng.random(n)<reject_prob
    delay = rng.integers(1,8,n)
    slow = rng.random(n)<np.where(violation,.20,.055)
    delay[slow] = rng.integers(15,45,slow.sum())
    backlog = rng.random(n)<.025
    delay[backlog] = rng.integers(95,211,backlog.sum())
    planned_decision = df.submission_date + pd.to_timedelta(delay,unit="D")
    known = planned_decision<=AS_OF
    df["status"] = np.where(~known,"Pending",np.where(rejected,"Rejected","Approved"))
    df["decision_date"] = planned_decision.where(known)
    df["rejection_reason"] = np.select(
        [(df.status=="Rejected")&(df.over_limit==1),
         (df.status=="Rejected")&(df.late_submission==1),
         (df.status=="Rejected")&(df.missing_required_receipt==1),
         df.status=="Rejected"],
        ["Over policy limit","Late submission","Missing required receipt","Other review issue"],default="")
    a = df.loc[df.status=="Approved"]
    # Approved claims may be reimbursed only up to the policy limit or adjusted.
    approved = np.minimum(a.amount.to_numpy(),LIMITS[a.category_id.to_numpy()-1])
    partial = rng.random(len(a))<.035
    approved[partial] *= rng.uniform(.65,.95,partial.sum())
    approved = np.minimum(a.amount.to_numpy(),np.maximum(.01,approved.round(2)))
    lag = rng.integers(2,15,len(a))
    slow_pay = rng.random(len(a))<.035
    lag[slow_pay] = rng.integers(30,121,slow_pay.sum())
    payment = a.decision_date+pd.to_timedelta(lag,unit="D")
    paid = payment<=AS_OF
    return pd.DataFrame({"reimbursement_id":a.claim_id,"claim_id":a.claim_id,
                         "approval_date":a.decision_date,"payment_date":payment.where(paid),
                         "paid_amount":pd.Series(approved,index=a.index).where(paid),
                         "reimbursement_status":np.where(paid,"Paid","Awaiting Payment"),
                         "approved_amount":approved})


def validate_batch(df, r, truth, first_id, size, emp, vcat):
    """Fail fast on structural and business-rule errors; bounded memory."""
    require(len(df)==size and np.array_equal(df.claim_id.to_numpy(),
            np.arange(first_id,first_id+size)),"claim count or ID sequence")
    require(df.employee_id.between(1,len(emp)).all(),"employee foreign key")
    require(df.category_id.between(1,9).all(),"category foreign key")
    v = df.vendor_id.notna()
    require(df.loc[v,"vendor_id"].between(1,len(vcat)).all(),"vendor foreign key")
    require(np.array_equal(vcat[df.loc[v,"vendor_id"].to_numpy(dtype=int)-1]+1,
                           df.loc[v,"category_id"].to_numpy()),"vendor category mismatch")
    require((df.expense_date.to_numpy()>=emp.hire_date.to_numpy()[df.employee_id.to_numpy()-1]).all(),
            "expense before hire")
    require(((df.expense_date>=START)&(df.expense_date<=END)&
             (df.submission_date>=df.expense_date)&(df.submission_date<=AS_OF)).all(),"expense dates")
    require((df.amount>0).all() and np.allclose(df.amount,
            (df.original_amount*df.exchange_rate).round(2),rtol=0,atol=.001),"currency conversion")
    require((df.policy_violation==((df.amount>LIMITS[df.category_id.to_numpy()-1])|
            ((df.submission_date-df.expense_date).dt.days>60)|
            (df.receipt_no.isna()&(df.amount>1000))).astype(int)).all(),"policy flags")
    pending = df.status=="Pending"
    require(df.decision_date.isna().equals(pending),"decision nulls")
    require(((df.loc[~pending,"decision_date"]>=df.loc[~pending,"submission_date"])&
             (df.loc[~pending,"decision_date"]<=AS_OF)).all(),"decision dates")
    a = df[df.status=="Approved"]
    require(np.array_equal(a.claim_id.to_numpy(),r.claim_id.to_numpy()) and
            r.reimbursement_id.is_unique,"reimbursement relationship")
    require(r.approval_date.equals(a.decision_date.rename("approval_date")),"approval date")
    require(((r.approved_amount>0)&(r.approved_amount<=a.amount)).all(),"approved amount")
    paid = r.reimbursement_status=="Paid"
    require(r.payment_date.notna().equals(paid) and r.paid_amount.notna().equals(paid),
            "payment nulls")
    require(((r.loc[paid,"payment_date"]>=r.loc[paid,"approval_date"])&
             (r.loc[paid,"payment_date"]<=AS_OF)&
             (r.loc[paid,"paid_amount"]==r.loc[paid,"approved_amount"])).all(),"payment consistency")
    require(len(truth)==int(size*.005),"injected pattern count")
    if len(truth):
        require(truth.claim_id.is_unique and truth.source_claim_id.is_unique and
                (truth.claim_id!=truth.source_claim_id).all() and
                truth.claim_id.between(first_id,first_id+size-1).all() and
                truth.source_claim_id.between(first_id,first_id+size-1).all(),"pattern references")


def positive_int(value):
    n = int(value)
    if n<1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return n


def main():
    p = argparse.ArgumentParser(description=__doc__)
    # Safer than launching a 10M-row run accidentally.
    p.add_argument("--rows",type=positive_int,default=100_000)
    p.add_argument("--batch-size",type=positive_int,default=BATCH)
    p.add_argument("--employees",type=positive_int,default=N_EMP)
    p.add_argument("--seed",type=int,default=42)
    p.add_argument("--out",type=Path,default=Path("data/trial"))
    p.add_argument("--include-labels",action="store_true",
                   help="Save separate synthetic anomaly labels for detector evaluation.")
    args = p.parse_args()
    if args.seed<0:
        p.error("--seed must be non-negative")
    if args.batch_size>500_000:
        p.error("Choose --batch-size 500000 or smaller to limit memory usage.")
    out = args.out
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        p.error("Output must be a new or empty directory; choose another --out path.")
    out.mkdir(parents=True,exist_ok=True)
    # Separate random streams keep planned budget independent of transaction generation.
    streams = np.random.SeedSequence(args.seed).spawn(4)
    master_rng, budget_rng, claim_rng, decision_rng = [np.random.default_rng(s) for s in streams]
    emp, dept, loc, weight, vcat = masters(out,master_rng,args.employees)
    days, date_prob = calendar()
    planned_budgets(out,budget_rng,args.rows,emp,dept,weight,days,date_prob)
    totals = {"claims":0,"reimbursements":0,"paid":0,"awaiting_payment":0,
              "approved":0,"rejected":0,"pending":0,"policy_violations":0,"injected_patterns":0}
    for i,start in enumerate(range(0,args.rows,args.batch_size),1):
        size = min(args.batch_size,args.rows-start)
        df,truth = claims_batch(start+1,size,emp,dept,loc,weight,vcat,days,date_prob,claim_rng)
        r = decisions_and_reimbursements(df,decision_rng)
        validate_batch(df,r,truth,start+1,size,emp,vcat)
        save(df,out/f"claims_{i:03d}.csv")
        save(r,out/f"reimbursements_{i:03d}.csv")
        if args.include_labels:
            save(truth,out/f"anomaly_labels_{i:03d}.csv")
        totals["claims"] += len(df)
        totals["reimbursements"] += len(r)
        totals["paid"] += int((r.reimbursement_status=="Paid").sum())
        totals["awaiting_payment"] += int((r.reimbursement_status=="Awaiting Payment").sum())
        for status in ["Approved","Rejected","Pending"]:
            totals[status.lower()] += int((df.status==status).sum())
        totals["policy_violations"] += int(df.policy_violation.sum())
        totals["injected_patterns"] += len(truth)
        print(f"Batch {i}: {start+size:,} of {args.rows:,} claims validated and written")
        del df,r,truth
    require(totals["claims"]==args.rows,"final row count")
    require(totals["approved"]==totals["reimbursements"],"final reimbursement count")
    # Only written after all batches complete; absence indicates an incomplete run.
    manifest = {"generator_version":"2.0","synthetic":True,"seed":args.seed,
                "rows":args.rows,"employees":args.employees,"vendors":N_VEN,
                "batch_size":args.batch_size,"start":str(START.date()),"end":str(END.date()),
                "as_of":str(AS_OF.date()),"currency":"INR","labels_included":args.include_labels,
                "numpy_version":np.__version__,"pandas_version":pd.__version__,
                "counts":totals,"validation":"passed"}
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(totals,indent=2))
    print("Finished. Files are in",out.resolve())


if __name__=="__main__":
    main()

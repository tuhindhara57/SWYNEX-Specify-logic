"""Specify-logic model: Y = (NOT reset) AND enable AND input_a AND input_b.
Run:  python3 src/controller.py   (from the repo root, Python 3 only, no packages)
"""
import csv, sys

def evaluate(reset, enable, a, b):
    """Return ('OK', y) or ('ERROR', reason). Never silently fixes bad input."""
    vals = {"reset": reset, "enable": enable, "input_a": a, "input_b": b}
    for name, v in vals.items():
        if v is None or str(v).strip() == "":
            return ("ERROR", f"missing value for {name}")
        if str(v).strip() not in ("0", "1"):
            return ("ERROR", f"{name}={v!r} is not 0 or 1")
    r, e, x, y = (int(str(v).strip()) for v in (reset, enable, a, b))
    return ("OK", 0 if r == 1 else (e & x & y))

def main():
    # 1) Full truth table (all 16 combinations), generated from the model
    rows = []
    for i in range(16):
        r, e, a, b = (i >> 3) & 1, (i >> 2) & 1, (i >> 1) & 1, i & 1
        rows.append([f"TT{i+1:02d}", r, e, a, b, evaluate(r, e, a, b)[1]])
    with open("output/truth-table.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["row_id","reset","enable","input_a","input_b","output_y"]); w.writerows(rows)

    # 2) Compare model against supplied practice data
    mism = 0
    out = []
    with open("input/practice-data.csv", newline="") as f:
        for rec in csv.DictReader(f):
            st, y = evaluate(rec["reset"], rec["enable"], rec["input_a"], rec["input_b"])
            ok = st == "OK" and str(y) == rec["expected_output"]
            mism += (not ok)
            out.append([rec["case_id"], rec["reset"], rec["enable"], rec["input_a"], rec["input_b"],
                        rec["expected_output"], y, "PASS" if ok else "FAIL"])
    with open("output/practice-results.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["case_id","reset","enable","input_a","input_b","expected_output","observed_output","result"]); w.writerows(out)
    print(f"Practice data: {len(out)-mism}/{len(out)} match")

    # 3) Three required validation cases (synthetic inputs, labelled)
    tests = [
        ("T01","Normal input (practice case T08: reset=0,enable=1,a=1,b=1)", "OK, Y=1", ("0","1","1","1")),
        ("T02","Missing or empty input (synthetic: input_b empty)", "ERROR, missing value flagged, no default", ("0","1","1","")),
        ("T03","Constraint violation (synthetic: input_a=2, not binary)", "ERROR, non-binary value rejected", ("0","1","2","1")),
        ("T04","Reset priority (practice case T16: reset=1, all others 1)", "OK, Y=0", ("1","1","1","1")),
    ]
    with open("output/validation.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["test_id","test_case","expected","observed","pass_fail","evidence"])
        for tid, case, exp, args in tests:
            st, y = evaluate(*args)
            obs = f"OK, Y={y}" if st == "OK" else f"ERROR, {y}"
            ok = (st == "OK" and exp == obs) or (st == "ERROR" and exp.startswith("ERROR"))
            ev = f"output/validation-log.txt line for {tid}; inputs={args}"
            w.writerow([tid, case, exp, obs, "PASS" if ok else "FAIL", ev])
            with open("output/validation-log.txt", "a") as lg:
                lg.write(f"{tid} inputs(reset,enable,a,b)={args} -> {obs} [{'PASS' if ok else 'FAIL'}]\n")
    return mism

if __name__ == "__main__":
    open("output/validation-log.txt", "w").close()
    sys.exit(main())

"""Financial and scoring model. All inputs are ASSUMPTIONS; edit them and rerun: python model.py"""
import csv, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
COUNTS = [5, 10, 25, 50, 100, 500]
FIXED = 10_000      # Rs/month: tools, phone, local travel, accountant
HIRE = 25_000       # Rs/month per support/ops person
HOUR = 150          # Rs/hour, value of founder time spent on onboarding
# name: setup Rs, monthly Rs, hosting, AI, messaging (Rs/customer/month), onboarding hours, partner share of setup,
#       cost to win a customer Rs, customers the founder can serve alone, customers per extra hire
P = {
 "Order desk":                    (15000, 4000, 150, 600, 100, 16, 0.0, 4000, 15, 25),
 "Aggregator payout check":       (0,     1500, 60,  50,  30,  3,  0.0, 1500, 30, 60),
 "Purchase-bill entry":           (3000,  1500, 80,  300, 20,  6,  0.0, 1500, 25, 50),
 "Hospital compliance file desk": (25000, 3000, 100, 50,  50,  20, 0.3, 5000, 12, 20),
 "School operations desk":        (5000,  2000, 100, 30,  80,  8,  0.0, 3000, 20, 45),
 "Legacy software add-on studio": (60000, 3000, 200, 100, 0,   70, 0.0, 6000, 6,  8),
 "Lab report-status desk":        (3000,  1500, 80,  50,  250, 6,  0.0, 2000, 25, 50),
 "WhatsApp enquiry desk":         (5000,  2500, 100, 250, 250, 8,  0.0, 2500, 20, 40),
 "Lift compliance register":      (5000,  2500, 80,  30,  60,  8,  0.0, 2500, 25, 50),
 "DPDP readiness for schools":    (20000, 1000, 60,  30,  30,  20, 0.2, 3000, 20, 40),
}
def month(p, n):
    setup, fee, host, ai, msg, onb, share, cac, solo, per = p
    hires = 0 if n <= solo else -(-(n - solo) // per)
    rev, var, staff = n * fee, n * (host + ai + msg), hires * HIRE
    return dict(rev=rev, var=var, hires=hires, staff=staff, gm=(rev - var - staff) / rev, profit=rev - var - staff - FIXED,
                once=n * (setup * (1 - share) - onb * HOUR - cac))
def breakeven(p, draw=0):
    """(first count that reaches it, count from which it never drops back up to 500); hiring steps cause the gap."""
    good = [month(p, n)["profit"] >= draw for n in range(1, 501)]
    first = good.index(True) + 1 if True in good else None
    stable = next((n for n in range(1, 501) if all(good[n - 1:])), None)
    return first, stable
MAX = dict(zip(["Pain", "Willingness to pay", "First customers", "Recurring", "Market", "Differentiation", "Build feasibility", "Scalability", "Low operations load", "Student fit", "Low regulatory risk"], [15, 15, 10, 10, 10, 10, 10, 5, 5, 5, 5]))
S = {
 "Order desk": (12,11,6,8,8,4,7,3,2,4,4),
 "Aggregator payout check": (10,8,6,7,8,4,8,4,3,4,4),
 "Purchase-bill entry": (10,7,6,8,8,3,6,4,2,4,4),
 "Hospital compliance file desk": (10,9,5,7,6,6,8,3,2,2,4),
 "School operations desk": (8,6,5,8,9,4,8,4,3,4,3),
 "Legacy software add-on studio": (11,11,6,4,8,4,6,1,1,4,4),
 "Lab report-status desk": (9,5,5,7,8,3,8,4,3,4,2),
 "WhatsApp enquiry desk": (8,7,6,7,9,2,7,4,2,4,2),
 "Lift compliance register": (8,6,4,7,3,6,9,2,3,4,5),
 "DPDP readiness for schools": (6,6,5,3,8,3,9,3,3,2,3),
 "REJECTED: pizza builder": (4,3,6,6,6,2,7,4,3,5,5),
 "REJECTED: garage SaaS": (5,3,5,8,6,1,7,4,3,4,5),
 "REJECTED: clinic booking (MedeQ type)": (6,4,5,6,8,1,6,3,2,4,2),
 "REJECTED: new school ERP": (8,6,2,9,9,1,2,4,1,1,2),
}
def main():
    assert sum(MAX.values()) == 100
    for k, v in S.items(): assert len(v) == 11 and all(0 <= a <= b for a, b in zip(v, MAX.values())), k
    p = P["Order desk"]; m = month(p, 10)   # hand check: 10*4000=40000; 10*850=8500; no hire; 40000-8500-10000=21500
    assert (m["rev"], m["var"], m["hires"], m["profit"]) == (40000, 8500, 0, 21500)
    with open("financials.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["Product", "Customers", "Monthly revenue Rs", "Annual recurring Rs", "Hosting+AI+messaging Rs/month", "Support hires", "Staff Rs/month", "Gross margin %", "Operating result Rs/month", "One-off setup income after onboarding and sales cost Rs (total)", "Break-even customers (first / stable)", "Customers to also pay founder Rs30k (first / stable)"])
        for k, p in P.items():
            for n in COUNTS:
                m = month(p, n); w.writerow([k, n, m["rev"], m["rev"] * 12, m["var"], m["hires"], m["staff"], round(m["gm"] * 100), m["profit"], round(m["once"]), "%s / %s" % breakeven(p), "%s / %s" % breakeven(p, 30000)])
    with open("scores.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["Idea", *[f"{k} /{v}" for k, v in MAX.items()], "Total /100"])
        for k, v in sorted(S.items(), key=lambda x: -sum(x[1])): w.writerow([k, *v, sum(v)])
    for k, v in sorted(S.items(), key=lambda x: -sum(x[1])): print(sum(v), k)
    for k, p in P.items(): print(k, "| break-even", breakeven(p), "| with Rs30k draw", breakeven(p, 30000), "|", " ".join(f"{n}:{month(p,n)['rev']//1000}k/{month(p,n)['profit']/1000:.0f}k/{month(p,n)['gm']*100:.0f}%" for n in COUNTS), "| once per cust", round(month(p,1)["once"]))
if __name__ == "__main__": main()

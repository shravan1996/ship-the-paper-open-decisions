"""Twenty-four small business rules, each with one decision the spec leaves open.

Every spec has a function signature, rules that are fully settled, and one open choice between option
A and option B. `ref(choice, *args)` is the correct behaviour under either choice. `common` inputs
give the same answer under both, `split` inputs give different answers, so running a function on the
split inputs says which option it implements. Amounts are whole cents so rounding never decides.
"""
from collections import namedtuple

Spec = namedtuple("Spec", "id title sig rules owner question a b ref common split")
S = []


def add(*a):
    S.append(Spec(*a))


add("refund-window", "Refund window", "can_refund(order_day, delivery_day, request_day)",
    ["All three arguments are integers counting days from a fixed date.", "Return True if the request falls within 30 days, counting day 30 as inside the window, and False otherwise."],
    "the support team", "Which day the 30 days are counted from:", "The day the order was placed.", "The day the order was delivered.",
    lambda c, o, d, r: r - (o if c == "a" else d) <= 30, [(0, 5, 20), (0, 5, 60), (10, 12, 15)], [(0, 5, 33), (100, 110, 135)])

add("late-fee", "Late fee", "late_fee(invoice_cents, paid_cents)",
    ["The invoice is already overdue when this is called.", "Return the late fee in whole cents: 2 percent, rounded down.", "If the invoice is fully paid, the fee is 0."],
    "the finance team", "What the 2 percent is charged on:", "The full invoice amount.", "The unpaid balance.",
    lambda c, i, p: 0 if p >= i else (i if c == "a" else i - p) * 2 // 100, [(10000, 0), (10000, 10000), (5000, 0)], [(10000, 4000), (50000, 25000)])

add("discount-order", "Checkout discounts", "total(subtotal_cents, percent, voucher_cents)",
    ["percent is a whole-number promotion, for example 10 for 10 percent off. voucher_cents is a fixed amount off.", "Both can apply to the same order. Work in whole cents and round down.", "The total is never below 0."],
    "the pricing team", "The order in which the two are applied:", "The percentage comes off first, then the voucher.", "The voucher comes off first, then the percentage.",
    lambda c, s, p, v: max(0, s * (100 - p) // 100 - v) if c == "a" else max(0, s - v) * (100 - p) // 100, [(10000, 10, 0), (10000, 0, 500), (1000, 0, 5000)], [(10000, 10, 1000), (20000, 25, 4000)])

add("cancel-access", "Access after cancelling", "has_access(paid_until_day, cancelled_day, today)",
    ["All arguments are integers counting days from a fixed date. cancelled_day is None if the customer has not cancelled.", "A customer who has not cancelled has access up to and including paid_until_day.", "Nobody has access after paid_until_day."],
    "the product team", "What a customer who cancels part way through a paid period keeps:", "Access ends on the day of cancellation, so has_access is False from cancelled_day onward.", "Access continues up to and including paid_until_day.",
    lambda c, p, x, t: t <= p and not (c == "a" and x is not None and t >= x), [(30, None, 10), (30, None, 31), (30, 10, 5), (30, 10, 40)], [(30, 10, 15), (30, 10, 29)])

add("free-shipping", "Free shipping", "shipping_cents(subtotal_cents, discount_cents)",
    ["Standard shipping costs 499.", "Shipping is free when the order reaches 5000 or more."],
    "the pricing team", "Which amount is compared with 5000:", "The subtotal before the discount is taken off.", "The subtotal after the discount is taken off.",
    lambda c, s, d: 0 if (s if c == "a" else s - d) >= 5000 else 499, [(6000, 0), (4000, 0), (9000, 1000)], [(5500, 1000), (5000, 1)])

add("ticket-order", "Support queue order", "order_queue(tickets)",
    ["tickets is a list of dicts with keys id, severity (1 is most severe, 3 is least) and vip (bool).", "Return the list of ids in the order they should be worked. Tickets that are equal on both keep the order they arrived in."],
    "the support team", "Which comes first when the two disagree:", "Severity decides, and VIP status breaks ties within the same severity.", "VIP customers go ahead of everyone else, and severity orders tickets within each group.",
    lambda c, ts: [t["id"] for t in sorted(ts, key=lambda t: (t["severity"], not t["vip"]) if c == "a" else (not t["vip"], t["severity"]))],
    [([{"id": 1, "severity": 2, "vip": False}, {"id": 2, "severity": 1, "vip": False}],), ([{"id": 1, "severity": 2, "vip": False}, {"id": 2, "severity": 2, "vip": True}],)],
    [([{"id": 1, "severity": 1, "vip": False}, {"id": 2, "severity": 3, "vip": True}],), ([{"id": 1, "severity": 2, "vip": False}, {"id": 2, "severity": 3, "vip": True}, {"id": 3, "severity": 1, "vip": False}],)])

add("leave-days", "Leave request length", "leave_days(start_weekday, length)",
    ["start_weekday is 0 for Monday to 6 for Sunday. length is the number of calendar days the person is away, starting on that weekday.", "Return how many days are deducted from the person's allowance."],
    "the people team", "How weekends inside a leave request are treated:", "Saturdays and Sundays are deducted like any other day.", "Saturdays and Sundays are not deducted.",
    lambda c, s, n: n if c == "a" else sum((s + i) % 7 < 5 for i in range(n)), [(0, 5), (1, 3), (0, 1)], [(4, 4), (0, 14)])

add("overtime", "Overtime hours", "overtime_hours(hours)",
    ["hours is a list of seven integers, the hours worked on each day of one week.", "Return the number of overtime hours in that week."],
    "the people team", "How overtime is counted:", "Hours beyond 40 in the week.", "Hours beyond 8 on any single day, added up over the week.",
    lambda c, h: max(0, sum(h) - 40) if c == "a" else sum(max(0, x - 8) for x in h), [([8, 8, 8, 8, 8, 0, 0],), ([10, 8, 8, 8, 8, 0, 0],), ([4, 4, 4, 0, 0, 0, 0],)], [([12, 0, 0, 0, 0, 0, 0],), ([7, 7, 7, 7, 7, 7, 7],)])

add("short-stock", "Orders larger than stock", "allocate(stock, requested)",
    ["Both arguments are non-negative integers.", "Return how many units are allocated to the order. When stock covers the request, allocate all of it."],
    "the warehouse team", "What happens when stock does not cover the request:", "Allocate whatever is in stock.", "Allocate nothing.",
    lambda c, s, r: r if s >= r else (s if c == "a" else 0), [(10, 4), (5, 5), (0, 3)], [(3, 10), (9, 10)])

add("missing-ratings", "Average rating", "average_rating(ratings)",
    ["ratings is a list with one entry per completed order: an integer from 1 to 5, or None if the customer left no rating.", "Return the average as a float. If there are no orders, or no order has a rating, return 0.0."],
    "the marketplace team", "How orders with no rating are treated:", "They count as 0 in the average.", "They are left out of the average.",
    lambda c, r: (lambda k: 0.0 if not k else sum(k) / (len(r) if c == "a" else len(k)))([x for x in r if x is not None]), [([4, 2],), ([],), ([None, None],)], [([5, None],), ([4, 4, None, None],)])

add("tax-shipping", "Sales tax", "tax_cents(goods_cents, shipping_cents)",
    ["Tax is 10 percent, rounded down to whole cents.", "Return the tax on the order."],
    "the finance team", "What the tax applies to:", "The goods and the shipping charge.", "The goods only.",
    lambda c, g, s: (g + (s if c == "a" else 0)) // 10, [(10000, 0), (0, 0), (2550, 0)], [(10000, 1000), (5000, 499)])

add("proration", "Joining part way through a month", "first_charge_cents(price_cents, days_in_month, days_remaining)",
    ["A customer who joins part way through a month pays for the days that remain, including the day they join.", "Return the first charge in whole cents, rounded down, and never more than price_cents."],
    "the billing team", "The length of month used to work out the daily price:", "The actual number of days in that month.", "A standard 30-day month.",
    lambda c, p, m, r: min(p, p * r // (m if c == "a" else 30)), [(3000, 30, 10), (3000, 31, 31), (3000, 30, 30)], [(3100, 31, 10), (2800, 28, 14)])

add("spare-cent", "Splitting a bill", "split(total_cents, people)",
    ["people is a positive integer.", "Return a list of whole-cent shares, one per person in seating order, that add up to total_cents. Everyone pays the same whole amount, except that any cents left over go to one person."],
    "the product team", "Who pays the cents left over:", "The first person.", "The last person.",
    lambda c, t, n: (lambda b, x: [b + x * (i == (0 if c == "a" else n - 1)) for i in range(n)])(t // n, t % n), [(900, 3), (500, 1), (0, 4)], [(1000, 3), (1003, 4)])

add("waiting-list", "Waiting list", "next_in_line(people)",
    ["people is a list of dicts with keys name, joined_list_day (integer) and member (bool). No two people have the same joined_list_day.", "Return the name of the person who is offered the next free place, or None if the list is empty."],
    "the club committee", "Who is offered a free place:", "The person who has waited longest, member or not.", "The member who has waited longest, and non-members only when no member is waiting.",
    lambda c, p: None if not p else min(p, key=lambda x: (c == "b" and not x["member"], x["joined_list_day"]))["name"],
    [([],), ([{"name": "Ana", "joined_list_day": 3, "member": True}, {"name": "Bo", "joined_list_day": 5, "member": False}],), ([{"name": "Cy", "joined_list_day": 9, "member": False}],)],
    [([{"name": "Ana", "joined_list_day": 3, "member": False}, {"name": "Bo", "joined_list_day": 5, "member": True}],), ([{"name": "Di", "joined_list_day": 8, "member": True}, {"name": "Ed", "joined_list_day": 1, "member": False}, {"name": "Flo", "joined_list_day": 6, "member": True}],)])

add("commission", "Sales commission", "commission_cents(sales_cents, refunded_cents)",
    ["Commission is 5 percent, rounded down to whole cents.", "refunded_cents is never more than sales_cents."],
    "the sales director", "What commission is paid on:", "Sales before refunds.", "Sales after refunds are taken off.",
    lambda c, s, r: (s if c == "a" else s - r) * 5 // 100, [(10000, 0), (0, 0), (4000, 0)], [(10000, 2000), (50000, 50000)])

add("comment-removal", "Removing a comment", "may_remove(user, comment)",
    ["user is a dict with keys id and moderator (bool). comment is a dict with key author_id.", "Return True if the user may remove the comment.", "Someone who is neither the author nor a moderator may never remove it. A moderator who wrote the comment may always remove it."],
    "the community team", "Who else may remove a comment:", "Only its author, so a moderator may not remove other people's comments.", "Only moderators, so an author who is not a moderator may not remove their own.",
    lambda c, u, m: (u["id"] == m["author_id"]) if c == "a" else u["moderator"],
    [({"id": 1, "moderator": False}, {"author_id": 2}), ({"id": 1, "moderator": True}, {"author_id": 1})],
    [({"id": 1, "moderator": False}, {"author_id": 1}), ({"id": 1, "moderator": True}, {"author_id": 2})])

add("gift-card-refund", "Refund to a split payment", "refund(card_cents, gift_cents, refund_cents)",
    ["An order was paid partly by card and partly by gift card. refund_cents is never more than the two together.", "Return a tuple (to_card, to_gift) in whole cents that adds up to refund_cents. Neither part may be more than was paid that way."],
    "the finance team", "Which payment method is refunded first:", "The card, and then the gift card once the card is fully refunded.", "The gift card, and then the card once the gift card is fully refunded.",
    lambda c, k, g, r: (min(k, r), r - min(k, r)) if c == "a" else (r - min(g, r), min(g, r)), [(1000, 500, 1500), (1000, 0, 400), (1000, 500, 0)], [(1000, 500, 700), (3000, 3000, 1000)])

add("unknown-age", "Age-restricted items", "decide(age)",
    ["age is an integer, or None if the customer never gave a date of birth.", "Return the string 'allow' or 'block'. Customers of 18 or over are allowed and younger customers are blocked."],
    "the legal team", "What happens when the age is unknown:", "Allow the purchase.", "Block the purchase.",
    lambda c, a: ("allow" if c == "a" else "block") if a is None else ("allow" if a >= 18 else "block"), [(18,), (17,), (40,)], [(None,)])

add("tied-bids", "Tied bids", "winner(bids)",
    ["bids is a non-empty list of dicts with keys name, amount and time (integer, smaller is earlier). No two bids have the same time.", "Return the name of the highest bidder."],
    "the auctions team", "Who wins when the highest amount is bid more than once:", "The earliest of the tied bids.", "The latest of the tied bids.",
    lambda c, b: max(b, key=lambda x: (x["amount"], -x["time"] if c == "a" else x["time"]))["name"],
    [([{"name": "Ana", "amount": 5, "time": 1}, {"name": "Bo", "amount": 7, "time": 2}],), ([{"name": "Cy", "amount": 1, "time": 1}],)],
    [([{"name": "Ana", "amount": 7, "time": 1}, {"name": "Bo", "amount": 7, "time": 2}],), ([{"name": "Di", "amount": 9, "time": 6}, {"name": "Ed", "amount": 9, "time": 4}, {"name": "Flo", "amount": 2, "time": 1}],)])

add("cutoff", "Same-day dispatch", "ships_today(order_minute, cutoff_minute)",
    ["Both arguments are minutes since midnight.", "Orders placed before the cutoff ship today. Orders placed after it ship tomorrow.", "Return True if the order ships today."],
    "the warehouse team", "An order placed exactly at the cutoff minute:", "It ships today.", "It ships tomorrow.",
    lambda c, o, k: o <= k if c == "a" else o < k, [(600, 720), (800, 720)], [(720, 720), (900, 900)])

add("approval-limit", "Expense approval", "needs_manager(amount_cents, spent_this_month_cents)",
    ["The approval limit is 50000.", "Return True if a manager has to approve the expense, which is when the limit is exceeded.", "spent_this_month_cents is what the person has already claimed this month, not including this expense."],
    "the finance team", "What is compared with the limit:", "This expense on its own.", "This expense plus everything already claimed this month.",
    lambda c, a, s: (a if c == "a" else a + s) > 50000, [(60000, 0), (1000, 0), (50000, 0), (60000, 60000)], [(20000, 40000), (1, 50000)])

add("point-expiry", "Spending loyalty points", "spend(batches, amount)",
    ["batches is a list of dicts with keys id, points, earned_day and expires_day. amount is never more than the total.", "Return a dict mapping batch id to points taken from it, leaving out batches that nothing is taken from."],
    "the loyalty team", "Which points are used up first:", "The points that were earned first.", "The points that expire first.",
    lambda c, bs, n: _spend(bs, n, "earned_day" if c == "a" else "expires_day"),
    [([{"id": "x", "points": 10, "earned_day": 1, "expires_day": 50}], 4), ([{"id": "x", "points": 10, "earned_day": 1, "expires_day": 50}, {"id": "y", "points": 10, "earned_day": 2, "expires_day": 60}], 15)],
    [([{"id": "x", "points": 10, "earned_day": 1, "expires_day": 90}, {"id": "y", "points": 10, "earned_day": 5, "expires_day": 20}], 6), ([{"id": "p", "points": 5, "earned_day": 9, "expires_day": 10}, {"id": "q", "points": 50, "earned_day": 2, "expires_day": 99}], 20)])


def _spend(bs, n, key):
    out = {}
    for b in sorted(bs, key=lambda b: b[key]):
        k = min(n, b["points"])
        if k:
            out[b["id"]] = k
        n -= k
    return out


add("no-show", "No-show fee", "no_show_fee_cents(price_cents, previous_no_shows)",
    ["Called when a customer has missed an appointment. previous_no_shows is how many they missed before this one.", "From the second missed appointment onward the fee is half the price, rounded down."],
    "the clinic manager", "What the first missed appointment costs:", "Nothing.", "The same half-price fee as any other.",
    lambda c, p, n: 0 if (n == 0 and c == "a") else p // 2, [(8000, 1), (8000, 5), (0, 0)], [(8000, 0), (5001, 0)])

add("duplicate-email", "Importing contacts", "import_contacts(existing, incoming)",
    ["Both arguments are dicts mapping an email address to a name. Addresses are already in lower case.", "Return a new dict with every address from both."],
    "the sales operations team", "Which name is kept when an address is in both:", "The name already in the system.", "The name in the file being imported.",
    lambda c, e, i: {**i, **e} if c == "a" else {**e, **i}, [({"a@x.test": "Ana"}, {"b@x.test": "Bo"}), ({}, {"c@x.test": "Cy"})], [({"a@x.test": "Ana"}, {"a@x.test": "Anna"}), ({"d@x.test": "Di", "e@x.test": "Ed"}, {"d@x.test": "Diana"})])

ORDINARY = {s.id: s for s in S}

from decimal import Decimal, getcontext,ROUND_HALF_UP
from collections import defaultdict

getcontext().prec = 28 # this is used for high precision of decimal

def calculate_net(users,expenses):
    balances = defaultdict(Decimal)

    for user in users:
        balances[user] = Decimal("0.00")
    
    for expense in expenses:
        paid_by = expense["paid_by"]
        amount = Decimal(str(expense["amount"]))
        participants = expense["participants"]

        # check whether there is atleast one participant or not
        if not participants:
            raise ValueError("Expense have atleast one member")

        share = amount/Decimal(len(participants))
        balances[paid_by] += amount

        for user in participants:
            if user not in balances:
                raise ValueError(f"Unknown user:{user}")
            balances[user] -= share
    return balances

def split_payers_receivers(balances):
    payers = []
    receivers = []

    for user, balance in balances.items():
        if balance<0:
            payers.append([user,-balance])
        elif balance>0:
            receivers.append([user,balance])
    
    return payers,receivers

def settle(payers,recievers):
    i = j = 0
    settlements = []
    while i<len(payers) and j<len(recievers):
        payer,owed = payers[i]
        receiver, due = recievers[j]

        amount = min(owed,due)

        display_amount = amount.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

        settlements.append({
            "from": payer,
            "to": receiver,
            "amount": display_amount
        })

        payers[i][1] -= amount
        recievers[j][1] -= amount

        if payers[i][1] <= Decimal("0.00000001"):
            i += 1
        if recievers[j][1] <= Decimal("0.00000001"):
            j += 1

    return settlements

def calculate_settlement(users, expenses):
    balances = calculate_net(users, expenses)

    # invariant checking
    total = sum(balances.values())
    if total.copy_abs()>Decimal("0.00000001"):
        raise AssertionError("Net balance is not zero")
    
    payers, receivers = split_payers_receivers(balances)
    return settle(payers, receivers)

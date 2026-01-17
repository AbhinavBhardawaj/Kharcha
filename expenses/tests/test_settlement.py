from decimal import Decimal
from django.test import TestCase
from expenses.services.settlement import calculate_settlement

class SettlementTests(TestCase):
    def test_two_user(self):
        users = ["A","B"]
        expenses = [{"paid_by":"A","amount":100,"participants":["A","B"]}]
        settlements = calculate_settlement(users,expenses)

        self.assertEqual(settlements,[
            {"from":"B","to":"A","amount":Decimal("50.00")}
        ])
    
    def test_fourUser(self):
        users = ["A","B","C","D"]
        expenses = [{"paid_by":"A","amount":600,"participants":users},
                    {"paid_by":"B","amount":200,"participants":users},
                    {"paid_by":"C","amount":300,"participants":users},
                    {"paid_by":"A","amount":400,"participants":users}]
        
        settlements = calculate_settlement(users,expenses)
        total = sum(s["amount"] for s in settlements)
        self.assertEqual(total,Decimal("250.00"))

    def test_partial_participation_multiple_expenses(self):
        users = ["A", "B", "C", "D"]

        expenses = [
            # A & C went for lunch
            {"paid_by": "A", "amount": 100, "participants": ["A", "C"]},

            # B, C, D went for cab
            {"paid_by": "B", "amount": 90, "participants": ["B", "C", "D"]},
        ]

        settlements = calculate_settlement(users, expenses)

        # Convert to easy lookup
        settlements_map = {
            (s["from"], s["to"]): s["amount"]
            for s in settlements
        }

        self.assertEqual(settlements_map[("C", "A")], Decimal("50.00"))
        self.assertEqual(settlements_map[("C", "B")], Decimal("30.00"))
        self.assertEqual(settlements_map[("D", "B")], Decimal("30.00"))

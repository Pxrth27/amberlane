import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flats, estate
for f in (flats.flat3, flats.flat2, lambda: flats.flat3("PL", True), flats.flat3upper, lambda: estate.core("CA", -7.65, 5.2, -3.2, 2.95), lambda: estate.core("CB", -7.2, 4.3, -2.8, 2.1, 1.05), estate.podium): f()
print("checked")

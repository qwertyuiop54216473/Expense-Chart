import json
import os
from datetime import datetime
from tkinter import Tk, Button, Label
import matplotlib.pyplot as plt

# --- МОДЕЛЬ ООП ---

class Expense:
    def __init__(self, amount, category, date):
        self.amount = amount
        self.category = category
        self.date = date

    def to_dict(self):
        return {
            "amount": self.amount,
            "category": self.category,
            "date": self.date.strftime("%Y-%m-%d"),
            "type": self.__class__.__name__,
        }

    @classmethod
    def from_dict(cls, d):
        date = datetime.strptime(d["date"], "%Y-%m-%d")
        if d.get("type") == "FixedExpense":
            return FixedExpense(d["amount"], d["category"], date)
        return Expense(d["amount"], d["category"], date)

class FixedExpense(Expense):  # наследование
    pass

# --- МЕНЕДЖЕР ---

class ExpenseManager:
    def __init__(self):
        self.expenses = []

    def add_expense(self, amount, category, date_str, fixed=False):
        if amount < 0:
            raise ValueError("Сумма не может быть отрицательной.")
        try:
            date = datetime.strptime(date_str, "%Y-%m-%d")
        except Exception:
            raise ValueError("Неверный формат даты. Используйте ГГГГ-ММ-ДД.")
        expense = FixedExpense(amount, category, date) if fixed else Expense(amount, category, date)
        self.expenses.append(expense)

    def remove_expense(self, idx):
        if 0 <= idx < len(self.expenses):
            del self.expenses[idx]

    def view_expenses(self):
        for i, e in enumerate(self.expenses):
            print(f"{i}: {e.amount:.2f} {e.category} {e.date.strftime('%Y-%m-%d')} [{e.__class__.__name__}]")

    def filter_category(self, category):
        return [e for e in self.expenses if e.category == category]

    def filter_period(self, start, end):
        return [e for e in self.expenses if start <= e.date <= end]

    def sum_period(self, start, end):
        return sum(e.amount for e in self.filter_period(start, end))

    def save(self, filename):
        with open(filename, "w") as f:
            json.dump([e.to_dict() for e in self.expenses], f, ensure_ascii=False, indent=2)

    def load(self, filename):
        if not os.path.exists(filename):
            return
        with open(filename, "r") as f:
            self.expenses = [Expense.from_dict(e) for e in json.load(f)]

# --- ГРАФИК ---

def plot_expenses_by_category(expenses):
    categories = {}
    for e in expenses:
        categories[e.category] = categories.get(e.category, 0) + e.amount
    if not categories:
        print("Нет данных для построения графика.")
        return

    plt.bar(categories.keys(), categories.values(), color="blue")
    plt.xlabel("Категория")
    plt.ylabel("Сумма расходов")
    plt.title("Расходы по категориям")
    plt.show()

def plot_expenses_gui(manager):
    plot_expenses_by_category(manager.expenses)

# --- ТИНКЕР/CLI ---

def main():
    manager = ExpenseManager()
    datafile = "expenses.json"
    manager.load(datafile)

    root = Tk()
    root.title("Expense Chart")
    Label(root, text="График расходов", font=("Arial", 16)).pack(pady=10)
    Button(root, text="Построить график по категориям", command=lambda: plot_expenses_gui(manager)).pack(pady=5)
    Button(root, text="Выйти", command=lambda: root.quit()).pack(pady=5)

    # CLI loop
    print("Expense Chart (CLI):")
    while True:
        print("\n1. Добавить запись  2. Просмотр  3. Удалить  4. Фильтр  5. Сумма за период  6. Сохранить  7. GUI график  0. Выход")
        cmd = input(">> ").strip()
        if cmd == "1":
            amt = float(input("Сумма: "))
            cat = input("Категория: ")
            date_str = input("Дата (ГГГГ-ММ-ДД): ")
            fixed_str = input("Постоянный расход? (y/n): ").lower()
            try:
                manager.add_expense(amt, cat, date_str, fixed=fixed_str == "y")
                print("Запись добавлена.")
            except Exception as e:
                print("Ошибка:", e)
        elif cmd == "2":
            manager.view_expenses()
        elif cmd == "3":
            idx = int(input("Номер записи: "))
            manager.remove_expense(idx)
            print("Удалено.")
        elif cmd == "4":
            filter_type = input("Категория (c) или период (p)? ")
            if filter_type == "c":
                cat = input("Категория: ")
                expenses = manager.filter_category(cat)
            else:
                start = input("Начальная дата (ГГГГ-ММ-ДД): ")
                end = input("Конечная дата (ГГГГ-ММ-ДД): ")
                s = datetime.strptime(start, "%Y-%m-%d")
                e = datetime.strptime(end, "%Y-%m-%d")
                expenses = manager.filter_period(s, e)
            for e in expenses:
                print(f"{e.amount:.2f} {e.category} {e.date.strftime('%Y-%m-%d')} [{e.__class__.__name__}]")
        elif cmd == "5":
            start = input("Начальная дата (ГГГГ-ММ-ДД): ")
            end = input("Конечная дата (ГГГГ-ММ-ДД): ")
            s = datetime.strptime(start, "%Y-%m-%d")
            e = datetime.strptime(end, "%Y-%m-%d")
            total = manager.sum_period(s, e)
            print("Сумма расходов:", total)
        elif cmd == "6":
            manager.save(datafile)
            print("Данные сохранены.")
        elif cmd == "7":
            root.mainloop()
        elif cmd == "0":
            manager.save(datafile)
            break

if __name__ == "__main__":
    main()

import json
import os
from datetime import datetime, timedelta
import matplotlib.pyplot as plt

class ExpenseTracker:
    def __init__(self):
        self.filename = "expenses.json"
        self.expenses = self.load_expenses()
        self.categories = ["Food", "Transport", "Entertainment", "Shopping", 
                          "Bills", "Healthcare", "Education", "Other"]
    
    def load_expenses(self):
        """Load expenses from JSON file"""
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r') as file:
                    return json.load(file)
            except:
                return []
        return []
    
    def save_expenses(self):
        """Save expenses to JSON file"""
        with open(self.filename, 'w') as file:
            json.dump(self.expenses, file, indent=2)
    
    def add_expense(self):
        """Add a new expense"""
        print("\n💰 Add New Expense")
        print("-" * 25)
        
        try:
            amount = float(input("Enter amount: $"))
            description = input("Enter description: ").strip()
            
            print("\nCategories:")
            for i, category in enumerate(self.categories, 1):
                print(f"{i}. {category}")
            
            cat_choice = int(input("Select category (1-8): "))
            if 1 <= cat_choice <= len(self.categories):
                category = self.categories[cat_choice - 1]
            else:
                category = "Other"
            
            # Add expense
            expense = {
                "date": datetime.now().strftime("%Y-%m-%d"),
                "time": datetime.now().strftime("%H:%M"),
                "amount": amount,
                "description": description,
                "category": category
            }
            
            self.expenses.append(expense)
            self.save_expenses()
            
            print(f"\n✅ Expense added: ${amount:.2f} for {description}")
            
        except ValueError:
            print("❌ Invalid input! Please enter valid numbers.")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    def view_expenses(self):
        """View all expenses"""
        if not self.expenses:
            print("\n📝 No expenses recorded yet!")
            return
        
        print(f"\n📋 All Expenses ({len(self.expenses)} total)")
        print("-" * 70)
        print(f"{'Date':<12} {'Time':<8} {'Amount':<10} {'Category':<12} {'Description'}")
        print("-" * 70)
        
        total = 0
        for expense in sorted(self.expenses, key=lambda x: x['date'], reverse=True):
            print(f"{expense['date']:<12} {expense['time']:<8} "
                  f"${expense['amount']:<9.2f} {expense['category']:<12} "
                  f"{expense['description'][:25]}")
            total += expense['amount']
        
        print("-" * 70)
        print(f"{'TOTAL:':<30} ${total:.2f}")
    
    def view_by_category(self):
        """View expenses grouped by category"""
        if not self.expenses:
            print("\n📝 No expenses recorded yet!")
            return
        
        category_totals = {}
        for expense in self.expenses:
            cat = expense['category']
            category_totals[cat] = category_totals.get(cat, 0) + expense['amount']
        
        print(f"\n📊 Expenses by Category")
        print("-" * 30)
        
        total = sum(category_totals.values())
        
        for category, amount in sorted(category_totals.items(), 
                                     key=lambda x: x[1], reverse=True):
            percentage = (amount / total) * 100
            print(f"{category:<15} ${amount:>8.2f} ({percentage:>5.1f}%)")
        
        print("-" * 30)
        print(f"{'TOTAL:':<15} ${total:>8.2f}")
    
    def monthly_summary(self):
        """Show current month summary"""
        current_month = datetime.now().strftime("%Y-%m")
        monthly_expenses = [exp for exp in self.expenses 
                          if exp['date'].startswith(current_month)]
        
        if not monthly_expenses:
            print(f"\n📅 No expenses for {current_month}")
            return
        
        total = sum(exp['amount'] for exp in monthly_expenses)
        avg_daily = total / datetime.now().day
        
        print(f"\n📅 {datetime.now().strftime('%B %Y')} Summary")
        print("-" * 35)
        print(f"Total Expenses: ${total:.2f}")
        print(f"Number of Transactions: {len(monthly_expenses)}")
        print(f"Average per Day: ${avg_daily:.2f}")
        print(f"Average per Transaction: ${total/len(monthly_expenses):.2f}")
        
        # Top category this month
        cat_totals = {}
        for exp in monthly_expenses:
            cat = exp['category']
            cat_totals[cat] = cat_totals.get(cat, 0) + exp['amount']
        
        if cat_totals:
            top_category = max(cat_totals.items(), key=lambda x: x[1])
            print(f"Top Category: {top_category[0]} (${top_category[1]:.2f})")
    
    def set_budget(self):
        """Set monthly budget and check status"""
        try:
            budget = float(input("\n💳 Enter monthly budget: $"))
            
            # Save budget to file
            budget_data = {"budget": budget, "month": datetime.now().strftime("%Y-%m")}
            with open("budget.json", "w") as file:
                json.dump(budget_data, file)
            
            print(f"✅ Monthly budget set to ${budget:.2f}")
            self.check_budget()
            
        except ValueError:
            print("❌ Please enter a valid amount")
    
    def check_budget(self):
        """Check budget status"""
        try:
            with open("budget.json", "r") as file:
                budget_data = json.load(file)
            
            current_month = datetime.now().strftime("%Y-%m")
            if budget_data["month"] != current_month:
                print("⚠️ Budget is for a different month")
                return
            
            budget = budget_data["budget"]
            monthly_expenses = [exp for exp in self.expenses 
                              if exp['date'].startswith(current_month)]
            spent = sum(exp['amount'] for exp in monthly_expenses)
            
            remaining = budget - spent
            percentage = (spent / budget) * 100
            
            print(f"\n💳 Budget Status for {datetime.now().strftime('%B')}")
            print("-" * 30)
            print(f"Budget: ${budget:.2f}")
            print(f"Spent: ${spent:.2f} ({percentage:.1f}%)")
            print(f"Remaining: ${remaining:.2f}")
            
            if remaining < 0:
                print("🚨 OVER BUDGET!")
            elif percentage > 80:
                print("⚠️ Warning: 80% of budget used")
            else:
                print("✅ Within budget")
                
        except FileNotFoundError:
            print("💳 No budget set. Use option 5 to set a budget.")
    
    def delete_expense(self):
        """Delete an expense"""
        if not self.expenses:
            print("\n📝 No expenses to delete!")
            return
        
        print(f"\n🗑️ Delete Expense")
        print("-" * 20)
        
        # Show recent expenses
        recent = self.expenses[-10:]  # Last 10 expenses
        for i, exp in enumerate(recent, 1):
            print(f"{i}. {exp['date']} - ${exp['amount']:.2f} - {exp['description']}")
        
        try:
            choice = int(input(f"\nSelect expense to delete (1-{len(recent)}): "))
            if 1 <= choice <= len(recent):
                deleted = recent[choice - 1]
                self.expenses.remove(deleted)
                self.save_expenses()
                print(f"✅ Deleted: ${deleted['amount']:.2f} - {deleted['description']}")
            else:
                print("❌ Invalid selection")
        except ValueError:
            print("❌ Please enter a valid number")
    
    def create_chart(self):
        """Create a simple expense chart"""
        if not self.expenses:
            print("\n📝 No expenses to chart!")
            return
        
        try:
            # Category pie chart
            category_totals = {}
            for expense in self.expenses:
                cat = expense['category']
                category_totals[cat] = category_totals.get(cat, 0) + expense['amount']
            
            plt.figure(figsize=(10, 6))
            
            # Pie chart
            plt.subplot(1, 2, 1)
            plt.pie(category_totals.values(), labels=category_totals.keys(), 
                   autopct='%1.1f%%', startangle=90)
            plt.title('Expenses by Category')
            
            # Daily spending (last 7 days)
            plt.subplot(1, 2, 2)
            daily_totals = {}
            
            for i in range(7):
                date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
                daily_total = sum(exp['amount'] for exp in self.expenses 
                                if exp['date'] == date)
                daily_totals[date] = daily_total
            
            dates = list(daily_totals.keys())
            amounts = list(daily_totals.values())
            
            plt.bar(range(len(dates)), amounts)
            plt.title('Daily Spending (Last 7 Days)')
            plt.xlabel('Date')
            plt.ylabel('Amount ($)')
            plt.xticks(range(len(dates)), [d[-5:] for d in dates], rotation=45)
            
            plt.tight_layout()
            plt.show()
            print("📊 Chart displayed!")
            
        except ImportError:
            print("❌ Matplotlib not installed. Install with: pip install matplotlib")
        except Exception as e:
            print(f"❌ Error creating chart: {e}")
    
    def run(self):
        """Main program loop"""
        print("💰" + "="*50 + "💰")
        print("     PERSONAL EXPENSE TRACKER")
        print("💰" + "="*50 + "💰")
        
        while True:
            print(f"\n📋 MAIN MENU")
            print("-" * 20)
            print("1. 💰 Add Expense")
            print("2. 📋 View All Expenses")
            print("3. 📊 View by Category")
            print("4. 📅 Monthly Summary")
            print("5. 💳 Set Budget")
            print("6. 💳 Check Budget")
            print("7. 🗑️  Delete Expense")
            print("8. 📊 Create Chart")
            print("9. ❌ Exit")
            print("-" * 20)
            
            try:
                choice = input("Enter choice (1-9): ").strip()
                
                if choice == '1':
                    self.add_expense()
                elif choice == '2':
                    self.view_expenses()
                elif choice == '3':
                    self.view_by_category()
                elif choice == '4':
                    self.monthly_summary()
                elif choice == '5':
                    self.set_budget()
                elif choice == '6':
                    self.check_budget()
                elif choice == '7':
                    self.delete_expense()
                elif choice == '8':
                    self.create_chart()
                elif choice == '9':
                    print("\n💰 Thank you for using Expense Tracker!")
                    print("💾 All data saved automatically!")
                    break
                else:
                    print("❌ Invalid choice! Please enter 1-9.")
                
                if choice in ['1', '2', '3', '4', '5', '6', '7', '8']:
                    input("\nPress Enter to continue...")
                    
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")

# Quick Setup Function
def quick_demo():
    """Add some demo data for testing"""
    tracker = ExpenseTracker()
    
    demo_expenses = [
        {"date": "2024-01-15", "time": "12:30", "amount": 25.50, 
         "description": "Lunch at cafe", "category": "Food"},
        {"date": "2024-01-15", "time": "18:45", "amount": 12.00, 
         "description": "Bus fare", "category": "Transport"},
        {"date": "2024-01-16", "time": "14:20", "amount": 45.99, 
         "description": "Groceries", "category": "Food"},
        {"date": "2024-01-16", "time": "20:15", "amount": 15.00, 
         "description": "Movie ticket", "category": "Entertainment"}
    ]
    
    tracker.expenses.extend(demo_expenses)
    tracker.save_expenses()
    print("✅ Demo data added!")

if __name__ == "__main__":
    print("🚀 Starting Personal Expense Tracker...")
    
    # Ask if user wants demo data
    if not os.path.exists("expenses.json"):
        demo = input("Add demo data for testing? (y/n): ").lower()
        if demo.startswith('y'):
            quick_demo()
    
    # Run the main program
    tracker = ExpenseTracker()
    tracker.run()
